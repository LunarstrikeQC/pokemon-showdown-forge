#!/usr/bin/env python3
"""Priority features inspired by the main Showdown tools, reimplemented
house-made (no copied code): meta explorer, Bo3 journal / matchup planner,
MultiCalc, visual team sharing + usage-weighted generator, probabilities/hax.

Public data only (Smogon chaos usage, public replays), bounded everywhere.
Licences of the inspiring tools are respected: Showdex (AGPL) and Pikalytics
(proprietary) are NOT copied; @smogon/calc (MIT) is used through the core.
"""
import html, json, math, random, re, time
from collections import Counter, defaultdict
from pathlib import Path

try:
    import showdown_registry_core as core
except ImportError:  # private build: same code under another module name
    import registre_core as core

DATA = core.DATA_DIR
if not (DATA.parent / "src").exists() and (Path(__file__).resolve().parent / "donnees").exists():
    DATA = Path(__file__).resolve().parent / "donnees"


def _chaos(mois, formatid, cutoff=0):
    cache = core.DATA_DIR / "donnees" / "usage-cache"
    cache.mkdir(parents=True, exist_ok=True)
    f = cache / f"{mois}-{formatid}-{cutoff}.json"
    if f.exists() and time.time() - f.stat().st_mtime < 7 * 86400:
        return json.loads(f.read_text(encoding="utf-8"))
    data = core.fetch_json(f"https://www.smogon.com/stats/{mois}/chaos/{formatid}-{cutoff}.json", timeout=60)
    f.write_text(json.dumps(data))
    return data


def _num(v):
    if isinstance(v, (int, float)):
        return v
    if isinstance(v, dict):  # chaos Checks and Counters: {n, p, d}
        return v.get("p") or v.get("n") or max([x for x in v.values() if isinstance(x, (int, float))] or [0])
    return 0


def _top(field, n=10):
    return sorted((field or {}).items(), key=lambda kv: -_num(kv[1]))[:n]


def _leads_top(cur, n=10):
    """Lead ranking. The chaos file often has no 'Leads' field at all:
    then fall back to usage share, clearly labelled, never fake zeros."""
    rows = []
    for name, v in cur.items():
        leads = v.get("Leads") if isinstance(v, dict) else None
        if isinstance(leads, dict) and leads:
            total = sum(x for x in leads.values() if isinstance(x, (int, float)))
            rows.append((name, round(total, 4), "chaos Leads"))
        elif isinstance(leads, (int, float)) and leads:
            rows.append((name, round(leads, 4), "chaos Leads"))
    if rows:
        return [{"pokemon": a, "poids": b, "source": c}
                for a, b, c in sorted(rows, key=lambda kv: -kv[1])[:n]]
    total_usage = sum(v.get("usage", 0) for v in cur.values()) or 1
    est = sorted(cur.items(), key=lambda kv: -kv[1].get("usage", 0))[:n]
    return [{"pokemon": a, "poids": round(v.get("usage", 0) / total_usage, 4),
             "source": "estimation depuis l'usage (pas de champ Leads)"}
            for a, v in est]


# --- 2. Meta explorer: trends, top movers, archetypes, leads, checks -------
def meta_explorer(mois, formatid="gen9ou", mois_avant=None, top=20):
    """Usage trends between two months, archetype pairs, leads, checks."""
    cur = _chaos(mois, formatid).get("data", {})
    rows = sorted(cur.items(), key=lambda kv: -kv[1].get("usage", 0))
    out = {"mois": mois, "format": formatid,
           "top": [{"pokemon": n, "usage_pct": round(v.get("usage", 0) * 100, 2)} for n, v in rows[:top]],
           "leads_top": _leads_top(cur),
           "leads_note": ("Leads from the chaos 'Leads' field when present; "
                          "otherwise estimated from usage and labelled as such.")}
    # Archetypes: most frequent teammate pairs, weighted by usage.
    pairs = Counter()
    for name, v in rows[:60]:
        for mate, w in _top(v.get("Teammates"), 6):
            if mate in cur:
                pairs[tuple(sorted((name, mate)))] += w * v.get("usage", 0)
    total_poids = sum(pairs.values()) or 1
    out["archetypes_paires"] = [{"paire": list(p), "poids": round(w / total_poids, 4),
                                 "poids_brut": round(w, 2)}
                                for p, w in pairs.most_common(10)]
    out["archetypes_note"] = "poids = part normalisée (somme des paires = 1)"
    out["checks_counters_top"] = {
        n: [c for c, val in _top({k: val for k, val in (v.get("Checks and Counters") or {}).items()
                                  if not isinstance(val, dict) or val.get("n", 0) >= 1000}, 3)]
        for n, v in rows[:5]}
    if mois_avant:
        try:
            prev = _chaos(mois_avant, formatid).get("data", {})
            movers = []
            for n, v in cur.items():
                before = prev.get(n, {}).get("usage", 0)
                movers.append((n, round((v.get("usage", 0) - before) * 100, 2)))
            movers.sort(key=lambda kv: -abs(kv[1]))
            out["mois_avant"] = mois_avant
            out["top_movers"] = [{"pokemon": n, "delta_usage_pts": d} for n, d in movers[:top]]
            out["nouveaux_entres_top50"] = [n for n, _ in rows[:50] if n not in prev]
        except Exception as e:
            out["tendances_obstacle"] = str(e)[:200]
    out["source"] = "Smogon chaos usage (public), house-made analysis"
    return out


# --- 3. Bo3 journal, lead pairs, matchup planner, notes --------------------
NOTES_FILE = DATA / "journal-notes.json"


def journal_notes(action="list", pokemon=None, note=None):
    NOTES_FILE.parent.mkdir(parents=True, exist_ok=True)
    notes = json.loads(NOTES_FILE.read_text(encoding="utf-8")) if NOTES_FILE.exists() else {}
    if action == "save":
        if not pokemon or note is None:
            raise ValueError("pokemon and note required")
        notes[core.to_id(pokemon)] = {"pokemon": pokemon, "note": note,
                                      "at": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime())}
        NOTES_FILE.write_text(json.dumps(notes, ensure_ascii=False, indent=1))
    return {"notes": notes, "count": len(notes), "file": str(NOTES_FILE)}


def regrouper_series(rows, user, fenetre_s=7200, max_games=5, cible_victoires=2):
    """Group public replay rows into reliable Bo3-style series.

    Pure/offline. Rules, in order: private rows and rows not involving
    `user` are dropped, replay ids are deduplicated, games are sorted
    chronologically, and a series is keyed by (opponent, format) so
    interleaved opponents do not break each other's series. A new
    series starts when the gap since the previous game of the same key
    exceeds `fenetre_s`, when `max_games` is reached, or when the
    previous series is already decided (`cible_victoires` wins for one
    side, when winners are known). Rows may carry an optional
    ``winner`` name; without it the score stays unknown and grouping
    falls back to opponent+format+window only.
    """
    uid = core.to_id(user)
    seen, clean = set(), []
    for r in rows or []:
        if not isinstance(r, dict) or r.get("private"):
            continue
        rid = r.get("id")
        if rid:
            if rid in seen:
                continue
            seen.add(rid)
        players = [str(x) for x in (r.get("players") or [])]
        if uid not in [core.to_id(x) for x in players]:
            continue
        opp = next((x for x in players if core.to_id(x) != uid), None)
        if not opp:
            continue
        clean.append({**r, "_opponent": opp,
                      "_ts": r.get("uploadtime") or 0})
    clean.sort(key=lambda r: (r["_ts"], str(r.get("id") or "")))
    sets, open_by_key = [], {}

    def _close(key):
        cur = open_by_key.pop(key, None)
        if cur:
            sets.append(cur)

    for r in clean:
        key = (core.to_id(r["_opponent"]), core.to_id(r.get("format") or ""))
        cur = open_by_key.get(key)
        if cur and (r["_ts"] - cur["fin"] > fenetre_s
                    or len(cur["games"]) >= max_games or cur["decidee"]):
            _close(key)
            cur = None
        if cur is None:
            cur = {"opponent": r["_opponent"], "format": r.get("format"),
                   "games": [], "debut": r["_ts"], "fin": r["_ts"],
                   "victoires": 0, "defaites": 0, "decidee": False}
            open_by_key[key] = cur
        cur["games"].append({k: v for k, v in r.items()
                             if not k.startswith("_")})
        cur["fin"] = r["_ts"]
        winner = r.get("winner")
        if winner:
            if core.to_id(winner) == uid:
                cur["victoires"] += 1
            else:
                cur["defaites"] += 1
            cur["decidee"] = max(cur["victoires"], cur["defaites"]) >= cible_victoires
    for key in list(open_by_key):
        _close(key)
    sets.sort(key=lambda s: (s["debut"], core.to_id(s["opponent"])))
    for s in sets:
        s["replay_ids"] = [g.get("id") for g in s["games"]]
        s["score"] = f"{s['victoires']}-{s['defaites']}"
        known = s["victoires"] + s["defaites"]
        s["confiance"] = ("haute" if s["decidee"] or
                          (len(s["games"]) >= 2 and known == len(s["games"]))
                          else "moyenne" if len(s["games"]) >= 2
                          else "faible (partie unique)")
    return sets


def journal_bo3(user, maximum=60):
    """Bo3 journal: fetch public replays, read winners from the logs,
    then group with regrouper_series (opponent+format+window+score)."""
    rows = core._replay_rows(user=user, maximum=maximum)
    parsed_by_id, enriched = {}, []
    for r in rows:
        try:
            parsed = core._parse_replay_log(core._fetch_replay_log(r["id"]))
        except Exception:
            enriched.append(r)
            continue
        parsed_by_id[r["id"]] = parsed
        enriched.append({**r, "winner": parsed["winner"]}
                        if parsed.get("winner") else r)
        time.sleep(0.25)
    rows = enriched
    sets = regrouper_series(rows, user)
    leads, lead_pairs, wins, losses = Counter(), Counter(), 0, 0
    out_sets = []
    for s in sets:
        for g in s["games"]:
            parsed = parsed_by_id.get(g.get("id"))
            if not parsed:
                continue
            side = next((k for k, n in parsed["players"].items()
                         if core.to_id(n) == core.to_id(user)), None)
            other = "p2" if side == "p1" else "p1"
            if side and parsed["species"].get(side):
                leads[parsed["species"][side][0]] += 1
                if parsed["species"].get(other):
                    lead_pairs[(parsed["species"][side][0],
                                parsed["species"][other][0])] += 1
        wins += s["victoires"]; losses += s["defaites"]
        out_sets.append({"opponent": s["opponent"], "format": s["format"],
                         "games": len(s["games"]), "score": s["score"],
                         "decidee": s["decidee"], "confiance": s["confiance"],
                         "debut": s["debut"], "fin": s["fin"],
                         "replay_ids": s["replay_ids"]})
    return {"pseudo": user, "sets": out_sets, "sets_count": len(out_sets),
            "victoires": wins, "defaites": losses,
            "winrate_pct": round(100 * wins / (wins + losses), 1) if wins + losses else None,
            "leads": leads.most_common(10),
            "lead_pairs": [(list(p), c) for p, c in lead_pairs.most_common(10)],
            "notes": journal_notes()["notes"],
            "note": "Series grouped by opponent+format within 2h, split when "
                    "decided (2 wins) or after 5 games; public replays only."}


def matchup_planner(user, opponent, maximum=20):
    """Scout an opponent and turn it into a concrete game plan."""
    scout = core.scout_joueur(opponent, maximum=maximum)
    top_species = [s for s, _ in scout.get("especes", [])[:6]]
    plan = [f"Lead probable adverse : {scout['leads'][0][0]}" if scout.get("leads") else "Lead adverse inconnu",
            "Préparer une réponse aux espèces les plus fréquentes : " + ", ".join(top_species[:4]),
            "Surveiller les moves révélés les plus utilisés : " +
            ", ".join(m for m, _ in scout.get("moves", [])[:5])]
    if scout.get("items_reveles"):
        plan.append("Items révélés à anticiper : " + ", ".join(i for i, _ in scout["items_reveles"][:4]))
    return {"joueur": user, "adversaire": opponent, "scout": scout, "plan": plan}


# --- 4. MultiCalc: mass damage, survival EVs, speed benchmarks -------------
def multicalc(attaquant, move, defenseurs, gen=9, options=None):
    """Damage of one attacker/move against many defenders at once.
    options (talent/objet/statut/terrain...) est passé tel quel au calc
    complet ; sans options, sets par défaut étiquetés comme tels."""
    results = []
    for d in list(defenseurs)[:20]:
        r = (core.damage_calc(attaquant, d, move, gen=gen, options=options)
             if options else core.damage_calc(attaquant, d, move, gen=gen))
        rng = r.get("range") if isinstance(r, dict) else None
        results.append({"defenseur": d, "range": rng, "desc": r.get("desc") if isinstance(r, dict) else None,
                        "obstacle": r.get("obstacle") if isinstance(r, dict) else None})
    ok = [r for r in results if r["range"]]
    def _ko_probable(r):
        m = re.search(r"\(([0-9.]+) - ([0-9.]+)%\)", r["desc"] or "")
        return bool(m) and float(m.group(2)) >= 100
    return {"attaquant": attaquant, "move": move, "resultats": results,
            "ko_probable": [r["defenseur"] for r in ok if _ko_probable(r)],
            "note": "Ranges from @smogon/calc (MIT)" + (", options fournies" if options else ", default sets") + "; house-made mass wrapper."}


def speed_benchmarks(pokemon=None, maximum=30):
    tiers = core.speed_tiers(maximum=maximum)
    out = {"benchmarks": tiers}
    if pokemon:
        rows = tiers.get("plus_rapides", [])
        out["pokemon"] = pokemon
        moi = next((r for r in rows if core.to_id(r[0]) == core.to_id(pokemon)), None)
        if moi is None:
            # Not in the fetched top list: we cannot honestly rank it.
            out["vitesse_base"] = None
            out["plus_rapides_que_lui"] = []
            out["note_vitesse"] = ("espèce absente du top récupéré : "
                                   "classement honnête impossible sans sa vitesse de base")
        else:
            out["vitesse_base"] = moi[1]
            out["plus_rapides_que_lui"] = [r for r in rows if r[1] > moi[1]]
            out["aussi_rapides"] = [r for r in rows
                                    if r[1] == moi[1] and core.to_id(r[0]) != core.to_id(pokemon)]
    out["modificateurs"] = {"choice_scarf": "x1.5", "tailwind": "x2", "trick_room": "ordre inverse",
                            "paralysie": "x0.5", "boost_+1": "x1.5", "boost_+2": "x2"}
    return out


# --- 5. Visual team sharing, usage-weighted generator, tournament import ---
def team_share_html(pastes, title="Team"):
    """Self-contained visual page for one or several teams (house-made,
    no protected assets; species names only)."""
    if isinstance(pastes, str):
        pastes = [pastes]
    cards = []
    for i, paste in enumerate(pastes[:8], 1):
        a = core.analyser_paste(paste)
        mons = "".join(
            f"<div class='mon'><b>{html.escape(s['espece'])}</b>"
            f"<span>{html.escape(s['item'] or '-')}</span>"
            f"<small>{html.escape(s['ability'] or '')}</small>"
            f"<ul>{''.join('<li>' + html.escape(m) + '</li>' for m in s['moves'])}</ul></div>"
            for s in a["sets"])
        cards.append(f"<section><h2>{html.escape(title)} {i}</h2><div class='grid'>{mons}</div>"
                     f"<details><summary>Paste</summary><pre>{html.escape(paste)}</pre></details></section>")
    page = ("<!DOCTYPE html><html lang='en'><head><meta charset='utf-8'>"
            f"<title>{html.escape(title)}</title><style>"
            "body{background:#101623;color:#d7e3f4;font-family:Verdana,sans-serif;margin:24px}"
            "h1{color:#fff;border-bottom:3px solid #c62f3b;padding-bottom:8px}"
            ".grid{display:grid;grid-template-columns:repeat(auto-fit,minmax(180px,1fr));gap:12px}"
            ".mon{background:#1d2739;border:1px solid #2e6db4;border-radius:10px;padding:12px}"
            ".mon b{display:block;font-size:18px}.mon span{color:#f2c14e}.mon small{display:block;color:#9db4d4}"
            "pre{background:#0b0f18;padding:12px;overflow:auto}footer{color:#9db4d4;font-size:12px;margin-top:24px}"
            "</style></head><body>"
            f"<h1>⚔ {html.escape(title)}</h1>{''.join(cards)}"
            "<footer>Unofficial third-party tool · Not affiliated with Nintendo, Game Freak, "
            "Smogon or Pokémon Showdown</footer></body></html>")
    folder = DATA / "team-shares"; folder.mkdir(parents=True, exist_ok=True)
    f = folder / (re.sub(r"[^A-Za-z0-9._-]+", "-", title).strip("-") or "team")
    f = f.with_suffix(".html"); f.write_text(page, encoding="utf-8")
    return {"file": str(f), "teams": len(pastes), "bytes": len(page.encode())}


def generate_team_usage(mois, formatid="gen9ou", seed=None):
    """Usage-weighted random team from public chaos stats, with top sets."""
    rng = random.Random(seed)
    data = _chaos(mois, formatid).get("data", {})
    pool = [(n, v.get("usage", 0)) for n, v in data.items() if v.get("usage", 0) > 0.001]
    chosen, teammates = [], Counter()
    while len(chosen) < 6 and pool:
        weights = []
        for n, u in pool:
            weights.append(u * (1 + teammates.get(n, 0)))
        pick = rng.choices(pool, weights=weights)[0][0]
        chosen.append(pick)
        pool = [(n, u) for n, u in pool if n != pick]
        for mate, w in _top(data[pick].get("Teammates"), 12):
            teammates[mate] += w
    def _beau_nom(nom):
        # Chaos keys are display names, but some caches carry ids
        # ("greattusk"): restore a readable, importable name.
        if nom and nom == nom.lower() and " " not in nom and "-" not in nom:
            return nom[:1].upper() + nom[1:]
        return nom
    sets = []
    for n in chosen:
        v = data[n]
        item = _beau_nom((_top(v.get("Items"), 1) or [("", 0)])[0][0])
        ability = _beau_nom((_top(v.get("Abilities"), 1) or [("", 0)])[0][0])
        moves = [_beau_nom(m) for m, _ in _top(v.get("Moves"), 4)]
        spread = (_top(v.get("Spreads"), 1) or [("", 0)])[0][0]
        nature, evs = "", ""
        if ":" in spread:  # e.g. "Jolly:0/252/0/0/4/252"
            nature, _, nums = spread.partition(":")
            stats = ["HP", "Atk", "Def", "SpA", "SpD", "Spe"]
            parts = [f"{int(x)} {st}" for x, st in zip(nums.split("/"), stats)
                     if x.strip().isdigit() and int(x) > 0]
            evs = " / ".join(parts)
        sets.append({"pokemon": _beau_nom(n), "item": item, "ability": ability,
                     "moves": moves, "nature": nature, "evs": evs,
                     "usage_pct": round(v.get("usage", 0) * 100, 2)})
    def _set_paste(s):
        lines = [s["pokemon"] + (f" @ {s['item']}" if s["item"] else "")]
        if s["ability"]:
            lines.append(f"Ability: {s['ability']}")
        if s.get("evs"):
            lines.append(f"EVs: {s['evs']}")
        if s.get("nature"):
            lines.append(f"{s['nature']} Nature")
        lines += [f"- {m}" for m in s["moves"]]
        return "\n".join(lines)
    paste = "\n\n".join(_set_paste(s) for s in sets)
    return {"mois": mois, "format": formatid, "team": sets, "paste": paste,
            "note": "Usage-weighted from public Smogon chaos stats; house-made generator."}


def import_tournament_teams(url):
    """Fetch a public tournament page (e.g. Limitless) and extract team
    pastes / species mentions. Read-only, bounded, no account."""
    if not re.match(r"https://[A-Za-z0-9.-]+/", url or ""):
        raise ValueError("https URL required")
    import urllib.request
    req = urllib.request.Request(url, headers={"User-Agent": core.UA})
    with urllib.request.urlopen(req, timeout=30) as r:
        text = r.read(2_000_000).decode("utf-8", "replace")
    pastes = re.findall(r"(?:[A-Z][A-Za-z0-9 .'-]+ @ [^\n<]{2,40}\n(?:[^\n<]+\n){2,8})", text)
    species = Counter(re.findall(r"/pokemon/([a-z0-9-]+)", text))
    return {"url": url, "pastes_trouves": [p.strip() for p in pastes[:16]],
            "especes_mentionnees": species.most_common(30),
            "note": "Public page only; verify teams before use."}



# --- 7. Deep replay analysis (offline, downloaded/public logs) ----------
_HAZARD_SOURCES = ("stealth rock", "spikes", "toxic spikes", "sticky web")
_SETUP_FALLBACK = {"swordsdance", "dragondance", "nastyplot", "calmmind",
                   "bulkup", "quiverdance", "shellsmash", "tailglow"}


def _scan_replay_events(txt):
    """Per-side event scan of one replay log (house-made, transparent)."""
    setup_ids = getattr(core, "_ROLES_MOVES", {}).get("setup", _SETUP_FALLBACK)
    ev = {side: Counter() for side in ("p1", "p2")}
    faints = {"p1": [], "p2": []}   # (turn, species)
    active, turn = {}, 0
    for line in (txt or "").splitlines():
        p = line.split("|")
        if len(p) < 2:
            continue
        kind = p[1]
        if kind == "turn" and len(p) > 2:
            try:
                turn = int(p[2])
            except ValueError:
                pass
        elif kind in ("switch", "drag", "replace") and len(p) > 3:
            slot = p[2].strip()
            active[slot] = p[3].split(",")[0].strip()
            if kind in ("switch", "drag") and slot[:2] in ev:
                ev[slot[:2]]["switches"] += 1
        elif kind == "faint" and len(p) > 2:
            slot = p[2].strip()
            side = slot[:2]
            if side in ev:
                ev[side]["faints"] += 1
                species = active.get(slot) or slot.split(":", 1)[-1].strip()
                faints[side].append((turn, species))
                if turn <= 5:
                    ev[side]["faints_precoces"] += 1
        elif kind == "move" and len(p) > 3:
            side = p[2].strip()[:2]
            if side in ev:
                ev[side]["moves"] += 1
                if core.to_id(p[3]) in setup_ids:
                    ev[side]["setup"] += 1
        elif kind == "-miss" and len(p) > 2 and p[2].strip()[:2] in ev:
            ev[p[2].strip()[:2]]["misses"] += 1
        elif kind == "-crit" and len(p) > 2 and p[2].strip()[:2] in ev:
            ev[p[2].strip()[:2]]["crits_subis"] += 1
        elif kind == "cant" and len(p) > 2 and p[2].strip()[:2] in ev:
            ev[p[2].strip()[:2]]["cant_move"] += 1
        elif kind == "-status" and len(p) > 2 and p[2].strip()[:2] in ev:
            ev[p[2].strip()[:2]]["status_subis"] += 1
        elif kind == "-damage" and len(p) > 2 and p[2].strip()[:2] in ev:
            low = line.lower()
            if "[from]" in low and any(h in low for h in _HAZARD_SOURCES):
                ev[p[2].strip()[:2]]["degats_hazards"] += 1
    return {"events": ev, "faints": faints}


def analyse_replays_profonde(entrees, user, min_matchup=2):
    """Deep offline analysis of replay logs from `user`'s perspective.

    `entrees` is a list of log strings or dicts
    {id, format, uploadtime, log}. Returns per-format trends, losing
    and favourable species matchups (revealed species only, minimum
    sample), lead-pair outcomes, recurring-error indicators with
    per-game rates, and a chronological first-half/second-half trend.
    Every indicator is a transparent count over revealed log lines —
    no hidden model, no claim about unrevealed team members.
    """
    uid = core.to_id(user)
    formats, opp_species, own_species, lead_pairs = {}, {}, {}, {}
    totals, games, wins, losses, skipped, turns_total = Counter(), 0, 0, 0, 0, 0
    chrono = []  # (uploadtime, won) for decided games
    for entree in entrees or []:
        if isinstance(entree, dict):
            txt = entree.get("log") or entree.get("texte") or ""
            fmt_hint, ts = entree.get("format"), entree.get("uploadtime") or 0
        else:
            txt, fmt_hint, ts = str(entree), None, 0
        parsed = core._parse_replay_log(txt)
        side = next((k for k, n in parsed["players"].items()
                     if core.to_id(n) == uid), None)
        if not side:
            skipped += 1
            continue
        other = "p2" if side == "p1" else "p1"
        games += 1
        turns_total += parsed["turns"]
        decided = bool(parsed["winner"])
        won = decided and core.to_id(parsed["winner"]) == uid
        if decided:
            wins += won
            losses += not won
            if ts:
                chrono.append((ts, won))
        fmt = fmt_hint or parsed["format"] or "?"
        slot = formats.setdefault(fmt, {"format": fmt, "parties": 0,
                                        "victoires": 0, "defaites": 0,
                                        "tours": 0, "faints": 0, "kos": 0})
        ev = _scan_replay_events(txt)
        mine, theirs = ev["events"][side], ev["events"][other]
        slot["parties"] += 1
        slot["victoires"] += won
        slot["defaites"] += decided and not won
        slot["tours"] += parsed["turns"]
        slot["faints"] += mine["faints"]
        slot["kos"] += theirs["faints"]
        for k in ("misses", "crits_subis", "cant_move", "status_subis",
                  "degats_hazards", "faints_precoces", "switches", "setup",
                  "moves"):
            totals[k] += mine[k]
        totals["faints"] += mine["faints"]
        totals["kos"] += theirs["faints"]
        for name in parsed["species"].get(other, []):
            m = opp_species.setdefault(name, {"pokemon": name, "parties": 0,
                                              "victoires": 0, "defaites": 0})
            m["parties"] += 1
            if decided:
                m["victoires" if won else "defaites"] += 1
        for name in parsed["species"].get(side, []):
            m = own_species.setdefault(name, {"pokemon": name, "parties": 0,
                                              "victoires": 0, "defaites": 0})
            m["parties"] += 1
            if decided:
                m["victoires" if won else "defaites"] += 1
        my_lead = (parsed["species"].get(side) or [None])[0]
        opp_lead = (parsed["species"].get(other) or [None])[0]
        if my_lead and opp_lead:
            lp = lead_pairs.setdefault((my_lead, opp_lead),
                                       {"lead": my_lead, "lead_adverse": opp_lead,
                                        "parties": 0, "victoires": 0, "defaites": 0})
            lp["parties"] += 1
            if decided:
                lp["victoires" if won else "defaites"] += 1

    def _rate(row):
        d = row["victoires"] + row["defaites"]
        return round(100 * row["victoires"] / d, 1) if d else None

    tendances = []
    for slot in sorted(formats.values(), key=lambda x: -x["parties"]):
        tendances.append({**slot, "winrate_pct": _rate(slot),
                          "tours_moyens": round(slot["tours"] / slot["parties"], 1),
                          "faints_par_partie": round(slot["faints"] / slot["parties"], 2),
                          "kos_par_partie": round(slot["kos"] / slot["parties"], 2)})
        tendances[-1].pop("tours"); tendances[-1].pop("faints"); tendances[-1].pop("kos")
    matchups = [{**m, "winrate_pct": _rate(m)} for m in opp_species.values()
                if m["parties"] >= min_matchup and _rate(m) is not None]
    perdants = sorted([m for m in matchups if m["winrate_pct"] <= 40],
                      key=lambda m: (m["winrate_pct"], -m["parties"]))
    favorables = sorted([m for m in matchups if m["winrate_pct"] >= 60],
                        key=lambda m: (-m["winrate_pct"], -m["parties"]))
    propres = sorted([{**m, "winrate_pct": _rate(m)} for m in own_species.values()],
                     key=lambda m: (-m["parties"], m["pokemon"]))
    leads = sorted([{**m, "winrate_pct": _rate(m)} for m in lead_pairs.values()],
                   key=lambda m: (-m["parties"], m["lead"]))
    erreurs = []
    if games:
        def _flag(code, count, seuil, conseil):
            if count / games >= seuil:
                erreurs.append({"code": code, "compte": count,
                                "par_partie": round(count / games, 2),
                                "conseil": conseil})
        _flag("attaques_ratees", totals["misses"], 1.0,
              "Vérifier la précision des moves clés et prévoir un plan B.")
        _flag("faints_precoces", totals["faints_precoces"], 0.3,
              "K.O. subis dès les 5 premiers tours : leads et premiers switches à revoir.")
        _flag("degats_hazards", totals["degats_hazards"], 1.0,
              "Dégâts de hazards répétés : prévoir un removal (Defog/Rapid Spin) ou des Boots.")
        _flag("tours_perdus", totals["cant_move"], 1.0,
              "Tours perdus (paralysie/confusion/sommeil) fréquents : anticiper les statuts.")
        _flag("crits_subis", totals["crits_subis"], 1.0,
              "Crits subis fréquents : ne pas compter sur un seul check défensif.")
        if turns_total and totals["switches"] / turns_total > 0.45:
            erreurs.append({"code": "switches_excessifs",
                            "compte": totals["switches"],
                            "par_partie": round(totals["switches"] / games, 2),
                            "conseil": "Switches très fréquents par tour : risque de perdre l'initiative et de subir les hazards."})
        if totals["faints"] > totals["kos"]:
            erreurs.append({"code": "faints_superieurs_kos",
                            "compte": totals["faints"],
                            "par_partie": round(totals["faints"] / games, 2),
                            "conseil": f"Plus de K.O. subis qu'infligés ({totals['faints']} contre {totals['kos']}) : préserver les checks défensifs plus longtemps."})
    chrono.sort()
    tendance_temps = None
    if len(chrono) >= 4:
        half = len(chrono) // 2
        first, second = chrono[:half], chrono[half:]
        tendance_temps = {
            "premiere_moitie_winrate_pct": round(100 * sum(w for _, w in first) / len(first), 1),
            "seconde_moitie_winrate_pct": round(100 * sum(w for _, w in second) / len(second), 1),
            "parties_datees": len(chrono)}
    return {"pseudo": user, "parties_analysees": games, "ignorees": skipped,
            "victoires": wins, "defaites": losses,
            "winrate_pct": round(100 * wins / (wins + losses), 1) if wins + losses else None,
            "tours_moyens": round(turns_total / games, 1) if games else None,
            "tendances_par_format": tendances,
            "matchups_perdants": perdants[:15],
            "matchups_favorables": favorables[:15],
            "especes_propres": propres[:20],
            "lead_pairs": leads[:15],
            "compteurs": dict(totals),
            "erreurs_recurrentes": erreurs,
            "tendance_temporelle": tendance_temps,
            "note": "Transparent counts over revealed log lines only; "
                    "matchups need >= %d games; unrevealed species are invisible." % min_matchup}


def analyse_replays_locaux_profonde(dossier, user, maximum=500):
    """Deep analysis over downloaded replay files (.log/.txt/.html).

    Recursive (unzipped HTML exports live in subfolders). The cap is
    explicit in the result: total files found, files read, truncated
    flag, and how to read more (raise `maximum`)."""
    folder = Path(dossier)
    maximum = max(1, int(maximum))
    tous = sorted([f for f in folder.rglob("*")
                   if f.is_file() and f.suffix.lower() in (".log", ".txt", ".html")]) \
        if folder.exists() else []
    files = tous[:maximum]
    entrees = []
    for f in files:
        try:
            txt = f.read_text(encoding="utf-8", errors="replace")[:2_000_000]
        except OSError:
            continue
        if "<html" in txt[:2000].lower() or "replaylog-" in txt:
            m = (re.search(r'class="log"[^>]*>(.*?)</script>', txt, re.S)
                 or re.search(r'class="battle-log-data"[^>]*>(.*?)</script>', txt, re.S))
            if m:
                txt = m.group(1)
        entrees.append({"id": f.stem, "uploadtime": int(f.stat().st_mtime),
                        "log": txt})
    out = analyse_replays_profonde(entrees, user)
    out["dossier"] = str(folder)
    out["fichiers_lus"] = len(entrees)
    out["fichiers_total"] = len(tous)
    out["plafond"] = maximum
    out["tronque"] = len(tous) > len(files)
    if out["tronque"]:
        out["note_plafond"] = (f"{len(tous)} fichier(s) de replay dans le "
                               f"dossier (sous-dossiers compris), "
                               f"{len(files)} lu(s) (plafond {maximum}). "
                               "Augmentez le plafond pour tout analyser.")
    return out


def analyse_profonde_interface(pseudo, dossier=None, maximum=500):
    """GUI entry point for deep replay analysis: clear errors instead of
    exceptions, default folder = the toolkit's local replays folder."""
    pseudo = str(pseudo or "").strip()
    if not pseudo:
        return {"erreur": "Entrez votre pseudo (champ Pseudo ci-dessus) "
                          "pour l'analyse profonde."}
    folder = Path(dossier) if dossier else core.REPLAYS_DIR
    if not folder.exists():
        return {"erreur": f"Dossier de replays introuvable: {folder}. "
                          "Téléchargez des replays ou corrigez le dossier.",
                "dossier": str(folder)}
    result = analyse_replays_locaux_profonde(folder, pseudo, maximum)
    if not result.get("fichiers_lus"):
        result["note_dossier"] = ("Aucun replay (.log/.txt/.html) dans ce "
                                  "dossier pour l'instant.")
    return result


# --- 6. Probabilities: unrevealed, hax, crit/miss/confusion/recovery -------
def probabilites(texte=None, replay_id=None):
    """Hax assessment from a replay log: crits, misses, secondary effects,
    confusion, full paralysis, recovery — with plain probabilities."""
    if replay_id:
        texte = core._fetch_replay_log(replay_id)
    texte = texte or ""
    counts = Counter()
    for line in texte.splitlines():
        low = line.lower()
        if "|-crit|" in low: counts["crits"] += 1
        if "|-miss|" in low: counts["misses"] += 1
        if "|-activate|" in low and "confusion" in low: counts["confusion_hits"] += 1
        if "can't move" in low or "cant|" in low: counts["cant_move"] += 1
        if "|-heal|" in low: counts["heals"] += 1
        if "|-status|" in low: counts["status_applied"] += 1
        if "|move|" in low: counts["moves"] += 1
    moves = max(1, counts["moves"])
    return {"compteurs": dict(counts),
            "taux_crit_pct": round(100 * counts["crits"] / moves, 1),
            "taux_miss_pct": round(100 * counts["misses"] / moves, 1),
            "rappels": {"crit_base": "1/24 (~4.17%) par move éligible",
                        "confusion_self_hit": "33% par tour confus",
                        "paralysie_pleine": "25% par tour paralysé",
                        "gel_degel": "20% par tour gelé",
                        "sommeil": "1 à 3 tours"},
            "verdict": ("Part de chance élevée dans ce combat" if counts["crits"] + counts["misses"] >= 4
                        else "Combat plutôt propre côté chance"),
            "note": "Heuristic hax assessment on revealed log lines; house-made."}


def unrevealed_probabilities(revealed, format_species_pool):
    """Probability each unrevealed slot is a given species, from a pool."""
    seen = {core.to_id(r) for r in revealed}
    pool = []
    for s in format_species_pool:
        if core.to_id(s) not in seen:
            seen.add(core.to_id(s))
            pool.append(s)
    n = max(1, len(pool))
    return {"revealed": list(revealed), "pool_size": len(pool),
            "probabilite_par_espece_pct": round(100 / n, 2),
            "candidats": pool[:60],
            "note": "Uniform prior over the supplied pool; refine with usage weights via meta_explorer."}


if __name__ == "__main__":
    import sys
    cmd = sys.argv[1] if len(sys.argv) > 1 else "meta"
    arg = sys.argv[2] if len(sys.argv) > 2 else ""
    if cmd == "meta":
        mois, fmt, avant = (arg.split(":") + ["gen9ou", ""])[:3] if arg else (core.mois_usage_defaut(), "gen9ou", "")
        print(json.dumps(meta_explorer(mois, fmt, avant or None), ensure_ascii=False, indent=1))
    elif cmd == "bo3":
        print(json.dumps(journal_bo3(arg), ensure_ascii=False, indent=1))
    elif cmd == "planner":
        user, _, opp = arg.partition("|")
        print(json.dumps(matchup_planner(user, opp), ensure_ascii=False, indent=1))
    elif cmd == "multicalc":
        atk, move, defs = (arg.split("|") + ["", ""])[:3]
        print(json.dumps(multicalc(atk, move, [d.strip() for d in defs.split(",") if d.strip()]),
                         ensure_ascii=False, indent=1))
    elif cmd == "generate":
        mois, fmt = (arg.split(":") + ["gen9ou"])[:2] if arg else (core.mois_usage_defaut(), "gen9ou")
        print(json.dumps(generate_team_usage(mois, fmt), ensure_ascii=False, indent=1))
    elif cmd == "deep":
        folder, _, user = arg.partition("|")
        print(json.dumps(analyse_replays_locaux_profonde(folder or ".", user),
                         ensure_ascii=False, indent=1))
    elif cmd == "probabilites":
        print(json.dumps(probabilites(replay_id=arg or None,
                                      texte=None if arg else sys.stdin.read()),
                         ensure_ascii=False, indent=1))
    else:
        print(json.dumps({"commands": ["meta", "bo3", "planner", "multicalc", "generate", "probabilites", "deep"]},
                         ensure_ascii=False, indent=1))
