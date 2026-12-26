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

DATA = Path(__file__).resolve().parent.parent / "data"
if not (DATA.parent / "src").exists() and (Path(__file__).resolve().parent / "donnees").exists():
    DATA = Path(__file__).resolve().parent / "donnees"


def _chaos(mois, formatid, cutoff=0):
    cache = core.BASE / "donnees" / "usage-cache"
    cache.mkdir(parents=True, exist_ok=True)
    f = cache / f"{mois}-{formatid}-{cutoff}.json"
    if f.exists() and time.time() - f.stat().st_mtime < 7 * 86400:
        return json.loads(f.read_text())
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


# --- 2. Meta explorer: trends, top movers, archetypes, leads, checks -------
def meta_explorer(mois, formatid="gen9ou", mois_avant=None, top=20):
    """Usage trends between two months, archetype pairs, leads, checks."""
    cur = _chaos(mois, formatid).get("data", {})
    rows = sorted(cur.items(), key=lambda kv: -kv[1].get("usage", 0))
    out = {"mois": mois, "format": formatid,
           "top": [{"pokemon": n, "usage_pct": round(v.get("usage", 0) * 100, 2)} for n, v in rows[:top]],
           "leads_top": sorted(((n, round(v.get("Leads", {}).get("", 0) if isinstance(v.get("Leads"), dict) else 0, 4))
                                for n, v in cur.items()), key=lambda kv: -kv[1])[:10]}
    # Archetypes: most frequent teammate pairs, weighted by usage.
    pairs = Counter()
    for name, v in rows[:60]:
        for mate, w in _top(v.get("Teammates"), 6):
            if mate in cur:
                pairs[tuple(sorted((name, mate)))] += w * v.get("usage", 0)
    out["archetypes_paires"] = [{"paire": list(p), "poids": round(w, 4)} for p, w in pairs.most_common(10)]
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
    notes = json.loads(NOTES_FILE.read_text()) if NOTES_FILE.exists() else {}
    if action == "save":
        if not pokemon or note is None:
            raise ValueError("pokemon and note required")
        notes[core.to_id(pokemon)] = {"pokemon": pokemon, "note": note,
                                      "at": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime())}
        NOTES_FILE.write_text(json.dumps(notes, ensure_ascii=False, indent=1))
    return {"notes": notes, "count": len(notes), "file": str(NOTES_FILE)}


def journal_bo3(user, maximum=60):
    """Group a player's public replays into Bo3 sets (same opponent+format,
    within 2 hours), with lead pairs and winrates."""
    rows = core._replay_rows(user=user, maximum=maximum)
    rows = sorted(rows, key=lambda r: r.get("uploadtime") or 0)
    sets, current = [], None
    for r in rows:
        opp = next((p for p in r.get("players", []) if core.to_id(p) != core.to_id(user)), "?")
        key = (core.to_id(opp), r.get("format"))
        ts = r.get("uploadtime") or 0
        if current and current["key"] == key and ts - current["last"] <= 7200 and len(current["games"]) < 5:
            current["games"].append(r); current["last"] = ts
        else:
            if current:
                sets.append(current)
            current = {"key": key, "opponent": opp, "format": r.get("format"),
                       "games": [r], "last": ts}
    if current:
        sets.append(current)
    leads, lead_pairs, wins, losses = Counter(), Counter(), 0, 0
    out_sets = []
    for s in sets:
        sw = sl = 0
        for r in s["games"]:
            try:
                parsed = core._parse_replay_log(core._fetch_replay_log(r["id"]))
            except Exception:
                continue
            side = next((k for k, n in parsed["players"].items() if core.to_id(n) == core.to_id(user)), None)
            other = "p2" if side == "p1" else "p1"
            if side and parsed["species"].get(side):
                leads[parsed["species"][side][0]] += 1
                if parsed["species"].get(other):
                    lead_pairs[(parsed["species"][side][0], parsed["species"][other][0])] += 1
            if parsed["winner"] and core.to_id(parsed["winner"]) == core.to_id(user):
                sw += 1; wins += 1
            elif parsed["winner"]:
                sl += 1; losses += 1
            time.sleep(0.25)
        out_sets.append({"opponent": s["opponent"], "format": s["format"],
                         "games": len(s["games"]), "score": f"{sw}-{sl}",
                         "replay_ids": [g["id"] for g in s["games"]]})
    return {"pseudo": user, "sets": out_sets, "sets_count": len(out_sets),
            "victoires": wins, "defaites": losses,
            "winrate_pct": round(100 * wins / (wins + losses), 1) if wins + losses else None,
            "leads": leads.most_common(10),
            "lead_pairs": [(list(p), c) for p, c in lead_pairs.most_common(10)],
            "notes": journal_notes()["notes"],
            "note": "Bo3 grouping is heuristic (same opponent+format within 2h); public replays only."}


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
def multicalc(attaquant, move, defenseurs, gen=9):
    """Damage of one attacker/move against many defenders at once."""
    results = []
    for d in list(defenseurs)[:20]:
        r = core.damage_calc(attaquant, d, move, gen=gen)
        rng = r.get("range") if isinstance(r, dict) else None
        results.append({"defenseur": d, "range": rng, "desc": r.get("desc") if isinstance(r, dict) else None,
                        "obstacle": r.get("obstacle") if isinstance(r, dict) else None})
    ok = [r for r in results if r["range"]]
    def _ko_probable(r):
        m = re.search(r"\(([0-9.]+) - ([0-9.]+)%\)", r["desc"] or "")
        return bool(m) and float(m.group(2)) >= 100
    return {"attaquant": attaquant, "move": move, "resultats": results,
            "ko_probable": [r["defenseur"] for r in ok if _ko_probable(r)],
            "note": "Ranges from @smogon/calc (MIT), default sets; house-made mass wrapper."}


def speed_benchmarks(pokemon=None, maximum=30):
    tiers = core.speed_tiers(maximum=maximum)
    out = {"benchmarks": tiers}
    if pokemon:
        rows = tiers.get("plus_rapides", [])
        out["pokemon"] = pokemon
        out["plus_rapides_que_lui"] = [r for r in rows if core.to_id(r[0]) != core.to_id(pokemon)]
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
    sets = []
    for n in chosen:
        v = data[n]
        item = (_top(v.get("Items"), 1) or [("", 0)])[0][0]
        ability = (_top(v.get("Abilities"), 1) or [("", 0)])[0][0]
        moves = [m for m, _ in _top(v.get("Moves"), 4)]
        sets.append({"pokemon": n, "item": item, "ability": ability, "moves": moves,
                     "usage_pct": round(v.get("usage", 0) * 100, 2)})
    def _set_paste(s):
        lines = [s["pokemon"] + (f" @ {s['item']}" if s["item"] else "")]
        if s["ability"]:
            lines.append(f"Ability: {s['ability']}")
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
        mois, fmt, avant = (arg.split(":") + ["gen9ou", ""])[:3] if arg else ("2026-11", "gen9ou", "")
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
        mois, fmt = (arg.split(":") + ["gen9ou"])[:2] if arg else ("2026-11", "gen9ou")
        print(json.dumps(generate_team_usage(mois, fmt), ensure_ascii=False, indent=1))
    elif cmd == "probabilites":
        print(json.dumps(probabilites(replay_id=arg or None,
                                      texte=None if arg else sys.stdin.read()),
                         ensure_ascii=False, indent=1))
    else:
        print(json.dumps({"commands": ["meta", "bo3", "planner", "multicalc", "generate", "probabilites"]},
                         ensure_ascii=False, indent=1))
