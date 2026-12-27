#!/usr/bin/env python3
"""Adaptation serveur privee inspiree de PsReplayDownloader (extension Chrome).
Replays publics seulement, lecture seule, plafond et pauses. Aucun compte officiel.
"""
import argparse, collections, gzip, concurrent.futures, csv, hashlib, io, json, os, re, threading, time, urllib.parse, urllib.request, urllib.error, pathlib, sys, zipfile
BASE="https://replay.pokemonshowdown.com"
SERVER_FILTER=None
FORMAT_FILTER=None
def replay_matches_format(row):
    if not FORMAT_FILTER: return True
    return re.sub(r'[^a-z0-9]','',str(row.get('format','')).lower())==re.sub(r'[^a-z0-9]','',FORMAT_FILTER.lower())
def replay_matches_server(rid):
    if not SERVER_FILTER or SERVER_FILTER in ("main","showdown"): return True
    return str(rid).startswith(SERVER_FILTER+"-")
try:
    from version import user_agent as _ua
except ImportError:
    def _ua(detail):
        import json as _json, pathlib as _pl
        try:
            v=_json.loads((_pl.Path(__file__).resolve().parent.parent/"package.json").read_text())["version"]
        except Exception:
            v="1.3.0"
        return f"PokemonShowdownForge/{v} ({detail})"
UA=_ua("public replays read-only")
MAX_RATE=10.0  # responsible ceiling: more downloaders must not raise the total
_RID_RE=re.compile(r"^[a-z0-9]+(?:-[a-z0-9]+)*$")
def safe_replay_id(rid):
    """Replay IDs come from the network and become file/ZIP paths:
    only accept the plain Showdown shape (letters, digits, hyphens)."""
    rid=str(rid or "")
    return rid if _RID_RE.match(rid) else None

def _now_iso():
    return time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime())
def _atomic_write_json(path, payload):
    """Write JSON so a power cut mid-write can never corrupt the state:
    write a sibling .tmp file, fsync, then atomically replace."""
    path=pathlib.Path(path); path.parent.mkdir(parents=True,exist_ok=True)
    tmp=path.with_name(path.name+".tmp")
    with open(tmp,"w",encoding="utf-8") as fh:
        json.dump(payload,fh,ensure_ascii=False,indent=2); fh.flush(); os.fsync(fh.fileno())
    os.replace(tmp,path)
def _atomic_write_bytes(path, data):
    """Same guarantee for a replay file: a half-written download stays a
    visible .part file and is never mistaken for a complete replay."""
    path=pathlib.Path(path); part=path.with_name(path.name+".part")
    with open(part,"wb") as fh:
        fh.write(data); fh.flush(); os.fsync(fh.fileno())
    os.replace(part,path)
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
    users=[l.strip() for l in pathlib.Path(a.users_file).read_text(encoding="utf-8", errors="ignore").splitlines() if l.strip()]
    state_path=pathlib.Path(a.state) if a.state else pathlib.Path(a.out).parent/"etat-replays-samedi.json"
    state=json.loads(state_path.read_text(encoding="utf-8")) if state_path.exists() else {"seen_ids":[],"last_checked":{},"runs":[]}
    seen=set(state.get("seen_ids",[])); last=state.get("last_checked",{})
    _persisted_seen=set(seen)  # a dry run must never mark replays as done
    users.sort(key=lambda u:(last.get(u,""),u.lower()))
    todo=users[:max(1,a.max_users)] if a.max_users else users
    out=pathlib.Path(a.out); out.mkdir(parents=True,exist_ok=True)
    checked=downloaded=0; stopped=None; results=[]
    def save_state(status):
        # Visible, resumable checkpoint: rewritten atomically after every
        # user, so a cut never loses which replays are already on disk.
        state["seen_ids"]=sorted(_persisted_seen if a.dry_run else seen)
        state["last_checked"]=last
        state["resume"]={"status":status,"updated_at":_now_iso(),
            "checked_this_run":checked,"downloaded_this_run":downloaded,
            "seen_total":len(seen),"stopped":stopped,
            "how_to_resume":"re-run the same command; seen replays are skipped"}
        _atomic_write_json(state_path,state)
    save_state("running")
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
            dest=out/(rid+".log"); _atomic_write_bytes(dest,data); seen.add(rid); downloaded+=1
            r=analyse_log(data.decode(errors="ignore")); r.update({"id":rid,"pseudo":user,"sha256":hashlib.sha256(data).hexdigest()})
            results.append(r); time.sleep(a.pause)
        last[user]=time.strftime("%Y-%m-%dT%H:%M:%SZ",time.gmtime())
        save_state("stopped" if stopped else "running")
        if stopped: break
    state["seen_ids"]=sorted(_persisted_seen if a.dry_run else seen)
    state["last_checked"]=last
    state.setdefault("runs",[]).append({"at":time.strftime("%Y-%m-%dT%H:%M:%SZ",time.gmtime()),
        "banque":len(users),"checked":checked,"downloaded":downloaded,"stopped":stopped,"dry_run":bool(a.dry_run)})
    save_state("stopped" if stopped else "complete")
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
                   rate=6.0, state_path=None, progress=None, file_format="log",
                   format_filter=None, checkpoint_path=None, resume=True):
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
    sont conserves jusqu'a ce que l'utilisateur les efface lui-meme.

    Reprise apres coupure : un point de reprise VISIBLE et persistant
    (``download-resume-state.json`` dans le dossier de sortie, ou
    ``checkpoint_path``) est reecrit atomiquement pendant le travail.
    Relancer la meme commande reprend ou ca s'etait arrete : pseudos deja
    verifies non re-cherches, replays deja sur disque non re-telecharges,
    dedoublonnage (id + sha256) conserve. Un telechargement interrompu
    reste un fichier ``.part`` visible, jamais compte comme complet.
    Le rythme poli et l'arret immediat sur 403/429 sont inchanges ; apres
    un tel arret, seule une relance manuelle reprend. Le point de reprise
    reste local : il n'est jamais mis dans le ZIP."""
    progress = progress or (lambda **kw: print(json.dumps(kw, ensure_ascii=False), flush=True))
    out = pathlib.Path(out_dir); out.mkdir(parents=True, exist_ok=True)
    zip_path = pathlib.Path(zip_path).expanduser()
    if not zip_path.is_absolute(): zip_path = pathlib.Path.cwd() / zip_path
    zip_path.parent.mkdir(parents=True, exist_ok=True)
    ckpt_path = (pathlib.Path(checkpoint_path) if checkpoint_path
                 else out / "download-resume-state.json")
    # Fingerprint of the job shape: resuming a DIFFERENT job (other list,
    # format, server, caps) must never silently mix two downloads.
    fingerprint = hashlib.sha256(json.dumps({
        "users": [re.sub(r"[^a-z0-9]", "", u.lower()) for u in users],
        "per_user": per_user, "global_cap": global_cap, "ext": ext,
        "format_filter": FORMAT_FILTER, "server_filter": SERVER_FILTER,
        "base": BASE}, sort_keys=True).encode()).hexdigest()
    limiter = RateLimiter(min(rate, MAX_RATE)); stop = threading.Event(); stopped = [None]
    seen = {}; hashes = {}; lock = threading.Lock(); ckpt_lock = threading.Lock()
    checked_users = set()
    stats = {"checked":0,"found":0,"downloaded":0,"reused":0,"errors":0,"duplicates":0}
    known_duplicates = {}  # rid -> duplicate_of, remembered from a finished run
    resumed = {"resumed": False, "users_already_checked": 0,
               "replays_already_known": 0, "files_already_present": 0}
    _ckpt_last = [0.0]; _ckpt_pending = [0]
    def save_checkpoint(status, force=False):
        # Throttled (at most ~1 write / 2 s or 50 downloads) so a 20k-replay
        # job does not spend its time rewriting JSON; forced on every
        # phase change, stop and completion. Files already on disk are
        # reused even if the last seconds of checkpoint were lost.
        with ckpt_lock:
            _ckpt_pending[0] += 1
            now = time.monotonic()
            if not force and now - _ckpt_last[0] < 2.0 and _ckpt_pending[0] < 50:
                return
            _ckpt_last[0] = now; _ckpt_pending[0] = 0
            with lock:
                payload = {
                    "kind": "pokemon-showdown-forge/replay-download-resume",
                    "version": 1, "status": status, "updated_at": _now_iso(),
                    "fingerprint": fingerprint,
                    "how_to_resume": ("re-run the same download; checked users "
                                      "are skipped and files already on disk "
                                      "are reused, never re-downloaded"),
                    "users_total": len(users),
                    "checked_users": sorted(checked_users),
                    "seen": seen, "hashes": hashes, "stats": dict(stats),
                    "stopped": stopped[0], "file_format": ext,
                    "format_filter": FORMAT_FILTER,
                    "server_filter": SERVER_FILTER}
            try:
                _atomic_write_json(ckpt_path, payload)
            except Exception:
                pass  # checkpoint trouble must not kill the download itself
    # --- Resume: reload a matching, unfinished checkpoint -----------------
    if resume and ckpt_path.exists():
        try:
            old = json.loads(ckpt_path.read_text(encoding="utf-8"))
        except Exception:
            old = None
        if (isinstance(old, dict) and old.get("fingerprint") == fingerprint
                and old.get("status") == "complete"):
            # Fresh verification (new replays may exist), but remember which
            # ids were content-duplicates so they are not re-downloaded
            # just to be deduplicated again.
            hashes = dict(old.get("hashes") or {})
            known_duplicates = {rid: meta["duplicate_of"]
                                for rid, meta in (old.get("seen") or {}).items()
                                if isinstance(meta, dict) and meta.get("duplicate_of")}
        elif (isinstance(old, dict) and old.get("fingerprint") == fingerprint
                and old.get("status") in ("running", "interrupted", "stopped")):
            seen = {rid: dict(meta) for rid, meta in (old.get("seen") or {}).items()
                    if safe_replay_id(rid)}
            hashes = dict(old.get("hashes") or {})
            checked_users = set(old.get("checked_users") or []) & set(users)
            for key in stats:
                if isinstance((old.get("stats") or {}).get(key), int):
                    stats[key] = old["stats"][key]
            stats["checked"] = len(checked_users)
            present = 0
            for rid in seen:  # reconcile disk vs checkpoint, restore dedup
                f = out / (rid + "." + ext)
                if f.exists() and f.stat().st_size > 0:
                    present += 1
                    h = hashlib.sha256(f.read_bytes()).hexdigest()
                    if h in hashes and hashes[h] != rid:
                        seen[rid]["duplicate_of"] = hashes[h]
                    else:
                        hashes[h] = rid
            resumed = {"resumed": True,
                       "users_already_checked": len(checked_users),
                       "replays_already_known": len(seen),
                       "files_already_present": present,
                       "previous_status": old.get("status"),
                       "previous_stopped": old.get("stopped")}
    progress(phase="reprise" if resumed["resumed"] else "demarrage",
             checkpoint=str(ckpt_path), pseudos_total=len(users), **resumed)
    save_checkpoint("running", force=True)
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
        if stop.is_set() or user in checked_users: return
        try: rows = search_all(user)
        except Exception:
            # Not marked checked: a resume will retry this user. A 403/429
            # still stops the whole run immediately (stop event is set).
            with lock: stats["errors"] += 1
            save_checkpoint("stopped" if stop.is_set() else "running", force=stop.is_set())
            return
        with lock:
            checked_users.add(user)
            stats["checked"] = len(checked_users); stats["found"] += len(rows)
            todo = []
            for r in rows:
                rid = safe_replay_id(r.get("id"))
                if rid and rid in seen:
                    stats["duplicates"] += 1  # meme combat vu via un autre pseudo
                elif rid and (global_cap<=0 or len(seen) < global_cap):
                    seen[rid] = {"id":rid,"pseudo":user,"format":r.get("format"),
                                 "players":r.get("players"),"rating":r.get("rating")}
                    if rid in known_duplicates:
                        seen[rid]["duplicate_of"] = known_duplicates[rid]
                        stats["duplicates"] += 1
                    else:
                        todo.append(rid)
            snap = dict(stats); snap["unique"] = len(seen)
        save_checkpoint("running")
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
            save_checkpoint("running")
            return
        url = f"{BASE}/{urllib.parse.quote(rid)}" + ("" if ext == "html" else ".log")
        try:
            status, data = fetch_limited(url)
        except Exception:
            with lock: stats["errors"] += 1
            save_checkpoint("stopped" if stop.is_set() else "running", force=stop.is_set())
            return
        if status == 200 and data and (ext != "html" or (b"replaylog-" in data or b"battle-log-data" in data)):
            with lock:
                h = hashlib.sha256(data).hexdigest()
                if h in hashes and hashes[h] != rid:
                    seen[rid]["duplicate_of"] = hashes[h]; stats["duplicates"] += 1
                    dup = True
                else:
                    hashes[h] = rid; dup = False
            if dup:
                save_checkpoint("running"); return
            _atomic_write_bytes(dest, data)  # .part until complete, then rename
            with lock: stats["downloaded"] += 1
            save_checkpoint("running")
        elif status == 200:
            with lock: stats["errors"] += 1
            save_checkpoint("running")
    download_pool = concurrent.futures.ThreadPoolExecutor(max_workers=max(1, min(workers, 8)))
    download_futures = []
    try:
        # Requeue downloads known from the checkpoint but not on disk yet
        # (cut between search and download, or a leftover .part file).
        for rid in sorted(seen):
            if seen[rid].get("duplicate_of"): continue
            dest = out / (rid + "." + ext)
            if not (dest.exists() and dest.stat().st_size > 0):
                download_futures.append(download_pool.submit(download_one, rid))
        with concurrent.futures.ThreadPoolExecutor(max_workers=max(1, min(workers, 8))) as ex:
            list(ex.map(work, users))
        for fut in download_futures:
            try: fut.result()
            except Exception: pass
    except BaseException:
        # Hard cut (Ctrl+C, kill signal handled by Python...): leave a
        # truthful, resumable checkpoint behind, then propagate.
        save_checkpoint("interrupted", force=True)
        download_pool.shutdown(wait=False)
        raise
    download_pool.shutdown(wait=True)
    save_checkpoint("stopped" if stopped[0] else "complete", force=True)
    # Zip unique : replays + manifest + index
    manifest = {"generated": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()),
                "pseudos_verifies": stats["checked"], "pseudos_total": len(users),
                "replays_uniques": len(seen), "telecharges": stats["downloaded"],
                "reutilises_locaux": stats["reused"], "erreurs": stats["errors"],
                "doublons_elimines": stats["duplicates"], "format_fichier": ext,
                "stopped": stopped[0], "public_only": True, "filtre_format": FORMAT_FILTER,
                "reprise": resumed, "point_de_reprise": str(ckpt_path),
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
        state = json.loads(sp.read_text(encoding="utf-8")) if sp.exists() else {"seen_ids":[],"last_checked":{},"runs":[]}
        state["seen_ids"] = sorted(set(state.get("seen_ids",[])) | set(seen))
        now = time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime())
        for u in checked_users: state.setdefault("last_checked",{})[u] = now
        state.setdefault("runs",[]).append({"at":now,"mode":"verify-all-zip","checked":stats["checked"],
            "unique":len(seen),"downloaded":stats["downloaded"],"zip":str(zip_path),"stopped":stopped[0],
            "resumed":resumed["resumed"]})
        _atomic_write_json(sp, state)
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
    ap.add_argument("--checkpoint",help="resume checkpoint file (default: download-resume-state.json in --out)")
    ap.add_argument("--no-resume",action="store_true",help="ignore any resume checkpoint and start the verification over (files on disk are still reused)")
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
        raw=[l.strip() for l in pathlib.Path(a.users_file).read_text(encoding="utf-8", errors="ignore").splitlines() if l.strip()]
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
                         workers=a.workers, rate=a.rate, state_path=a.state, file_format=a.file_format,
                         checkpoint_path=a.checkpoint, resume=not a.no_resume)
        print(json.dumps({k:v for k,v in m.items() if k!="replays"},ensure_ascii=False)); return
    if a.users_file:
        batch(a); return
    cap=max(1,min(a.cap,30)); out=pathlib.Path(a.out)
    if a.user: out.mkdir(parents=True,exist_ok=True)
    results=[]
    if a.local_html:
        for f in a.local_html:
            text=pathlib.Path(f).read_text(encoding="utf-8", errors="ignore"); r=analyse_html(text); r["source"]=str(f); results.append(r)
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
                _atomic_write_bytes(dest,data); time.sleep(1.0)
            r=analyse_log(dest.read_text(encoding="utf-8", errors="ignore")); r.update({"id":rid,"source":str(dest),"sha256":hashlib.sha256(dest.read_bytes()).hexdigest()})
            results.append(r)
    payload={"generated":time.strftime("%Y-%m-%d"),"count":len(results),"cap":cap,"public_only":True,"results":results}
    if a.analyse_dir:
        d=pathlib.Path(a.analyse_dir); d.mkdir(parents=True,exist_ok=True)
        (d/"replay-analysis.json").write_text(json.dumps(payload,ensure_ascii=False,indent=2))
    print(json.dumps({"count":len(results),"formats":[r.get("format") for r in results],"winners":[r.get("winner") for r in results]},ensure_ascii=False))
if __name__=="__main__": main()
