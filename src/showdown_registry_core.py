#!/usr/bin/env python3
"""Showdown Registry Toolkit — coeur commun. Donnees publiques seulement, plafonds partout.
Aucun compte officiel, aucun replay prive, aucun contournement."""
import json, os, re, subprocess, time, urllib.request, urllib.parse
from collections import Counter
from pathlib import Path

UA = "ShowdownRegistryToolkit/1.0 (public data only)"
BASE = Path(os.environ.get("REGISTRE_BASE", "./data"))
OUTILS = BASE / "tools"
BANQUE = BASE / "username-bank" / "usernames.txt"
PSEUDOS_TXT = BASE / "ps-replay-downloader" / "donnees" / "pseudos.txt"
BACKUP = BASE / "ps-replay-downloader" / "donnees" / "pseudos-backup.txt"
# Public toolkit list: data/usernames.txt next to src/, regardless of cwd.
LISTE_PSEUDOS = Path(__file__).resolve().parent.parent / "data" / "usernames.txt"
REPLAYS_DIR = Path(__file__).resolve().parent.parent / "data" / "replays"
COLLECTEUR = Path(__file__).resolve().parent / "collect_usernames.mjs"

def fetch_json(url, timeout=20):
    derniere = None
    for essai in range(3):
        try:
            req = urllib.request.Request(url, headers={"User-Agent": UA, "Accept-Encoding": "identity"})
            with urllib.request.urlopen(req, timeout=timeout) as r:
                return json.loads(r.read().decode("utf-8", "replace"))
        except Exception as e:
            derniere = e
            time.sleep(1 + essai)
    # Repli curl (certains CDN coupent les lectures chunked de urllib)
    out = subprocess.run(["curl", "-sS", "--max-time", str(timeout), "-A", UA, url],
                         capture_output=True, timeout=timeout + 10)
    if out.returncode == 0 and out.stdout:
        return json.loads(out.stdout.decode("utf-8", "replace"))
    raise derniere

def to_id(s):
    return re.sub(r"[^a-z0-9]", "", s.lower())

def profil_joueur(user, maximum=50):
    """Replays publics d'un pseudo via search.json (public, borne)."""
    maximum = max(1, min(int(maximum), 100))
    data = fetch_json("https://replay.pokemonshowdown.com/search.json?user=" + urllib.parse.quote(user))
    rows = [r for r in data if not r.get("private")][:maximum]
    formats, adversaires, ratings = Counter(), Counter(), []
    uid = to_id(user)
    for r in rows:
        formats[r.get("format", "?")] += 1
        for p in r.get("players", []):
            if to_id(p) != uid:
                adversaires[p] += 1
        if r.get("rating"):
            ratings.append(r["rating"])
    return {"pseudo": user, "replays_publics": len(rows),
            "formats": formats.most_common(10),
            "adversaires_frequents": adversaires.most_common(10),
            "rating_moyen_replays": round(sum(ratings) / len(ratings), 1) if ratings else None,
            "derniers": [{"id": r["id"], "format": r.get("format"), "players": r.get("players"),
                          "rating": r.get("rating")} for r in rows[:10]]}

def ladder(formatid, top=25):
    top = max(1, min(int(top), 100))
    data = fetch_json(f"https://pokemonshowdown.com/ladder/{urllib.parse.quote(formatid)}.json")
    return {"format": data.get("format", formatid),
            "top": [{"rang": i + 1, "pseudo": t["username"], "elo": round(t.get("elo", 0)),
                     "gxe": t.get("gxe"), "v": t.get("w"), "d": t.get("l")}
                    for i, t in enumerate(data.get("toplist", [])[:top])]}

def usage_top(mois, formatid, top=20, cutoff=0):
    """Stats d'usage Smogon publiques (chaos), cache local."""
    cache = BASE / "." / "donnees" / "usage-cache"
    cache.mkdir(parents=True, exist_ok=True)
    f = cache / f"{mois}-{formatid}-{cutoff}.json"
    if f.exists() and time.time() - f.stat().st_mtime < 7 * 86400:
        data = json.loads(f.read_text())
    else:
        data = fetch_json(f"https://www.smogon.com/stats/{mois}/chaos/{formatid}-{cutoff}.json", timeout=60)
        f.write_text(json.dumps(data))
    info = data.get("info", {})
    mons = data.get("data", {})
    rows = sorted(mons.items(), key=lambda kv: -kv[1].get("usage", 0))[:top]
    return {"mois": mois, "format": formatid, "combats": info.get("number of battles"),
            "top": [{"pokemon": n, "usage_pct": round(v.get("usage", 0) * 100, 2),
                     "moves_top": [m for m, _ in sorted(v.get("Moves", {}).items(), key=lambda kv: -kv[1])[:4]],
                     "items_top": [i for i, _ in sorted(v.get("Items", {}).items(), key=lambda kv: -kv[1])[:3]]}
                    for n, v in rows]}

def etat_replays_locaux(dossier=None):
    """Count/size of locally stored replay logs (for the purge warning)."""
    d = Path(dossier) if dossier else REPLAYS_DIR
    fichiers = sorted(d.glob("*.log")) if d.exists() else []
    return {"dossier": str(d), "replays": len(fichiers),
            "octets": sum(f.stat().st_size for f in fichiers)}

def purger_tous_replays(dossier=None):
    """MANUAL purge only, called after an explicit user confirmation in the UI.
    Deletes every local replay log (*.log) in the replays folder. Usernames,
    ZIP exports and everything else are left untouched. Never automatic."""
    d = Path(dossier) if dossier else REPLAYS_DIR
    fichiers = sorted(d.glob("*.log")) if d.exists() else []
    octets = sum(f.stat().st_size for f in fichiers)
    for f in fichiers:
        f.unlink()
    return {"dossier": str(d), "replays_supprimes": len(fichiers), "octets_supprimes": octets}

def analyser_replays_locaux(racine=None, maximum=500):
    """Especes, moves, leads, vainqueurs depuis les .log locaux deja telecharges."""
    racine = Path(racine) if racine else BASE
    especes, moves, leads, vainqueurs, formats = Counter(), Counter(), Counter(), Counter(), Counter()
    n = 0
    for f in sorted(racine.rglob("*.log")):
        if n >= maximum:
            break
        try:
            txt = f.read_text(errors="replace")
        except OSError:
            continue
        if "|player|" not in txt:
            continue
        n += 1
        for m in re.finditer(r"\|poke\|p[12]\|([^|,]+)", txt):
            especes[m.group(1).strip()] += 1
        for m in re.finditer(r"\|move\|p[12][a-z]?: [^|]+\|([^|]+)\|", txt):
            moves[m.group(1).strip()] += 1
        for m in re.finditer(r"\|switch\|p[12][a-z]?: [^|]+\|([^|,]+)", txt):
            leads[m.group(1).strip()] += 1
            break
        w = re.search(r"\|win\|(.+)", txt)
        if w:
            vainqueurs[w.group(1).strip()] += 1
        t = re.search(r"\|tier\|(.+)", txt)
        if t:
            formats[t.group(1).strip()] += 1
    return {"replays_analyses": n, "formats": formats.most_common(10),
            "especes_top": especes.most_common(15), "moves_top": moves.most_common(15),
            "leads_top": leads.most_common(10), "vainqueurs_top": vainqueurs.most_common(10)}

def analyser_paste(texte):
    """Parse un paste Showdown : especes, items, moves, couverture simple."""
    sets = []
    for bloc in re.split(r"\n\s*\n", texte.strip()):
        lignes = [l.strip() for l in bloc.splitlines() if l.strip()]
        if not lignes:
            continue
        tete = lignes[0]
        espece = tete.split("@")[0].strip()
        if "(" in espece and espece.endswith(")"):
            espece = espece[espece.rindex("(") + 1:-1]
        item = tete.split("@", 1)[1].strip() if "@" in tete else ""
        moves = [l[2:].strip() for l in lignes if l.startswith("- ")]
        ability = next((l.split(":", 1)[1].strip() for l in lignes if l.lower().startswith("ability:")), "")
        sets.append({"espece": espece, "item": item, "ability": ability, "moves": moves})
    return {"pokemon": len(sets), "sets": sets,
            "moves_uniques": sorted({m for s in sets for m in s["moves"]})}

def analyser_saisie_pseudos(texte):
    """Parse usernames entered one by one, comma-separated, or one per line.

    Semicolons and tabs are accepted as separators too. Display spelling is
    preserved; deduplication uses Showdown's normalized ID (lowercase,
    alphanumeric only), so ``Some User``, ``someuser`` and ``SOME-USER``
    count as the same username.
    """
    pseudos, invalides, vus = [], [], set()
    for morceau in re.split(r"[,;\t\r\n]+", texte or ""):
        pseudo = " ".join(morceau.strip().strip("\"'").split())
        if not pseudo:
            continue
        identifiant = to_id(pseudo)
        if not identifiant:
            invalides.append(pseudo)
        elif identifiant not in vus:
            vus.add(identifiant)
            pseudos.append(pseudo)
    return {"pseudos": pseudos, "invalides": invalides}


def ajouter_pseudos(texte, chemin=None):
    """Add one or many usernames to usernames.txt, deduplicated by Showdown ID."""
    chemin = Path(chemin) if chemin else LISTE_PSEUDOS
    existants, vus = [], set()
    if chemin.exists():
        for ligne in chemin.read_text(encoding="utf-8", errors="replace").splitlines():
            pseudo = " ".join(ligne.strip().split())
            identifiant = to_id(pseudo)
            if pseudo and identifiant and identifiant not in vus:
                vus.add(identifiant)
                existants.append(pseudo)

    analyse = analyser_saisie_pseudos(texte)
    ajoutes, doublons = [], []
    for pseudo in analyse["pseudos"]:
        identifiant = to_id(pseudo)
        if identifiant in vus:
            doublons.append(pseudo)
        else:
            vus.add(identifiant)
            existants.append(pseudo)
            ajoutes.append(pseudo)

    chemin.parent.mkdir(parents=True, exist_ok=True)
    contenu = "\n".join(existants) + ("\n" if existants else "")
    temporaire = chemin.with_name(chemin.name + ".tmp")
    temporaire.write_text(contenu, encoding="utf-8")
    temporaire.replace(chemin)
    return {
        "fichier": str(chemin),
        "ajoutes": ajoutes,
        "nombre_ajoutes": len(ajoutes),
        "doublons_ignores": doublons,
        "invalides_ignores": analyse["invalides"],
        "total": len(existants),
    }


def _lancer_collecteur(arguments, timeout=240):
    """Run the guest, read-only username collector and parse its JSON summary.

    The summary contains counts and room metadata only, never a username list.
    Collected names are written locally to data/usernames.txt (git-ignored).
    """
    out = subprocess.run(["node", str(COLLECTEUR), *arguments],
                         capture_output=True, text=True, timeout=timeout)
    texte = (out.stdout or "").strip()
    try:
        resultat = json.loads(texte)
    except Exception:
        raise RuntimeError((out.stderr or texte or "collecteur sans réponse").strip()[-500:])
    if out.returncode != 0:
        raise RuntimeError(resultat.get("error") or f"collecteur: code {out.returncode}")
    return resultat


def lister_salons_publics():
    """List every public room (main + side rooms) the user can choose from."""
    return _lancer_collecteur(["--list-rooms"], timeout=60)


def collecter_pseudos(selection="all"):
    """Collect connected usernames from all public rooms, or precise room(s).

    ``selection`` is ``"all"`` (default: every public room in one run), one
    room id/title, several comma-separated rooms, or a list/tuple of rooms.
    A precise room choice stays precise: public-battle players are only
    sampled in all-rooms mode. Names are unioned/deduplicated locally into
    data/usernames.txt; nothing is uploaded.
    """
    if selection is None or (isinstance(selection, str) and selection.strip().lower() in ("", "all", "*")):
        return _lancer_collecteur(["all"])
    if isinstance(selection, (list, tuple, set)):
        salons = [str(x).strip() for x in selection if str(x).strip()]
    else:
        salons = [x.strip() for x in re.split(r"[,;\n]+", str(selection)) if x.strip()]
    salons = [s for s in salons if to_id(s)][:150]
    if not salons:
        raise ValueError("aucun salon précis demandé")
    if len(salons) == 1:
        return _lancer_collecteur(["--room", salons[0]])
    return _lancer_collecteur(["--rooms", ",".join(salons)])


def banque():
    out = {}
    for nom, p in [("banque_15min", BANQUE), ("pseudos_txt", PSEUDOS_TXT), ("backup", BACKUP)]:
        out[nom] = sum(1 for _ in p.open(errors="replace")) if p.exists() else None
    return out

def chercher_pseudo(motif, maximum=50):
    motif = motif.lower()
    for p in (BANQUE, PSEUDOS_TXT):
        if p.exists():
            return [l.strip() for l in p.open(errors="replace") if motif in l.lower()][:maximum]
    return []

def inventaire_outils():
    rows = []
    if OUTILS.exists():
        for d in sorted(OUTILS.iterdir()):
            if not d.is_dir():
                continue
            lic = next((x.name for x in d.iterdir() if x.name.lower().startswith(("license", "licence", "copying"))), "AUCUNE (usage prive)")
            taille = sum(f.stat().st_size for f in d.rglob("*") if f.is_file())
            rows.append({"outil": d.name, "licence_fichier": lic, "mio": round(taille / 1048576, 1)})
    return rows

def speed_tiers(maximum=30):
    """Vitesses de base depuis le pokedex telecharge (smogon/pokemon-showdown, MIT)."""
    f = OUTILS / "smogon_pokemon-showdown" / "data" / "pokedex.ts"
    if not f.exists():
        return {"obstacle": "pokedex.ts absent"}
    txt = f.read_text(errors="replace")
    rows = []
    for m in re.finditer(r"^\t(\w+): \{.*?name: \"([^\"]+)\".*?baseStats: \{[^}]*spe: (\d+)", txt, re.S | re.M):
        rows.append((m.group(2), int(m.group(3))))
    rows = sorted(set(rows), key=lambda x: -x[1])[:maximum]
    return {"source": "data/pokedex.ts (MIT)", "plus_rapides": rows}

def damage_calc(attaquant, defenseur, move, gen=9):
    """Pont @smogon/calc installe localement (MIT), aucun reseau."""
    script = BASE / "." / "calc-bridge.mjs"
    if not script.exists():
        return {"obstacle": "calc-bridge.mjs absent"}
    out = subprocess.run(["node", str(script), attaquant, defenseur, move, str(gen)],
                         capture_output=True, text=True, timeout=30)
    if out.returncode != 0:
        return {"obstacle": out.stderr.strip()[-300:]}
    return json.loads(out.stdout)

if __name__ == "__main__":
    import sys
    cmd = sys.argv[1] if len(sys.argv) > 1 else "banque"
    arg = sys.argv[2] if len(sys.argv) > 2 else ""
    if cmd == "profil":
        print(json.dumps(profil_joueur(arg), ensure_ascii=False, indent=1))
    elif cmd == "ladder":
        print(json.dumps(ladder(arg or "gen9ou"), ensure_ascii=False, indent=1))
    elif cmd == "usage":
        mois, fmt = (arg.split(":") + ["gen9ou"])[:2] if arg else ("2026-11", "gen9ou")
        print(json.dumps(usage_top(mois, fmt), ensure_ascii=False, indent=1))
    elif cmd == "replays":
        print(json.dumps(analyser_replays_locaux(), ensure_ascii=False, indent=1))
    elif cmd == "outils":
        print(json.dumps(inventaire_outils(), ensure_ascii=False, indent=1))
    elif cmd in ("rooms", "list-rooms", "salons"):
        print(json.dumps(lister_salons_publics(), ensure_ascii=False, indent=1))
    elif cmd in ("collect", "collecter"):
        print(json.dumps(collecter_pseudos(arg or "all"), ensure_ascii=False, indent=1))
    elif cmd in ("ajouter", "add-usernames"):
        # Names may be passed as one comma-separated argument or piped on stdin,
        # one per line. They are deduplicated into data/usernames.txt.
        saisie = arg if arg else sys.stdin.read()
        print(json.dumps(ajouter_pseudos(saisie), ensure_ascii=False, indent=1))
    else:
        print(json.dumps(banque(), ensure_ascii=False, indent=1))
