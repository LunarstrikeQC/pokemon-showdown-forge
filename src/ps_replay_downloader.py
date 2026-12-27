#!/usr/bin/env python3
"""Adaptation serveur privee inspiree de PsReplayDownloader (extension Chrome).
Replays publics seulement, lecture seule, plafond et pauses. Aucun compte officiel.
"""
import argparse, collections, gzip, concurrent.futures, csv, hashlib, io, json, re, threading, time, urllib.parse, urllib.request, urllib.error, pathlib, sys, zipfile
BASE="https://replay.pokemonshowdown.com"
SERVER_FILTER=None
FORMAT_FILTER=None
def replay_matches_format(row):
    if not FORMAT_FILTER: return True
    return re.sub(r'[^a-z0-9]','',str(row.get('format','')).lower())==re.sub(r'[^a-z0-9]','',FORMAT_FILTER.lower())
def replay_matches_server(rid):
    if not SERVER_FILTER or SERVER_FILTER in ("main","showdown"): return True
    return str(rid).startswith(SERVER_FILTER+"-")
UA="ShowdownRegistryToolkit/1.0 (public replays read-only)"
MAX_RATE=10.0  # responsible ceiling: more downloaders must not raise the total
_RID_RE=re.compile(r"^[a-z0-9]+(?:-[a-z0-9]+)*$")
def safe_replay_id(rid):
    """Replay IDs come from the network and become file/ZIP paths:
    only accept the plain Showdown shape (letters, digits, hyphens)."""
    rid=str(rid or "")
    return rid if _RID_RE.match(rid) else None
def _maybe_gunzip(headers, data):
    enc=""
    try: enc=(headers.get("Content-Encoding") or "").lower()
    except Exception: pass
    if "gzip" in enc and data[:2]==b"\x1f\x8b":
        try: return gzip.decompress(data)
        except Exception: return data
    return data
import http.client, ssl
_tls = threading.local()
def fetch(url, timeout=20):
    """GET avec connexion persistante reutilisee par thread (keep-alive),
    repli urllib en cas d'echec. Respecte le plafond global de l'appelant."""
    u = urllib.parse.urlparse(url)
    if u.scheme in ("http", "https"):
        key = (u.scheme, u.hostname, u.port)
        for attempt in (1, 2):
            try:
                conns = getattr(_tls, "conns", None)
                if conns is None: conns = _tls.conns = {}
                conn = conns.get(key)
                if conn is None:
                    cls = http.client.HTTPSConnection if u.scheme == "https" else http.client.HTTPConnection
                    conn = cls(u.hostname, u.port, timeout=timeout)
                    conns[key] = conn
                path = u.path or "/"
                if u.query: path += "?" + u.query
                conn.request("GET", path, headers={"User-Agent": UA,
                    "Accept": "application/json,text/plain,*/*", "Accept-Encoding": "gzip"})
                r = conn.getresponse(); data = _maybe_gunzip(r.headers, r.read())
                if r.status in (403, 429):
                    raise urllib.error.HTTPError(url, r.status, "blocked", r.headers, None)
                return r.status, data
            except urllib.error.HTTPError:
                raise
            except Exception:
                try: conns.pop(key, None).close()
                except Exception: pass
                if attempt == 2: break
    try:
        req=urllib.request.Request(url, headers={"User-Agent":UA,"Accept":"application/json,text/plain,*/*","Accept-Encoding":"gzip"})
        with urllib.request.urlopen(req, timeout=timeout) as r:
            return r.status, _maybe_gunzip(r.headers, r.read())
    except urllib.error.HTTPError:
        raise
    except Exception:
        import subprocess
        out=subprocess.run(["curl","-sS","--max-time",str(timeout),"-A",UA,"-w","\n%{http_code}",url],capture_output=True,timeout=timeout+10)
        if out.returncode==0 and out.stdout:
            body,_,code=out.stdout.rpartition(b"\n")
            return int(code or 200), body
        raise
def search(user, cap):
    out=[]; page=1
    while len(out)<cap:
        url=f"{BASE}/search.json?user={urllib.parse.quote(user)}&page={page}" + (f"&format={urllib.parse.quote(FORMAT_FILTER)}" if FORMAT_FILTER else "")
        status,data=fetch(url)
        if status!=200: raise RuntimeError(f"HTTP {status}")
        rows=json.loads(data)
        if not isinstance(rows,list): raise RuntimeError(str(rows)[:200])
        out.extend([r for r in rows[:50] if replay_matches_server(r.get("id","")) and replay_matches_format(r)])
        if len(rows)!=51: break
        page+=1; time.sleep(1.0)
    return out[:cap]
def analyse_log(text):
    species=collections.Counter(); moves=collections.Counter(); leads=[]; winner=None; fmt=None; turns=0
    for line in text.splitlines():
        p=line.split("|")
        if len(p)>2 and p[1]=="tier": fmt=p[2]
        if len(p)>2 and p[1]=="win": winner=p[2]
        if len(p)>2 and p[1]=="turn":
            try: turns=max(turns,int(p[2]))
            except: pass
        if len(p)>3 and p[1] in ("poke","switch","drag","replace"):
            det=p[3].split(",")[0].strip()
            if det: species[det]+=1
            if p[1]=="switch" and turns==0 and det and det not in leads: leads.append(det)
        if len(p)>3 and p[1]=="move": moves[p[3].strip()]+=1
    return {"format":fmt,"winner":winner,"turns":turns,"leads":leads,
            "species_revealed":dict(species.most_common()),"moves":dict(moves.most_common()),
            "partial_team":True}
def analyse_html(text):
    m=re.search(r'<script type="text/plain" class="battle-log-data">(.*?)</script>',text,re.S)
    if m: return analyse_log(m.group(1))
    # fallback texte brut
    return analyse_log(text)
def batch(a):
    """Weekly batch : parcourt la banque de pseudos en rotation
    (moins recemment verifies d'abord), replays publics seulement, dedup,
    pause entre requetes, arret immediat sur 403/429, etat persistant."""
    users=[l.strip() for l in pathlib.Path(a.users_file).read_text(errors="ignore").splitlines() if l.strip()]
    state_path=pathlib.Path(a.state) if a.state else pathlib.Path(a.out).parent/"etat-replays-samedi.json"
    state=json.loads(state_path.read_text()) if state_path.exists() else {"seen_ids":[],"last_checked":{},"runs":[]}
    seen=set(state.get("seen_ids",[])); last=state.get("last_checked",{})
    users.sort(key=lambda u:(last.get(u,""),u.lower()))
    todo=users[:max(1,a.max_users)] if a.max_users else users
    out=pathlib.Path(a.out); out.mkdir(parents=True,exist_ok=True)
    checked=downloaded=0; stopped=None; results=[]
    for user in todo:
        if a.global_cap>0 and downloaded>=a.global_cap: break
        checked+=1
        try:
            rows=search(user,a.per_user)
        except urllib.error.HTTPError as e:
            stopped=f"HTTP {e.code}"; break
        except Exception:
            last[user]=time.strftime("%Y-%m-%dT%H:%M:%SZ",time.gmtime()); time.sleep(a.pause); continue
        time.sleep(a.pause)
        for row in rows:
            rid=safe_replay_id(row.get("id"))
            if not rid or rid in seen or (a.global_cap>0 and downloaded>=a.global_cap): continue
            if a.dry_run:
                seen.add(rid); downloaded+=1; continue
            try:
                status,data=fetch(f"{BASE}/{urllib.parse.quote(rid)}.log")
            except urllib.error.HTTPError as e:
                stopped=f"HTTP {e.code}"; break
            except Exception:
                continue
            if status!=200 or not data: continue
            dest=out/(rid+".log"); dest.write_bytes(data); seen.add(rid); downloaded+=1
            r=analyse_log(data.decode(errors="ignore")); r.update({"id":rid,"pseudo":user,"sha256":hashlib.sha256(data).hexdigest()})
            results.append(r); time.sleep(a.pause)
        last[user]=time.strftime("%Y-%m-%dT%H:%M:%SZ",time.gmtime())
        if stopped: break
    state["seen_ids"]=sorted(seen); state["last_checked"]=last
    state.setdefault("runs",[]).append({"at":time.strftime("%Y-%m-%dT%H:%M:%SZ",time.gmtime()),
        "banque":len(users),"checked":checked,"downloaded":downloaded,"stopped":stopped,"dry_run":bool(a.dry_run)})
    state_path.parent.mkdir(parents=True,exist_ok=True)
    state_path.write_text(json.dumps(state,ensure_ascii=False,indent=2))
    if a.analyse_dir and results:
        d=pathlib.Path(a.analyse_dir); d.mkdir(parents=True,exist_ok=True)
        stamp=time.strftime("%Y-%m-%d")
        (d/f"analyse-replays-samedi-{stamp}.json").write_text(json.dumps(
            {"generated":stamp,"count":len(results),"public_only":True,"results":results},ensure_ascii=False,indent=2))
    print(json.dumps({"banque":len(users),"checked":checked,"downloaded":downloaded,
                      "stopped":stopped,"seen_total":len(seen),"dry_run":bool(a.dry_run)}))

class RateLimiter:
    """Plafond global de requetes/seconde, partage entre workers."""
    def __init__(self, per_sec):
        self.interval = 1.0 / max(0.1, per_sec); self.lock = threading.Lock(); self.next_t = 0.0
    def wait(self):
        with self.lock:
            now = time.monotonic(); start = max(now, self.next_t); self.next_t = start + self.interval
        delay = start - time.monotonic()
        if delay > 0: time.sleep(delay)

def verify_all_zip(users, zip_path, out_dir, per_user=0, global_cap=20000, workers=8,
                   rate=6.0, state_path=None, progress=None, file_format="log", format_filter=None):
    global FORMAT_FILTER
    if format_filter: FORMAT_FILTER=format_filter
    ext = "html" if file_format == "html" else "log"
    """Verifie TOUS les pseudos un par un, telecharge leurs replays PUBLICS
    (per_user=0 : tous, pages completes, plafond 500/pseudo), dedup par id,
    concurrence bornee + plafond requetes/s, arret immediat sur 403/429,
    puis emballe tout en UN zip (replays/*.log ou replays-html/*.html, un fichier
    par combat, + manifest.json + index.csv). Doublons elimines par id de
    replay ET par contenu identique (sha256).
    Les .log deja presents localement sont reutilises (pas re-telecharges)
    et inclus dans le zip. Aucune suppression automatique : les fichiers locaux
    sont conserves jusqu'a ce que l'utilisateur les efface lui-meme."""
    progress = progress or (lambda **kw: print(json.dumps(kw, ensure_ascii=False), flush=True))
    out = pathlib.Path(out_dir); out.mkdir(parents=True, exist_ok=True)
    zip_path = pathlib.Path(zip_path).expanduser()
    if not zip_path.is_absolute(): zip_path = pathlib.Path.cwd() / zip_path
    zip_path.parent.mkdir(parents=True, exist_ok=True)
    limiter = RateLimiter(min(rate, MAX_RATE)); stop = threading.Event(); stopped = [None]
    seen = {}; hashes = {}; lock = threading.Lock()
    stats = {"checked":0,"found":0,"downloaded":0,"reused":0,"errors":0,"duplicates":0}
    def fetch_limited(url):
        limiter.wait()
        try: return fetch(url)
        except urllib.error.HTTPError as e:
            if e.code in (403, 429): stopped[0] = f"HTTP {e.code}"; stop.set()
            raise
    def search_all(user):
        cap = per_user if per_user and per_user > 0 else 500
        rows_all, page = [], 1
        while len(rows_all) < cap and not stop.is_set():
            status, data = fetch_limited(f"{BASE}/search.json?user={urllib.parse.quote(user)}&page={page}" + (f"&format={urllib.parse.quote(FORMAT_FILTER)}" if FORMAT_FILTER else ""))
            rows = json.loads(data)
            if not isinstance(rows, list): break
            rows_all.extend([r for r in rows if not r.get("private") and replay_matches_server(r.get("id","")) and replay_matches_format(r)])
            if len(rows) != 51: break
            page += 1
        return rows_all[:cap]
    def work(user):
        if stop.is_set(): return
        try: rows = search_all(user)
        except Exception:
            with lock: stats["errors"] += 1; stats["checked"] += 1
            return
        with lock:
            stats["checked"] += 1; stats["found"] += len(rows)
            todo = []
            for r in rows:
                rid = safe_replay_id(r.get("id"))
                if rid and rid in seen:
                    stats["duplicates"] += 1  # meme combat vu via un autre pseudo
                elif rid and (global_cap<=0 or len(seen) < global_cap):
                    seen[rid] = {"id":rid,"pseudo":user,"format":r.get("format"),
                                 "players":r.get("players"),"rating":r.get("rating")}
                    todo.append(rid)
            snap = dict(stats); snap["unique"] = len(seen)
        progress(phase="verification", pseudos_total=len(users), pseudo=user, **snap)
        for rid in todo: download_futures.append(download_pool.submit(download_one, rid))
    def download_one(rid):
        if stop.is_set(): return
        dest = out / (rid + "." + ext)
        if dest.exists() and dest.stat().st_size > 0:
            data = dest.read_bytes()
            with lock:
                h = hashlib.sha256(data).hexdigest()
                if h in hashes and hashes[h] != rid:
                    seen[rid]["duplicate_of"] = hashes[h]; stats["duplicates"] += 1
                else:
                    hashes[h] = rid; stats["reused"] += 1
            return
        url = f"{BASE}/{urllib.parse.quote(rid)}" + ("" if ext == "html" else ".log")
        try:
            status, data = fetch_limited(url)
        except Exception:
            with lock: stats["errors"] += 1
            return
        if status == 200 and data and (ext != "html" or (b"replaylog-" in data or b"battle-log-data" in data)):
            with lock:
                h = hashlib.sha256(data).hexdigest()
                if h in hashes and hashes[h] != rid:
                    seen[rid]["duplicate_of"] = hashes[h]; stats["duplicates"] += 1
                    return
                hashes[h] = rid
            dest.write_bytes(data)
            with lock: stats["downloaded"] += 1
        elif status == 200:
            with lock: stats["errors"] += 1
    download_pool = concurrent.futures.ThreadPoolExecutor(max_workers=max(1, min(workers, 8)))
    download_futures = []
    with concurrent.futures.ThreadPoolExecutor(max_workers=max(1, min(workers, 8))) as ex:
        list(ex.map(work, users))
    for fut in download_futures:
        try: fut.result()
        except Exception: pass
    download_pool.shutdown(wait=True)
    # Zip unique : replays + manifest + index
    manifest = {"generated": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()),
                "pseudos_verifies": stats["checked"], "pseudos_total": len(users),
                "replays_uniques": len(seen), "telecharges": stats["downloaded"],
                "reutilises_locaux": stats["reused"], "erreurs": stats["errors"],
                "doublons_elimines": stats["duplicates"], "format_fichier": ext,
                "stopped": stopped[0], "public_only": True, "filtre_format": FORMAT_FILTER,
                "replays": sorted(seen.values(), key=lambda r: r["id"])}
    included = 0
    with zipfile.ZipFile(zip_path, "w", zipfile.ZIP_DEFLATED) as z:
        folder = "replays-html" if ext == "html" else "replays"
        for rid in sorted(seen):
            if seen[rid].get("duplicate_of"): continue
            f = out / (rid + "." + ext)
            if f.exists() and f.stat().st_size > 0:
                z.write(f, f"{folder}/{rid}.{ext}"); included += 1
        z.writestr("manifest.json", json.dumps(manifest, ensure_ascii=False, indent=2))
        buf = io.StringIO(); w = csv.writer(buf)
        w.writerow(["id","pseudo","format","rating","players"])
        for r in manifest["replays"]:
            w.writerow([r["id"], r["pseudo"], r.get("format") or "", r.get("rating") or "",
                        " vs ".join(r.get("players") or [])])
        z.writestr("index.csv", buf.getvalue())
    manifest["dans_zip"] = included; manifest["zip"] = str(zip_path)
    manifest["zip_octets"] = zip_path.stat().st_size
    if state_path:
        sp = pathlib.Path(state_path)
        state = json.loads(sp.read_text()) if sp.exists() else {"seen_ids":[],"last_checked":{},"runs":[]}
        state["seen_ids"] = sorted(set(state.get("seen_ids",[])) | set(seen))
        now = time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime())
        for u in users: state.setdefault("last_checked",{})[u] = now
        state.setdefault("runs",[]).append({"at":now,"mode":"verify-all-zip","checked":stats["checked"],
            "unique":len(seen),"downloaded":stats["downloaded"],"zip":str(zip_path),"stopped":stopped[0]})
        sp.parent.mkdir(parents=True, exist_ok=True)
        sp.write_text(json.dumps(state, ensure_ascii=False, indent=2))
    progress(phase="termine", **{k:v for k,v in manifest.items() if k != "replays"})
    return manifest

def main():
    ap=argparse.ArgumentParser()
    ap.add_argument("--user"); ap.add_argument("--cap",type=int,default=30)
    ap.add_argument("--out",default="replays-telecharges"); ap.add_argument("--analyse-dir")
    ap.add_argument("--local-html",nargs="*")
    ap.add_argument("--users-file"); ap.add_argument("--per-user",type=int,default=2)
    ap.add_argument("--global-cap",type=int,default=300); ap.add_argument("--max-users",type=int,default=3000)
    ap.add_argument("--pause",type=float,default=1.0); ap.add_argument("--state")
    ap.add_argument("--dry-run",action="store_true")
    ap.add_argument("--verify-all",action="store_true",help="verifie tous les pseudos, zip unique")
    ap.add_argument("--zip-out"); ap.add_argument("--workers",type=int,default=8)
    ap.add_argument("--rate",type=float,default=6.0)
    ap.add_argument("--server",help="registered side-server id filter, e.g. dawn; main = all central replays")
    ap.add_argument("--replay-base",help="custom replay host base URL for unregistered servers that expose one")
    ap.add_argument("--file-format",choices=["log","html"],default="log",help="html = one HTML file per battle, deduplicated")
    ap.add_argument("--format",help="battle format filter, e.g. gen9ou (official format id); default: all formats")
    a=ap.parse_args()
    global BASE,SERVER_FILTER,FORMAT_FILTER
    SERVER_FILTER=a.server
    FORMAT_FILTER=a.format
    if a.replay_base: BASE=a.replay_base.rstrip("/")
    if a.verify_all:
        raw=[l.strip() for l in pathlib.Path(a.users_file).read_text(errors="ignore").splitlines() if l.strip()]
        users=[]; _seen_u=set()
        for u in raw:  # pseudos dedoublonnes (normalisation Showdown)
            k=re.sub(r"[^a-z0-9]","",u.lower())
            if k and k not in _seen_u: _seen_u.add(k); users.append(u)
        if a.max_users: users=users[:a.max_users]
        if not a.zip_out:
            print(json.dumps({"erreur":"aucune destination choisie: telechargement annule, aucun ZIP cree"})); return
        zip_out=a.zip_out
        m=verify_all_zip(users, zip_out, a.out, per_user=a.per_user if a.per_user!=2 else 0,
                         global_cap=a.global_cap if a.global_cap!=300 else 20000,
                         workers=a.workers, rate=a.rate, state_path=a.state, file_format=a.file_format)
        print(json.dumps({k:v for k,v in m.items() if k!="replays"},ensure_ascii=False)); return
    if a.users_file:
        batch(a); return
    cap=max(1,min(a.cap,30)); out=pathlib.Path(a.out)
    if a.user: out.mkdir(parents=True,exist_ok=True)
    results=[]
    if a.local_html:
        for f in a.local_html:
            text=pathlib.Path(f).read_text(errors="ignore"); r=analyse_html(text); r["source"]=str(f); results.append(r)
    if a.user:
        rows=search(a.user,cap)
        seen=set()
        for row in rows:
            rid=safe_replay_id(row.get("id"))
            if not rid or rid in seen: continue
            seen.add(rid); dest=out/(rid+".log")
            if not dest.exists():
                status,data=fetch(f"{BASE}/{urllib.parse.quote(rid)}.log")
                if status!=200: raise RuntimeError(f"HTTP {status} {rid}")
                dest.write_bytes(data); time.sleep(1.0)
            r=analyse_log(dest.read_text(errors="ignore")); r.update({"id":rid,"source":str(dest),"sha256":hashlib.sha256(dest.read_bytes()).hexdigest()})
            results.append(r)
    payload={"generated":"25-12-2026","count":len(results),"cap":cap,"public_only":True,"results":results}
    if a.analyse_dir:
        d=pathlib.Path(a.analyse_dir); d.mkdir(parents=True,exist_ok=True)
        (d/"replay-analysis.json").write_text(json.dumps(payload,ensure_ascii=False,indent=2))
    print(json.dumps({"count":len(results),"formats":[r.get("format") for r in results],"winners":[r.get("winner") for r in results]},ensure_ascii=False))
if __name__=="__main__": main()
