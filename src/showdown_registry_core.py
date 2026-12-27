#!/usr/bin/env python3
"""Pokemon Showdown Forge — coeur commun. Donnees publiques seulement, plafonds partout.
Aucun compte officiel, aucun replay prive, aucun contournement."""
import datetime, json, os, re, subprocess, time, urllib.request, urllib.parse
from collections import Counter
from pathlib import Path

try:
    from version import VERSION, user_agent
except ImportError:  # imported as a package/module from elsewhere
    import sys as _sys; _sys.path.insert(0, str(Path(__file__).resolve().parent))
    from version import VERSION, user_agent
UA = user_agent("public data only")
_DATA_DEFAUT = Path(__file__).resolve().parent.parent / "data"
BASE = Path(os.environ["REGISTRE_BASE"]) if os.environ.get("REGISTRE_BASE") else _DATA_DEFAUT
OUTILS = BASE / "tools"
BANQUE = BASE / "username-bank" / "usernames.txt"
PSEUDOS_TXT = BASE / "ps-replay-downloader" / "donnees" / "pseudos.txt"
BACKUP = BASE / "ps-replay-downloader" / "donnees" / "pseudos-backup.txt"
# Every local store (list, team vault, replays, caches) lives under
# DATA_DIR: data/ next to src/ by default, or $REGISTRE_BASE when set.
# Never relative to the current working directory.
DATA_DIR = BASE
LISTE_PSEUDOS = DATA_DIR / "usernames.txt"
REPLAYS_DIR = DATA_DIR / "replays"
COLLECTEUR = Path(__file__).resolve().parent / "collect_usernames.mjs"


def mois_usage_defaut(aujourdhui=None):
    """Dernier mois d'usage Smogon complet (les stats d'un mois sont
    publiées après sa fin) : mois précédent, jamais codé en dur."""
    jour = aujourdhui or datetime.date.today()
    premier = jour.replace(day=1) - datetime.timedelta(days=1)
    return premier.strftime("%Y-%m")

def trouver_node():
    """Node embarque (paquet portable) d'abord, sinon Node du systeme."""
    import shutil
    env = os.environ.get("SHOWDOWN_NODE")
    if env and Path(env).exists():
        return env
    here = Path(__file__).resolve()
    for parent in [here.parent, *here.parents]:
        for cand in (parent/"runtime"/"node"/"bin"/"node",
                     parent/"runtime"/"node"/"node.exe",
                     parent/"runtime"/"node"/"node"):
            if cand.exists():
                return str(cand)
    return shutil.which("node") or "node"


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
    return {"pseudo": user, "serveur": "main (archives officielles replay.pokemonshowdown.com)", "replays_publics": len(rows),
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
    cache = DATA_DIR / "donnees" / "usage-cache"
    cache.mkdir(parents=True, exist_ok=True)
    f = cache / f"{mois}-{formatid}-{cutoff}.json"
    if f.exists() and time.time() - f.stat().st_mtime < 7 * 86400:
        data = json.loads(f.read_text(encoding="utf-8"))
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
    """Especes, moves, leads, vainqueurs depuis les .log locaux deja telecharges.

    Default folder is DATA_DIR (stable, shown in the result), never the
    cwd. The cap is explicit: the result says how many files exist, how
    many were read, and how to read more (raise `maximum`)."""
    racine = Path(racine) if racine else DATA_DIR
    maximum = max(1, int(maximum))
    tous = sorted(racine.rglob("*.log")) if racine.exists() else []
    especes, moves, leads, vainqueurs, formats = Counter(), Counter(), Counter(), Counter(), Counter()
    n = 0
    for f in tous:
        if n >= maximum:
            break
        try:
            txt = f.read_text(encoding="utf-8", errors="replace")
        except OSError:
            continue
        if "|player|" not in txt:
            continue
        n += 1
        for m in re.finditer(r"\|poke\|p[12]\|([^|,]+)", txt):
            especes[m.group(1).strip()] += 1
        for m in re.finditer(r"\|move\|p[12][a-z]?: [^|]+\|([^|]+)\|", txt):
            moves[m.group(1).strip()] += 1
        seen_sides = set()
        for m in re.finditer(r"\|switch\|(p[12])[a-z]?: [^|]+\|([^|,]+)", txt):
            if m.group(1) in seen_sides:
                continue
            seen_sides.add(m.group(1))
            leads[m.group(2).strip()] += 1
            if len(seen_sides) == 2:
                break
        w = re.search(r"\|win\|(.+)", txt)
        if w:
            vainqueurs[w.group(1).strip()] += 1
        t = re.search(r"\|tier\|(.+)", txt)
        if t:
            formats[t.group(1).strip()] += 1
    return {"dossier": str(racine), "fichiers_total": len(tous),
            "plafond": maximum, "tronque": len(tous) > n,
            "note_plafond": (f"{len(tous)} fichier(s) .log dans le dossier, "
                             f"{n} analysé(s) (plafond {maximum}). Augmentez "
                             "le plafond pour tout analyser."
                             if len(tous) > n else None),
            "replays_analyses": n, "formats": formats.most_common(10),
            "especes_top": especes.most_common(15), "moves_top": moves.most_common(15),
            "leads_top": leads.most_common(10), "vainqueurs_top": vainqueurs.most_common(10)}

def _pont_node(script_name, payload, timeout=30):
    """Appelle un pont Node local (JSON stdin -> JSON stdout), sans réseau.
    Retourne (resultat, obstacle) ; jamais de stack trace ni de chemin local."""
    script = Path(__file__).resolve().parent / script_name
    if not script.exists():
        return None, f"{script_name} absent"
    try:
        out = subprocess.run([trouver_node(), str(script)],
                             input=json.dumps(payload, ensure_ascii=False),
                             capture_output=True, text=True, timeout=timeout)
    except Exception as e:
        return None, f"pont {script_name} indisponible : {e}"
    if out.returncode != 0:
        lignes = [l for l in (out.stderr or "").splitlines() if l.strip()]
        msg = lignes[-1][:300] if lignes else "pont indisponible"
        if "Cannot find module" in msg or "ERR_MODULE_NOT_FOUND" in (out.stderr or ""):
            msg = "dépendance @smogon/calc absente : lancez npm install --ignore-scripts"
        return None, msg
    try:
        return json.loads(out.stdout), None
    except Exception:
        return None, "réponse du pont illisible"


def analyser_paste(texte, gen=9, format="auto"):
    """Analyse d'équipe expliquée : ce qui marche, ce qui marche moins,
    les failles (types cumulés, hazards, vitesse, récupération, pivots,
    menaces mal couvertes) et des suggestions priorisées.
    Le résumé lisible vient en premier (clé "resume"), les détails ensuite.
    Moteur de données : @smogon/calc (MIT) via team-analysis.mjs."""
    if not (texte or "").strip():
        return {"resume": "Colle d'abord une équipe (paste Showdown).",
                "pokemon": 0, "sets": []}
    resultat, obstacle = _pont_node(
        "team-analysis.mjs",
        {"paste": texte, "gen": gen, "format": format or "auto"})
    if obstacle:
        # Repli honnête sans la dépendance : on réaffiche l'équipe parsée
        # en disant clairement que l'analyse expliquée n'a pas pu tourner.
        sets = []
        for bloc in re.split(r"\n\s*\n", texte.strip()):
            lignes = [l.strip() for l in bloc.splitlines() if l.strip()]
            if not lignes:
                continue
            tete = lignes[0]
            espece = tete.split("@")[0].strip()
            espece = re.sub(r"\s*\([MF]\)\s*$", "", espece)
            if "(" in espece and espece.endswith(")"):
                espece = espece[espece.rindex("(") + 1:-1].strip()
            item = tete.split("@", 1)[1].strip() if "@" in tete else ""
            moves = [l[1:].strip() for l in lignes if l.startswith("-")]
            ability = next((l.split(":", 1)[1].strip() for l in lignes
                            if l.lower().startswith("ability:")), "")
            sets.append({"espece": espece, "item": item, "ability": ability,
                         "moves": moves})
        return {"resume": "Analyse expliquée indisponible (" + obstacle +
                "). Équipe relue telle quelle ci-dessous ; installe la "
                "dépendance pour les forces/failles/suggestions.",
                "pokemon": len(sets), "sets": sets,
                "moves_uniques": sorted({m for s in sets for m in s["moves"]}),
                "obstacle": obstacle}
    resultat["moves_uniques"] = sorted(
        {m for s in resultat.get("sets", []) for m in s.get("moves", [])})
    return resultat



def lister_formats_generateur():
    """Liste complète des formats du serveur principal pour le
    générateur (id, nom, section, type team/random/exclu + raison),
    depuis les données embarquées validées par le validateur amont.
    Hors-ligne, aucun réseau."""
    resultat, obstacle = _pont_node("team-generator.mjs",
                                    {"listeFormats": True})
    if obstacle:
        return {"formats": [], "obstacle": obstacle}
    return resultat


def generer_team(format="champions", archetype="aleatoire", inclure=None,
                 exclure_especes=None, exclure_types=None, mega="auto",
                 seed=None):
    """Générateur de teams : aléatoire ou critères imposés, dans
    n'importe quel format teambuilding du serveur principal (id
    Showdown, ex. gen9ou, gen9uu, gen9championsvgc2026regmd ; alias
    champions/gen9ou conservés). Sets validés un par un contre le
    format par le validateur officiel amont, team auto-validée et
    notée par l'analyseur. Moteur : team-generator.mjs."""
    criteres = {"format": format, "archetype": archetype,
                "inclure": inclure or [],
                "exclureEspeces": exclure_especes or [],
                "exclureTypes": exclure_types or [], "mega": mega}
    if seed is not None:
        criteres["seed"] = seed
    resultat, obstacle = _pont_node("team-generator.mjs", criteres)
    if obstacle:
        # Refus métier (format aléatoire/exclu, critère impossible) :
        # message clair, pas une panne déguisée.
        return {"resume": "Génération impossible : " + str(obstacle),
                "paste": "", "controles": [], "erreur": str(obstacle)}
    lignes = ["Team générée — " +
              (resultat.get("formatNom") or resultat.get("format", "")) +
              " / " + resultat.get("archetype", ""), "",
              resultat.get("paste", ""), "",
              "Contrôles de légalité : " +
              " ; ".join(resultat.get("controles", [])), "",
              resultat.get("resume_analyse", "")]
    resultat["resume"] = "\n".join(lignes)
    return resultat


def analyser_replay_teams(contenu):
    """Extrait les deux teams d'un replay (HTML ou log brut) avec,
    par champ, connu (prouvé par le log) vs inconnu. Un replay ne
    contient pas les sets complets, sauf team sheet ouverte.
    Moteur : replay-teams.mjs, 100 % local."""
    resultat, obstacle = _pont_node("replay-teams.mjs",
                                    {"contenu": contenu or "",
                                     "analyser": 1})
    if obstacle:
        return {"erreur": str(obstacle),
                "resume": "Extraction impossible : " + str(obstacle)}
    return resultat


def extraire_team_replay(contenu, camp="p1", choix_par_mon=None):
    """Team extraite + complétion guidée (rôle/style par Pokémon,
    champs complétés marqués inférés) -> paste + TXT annoté.
    N'écrit rien sur le disque : l'appelant confirme l'emplacement
    avant toute écriture."""
    resultat, obstacle = _pont_node(
        "replay-teams.mjs",
        {"contenu": contenu or "", "camp": camp,
         "choixParMon": choix_par_mon or {}})
    if obstacle:
        return {"erreur": str(obstacle),
                "resume": "Extraction impossible : " + str(obstacle)}
    return resultat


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
    out = subprocess.run([trouver_node(), str(COLLECTEUR), *arguments],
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


def _lire_pseudos(chemin):
    if not chemin.exists():
        return []
    return [l.strip() for l in chemin.read_text(encoding="utf-8", errors="replace").splitlines() if l.strip()]

def banque():
    """Status of YOUR username list (data/usernames.txt, or $REGISTRE_BASE).

    Legacy bank files are only reported when they actually exist, so the
    summary never shows misleading nulls."""
    pseudos = _lire_pseudos(LISTE_PSEUDOS)
    out = {"fichier": str(LISTE_PSEUDOS), "pseudos": len(pseudos),
           "resume": f"{len(pseudos)} pseudo(s) dans {LISTE_PSEUDOS}"}
    for nom, p in [("banque_15min", BANQUE), ("pseudos_txt", PSEUDOS_TXT), ("backup", BACKUP)]:
        if p.exists() and p.resolve() != LISTE_PSEUDOS.resolve():
            out[nom] = len(_lire_pseudos(p))
    return out

def chercher_pseudo(motif, maximum=50):
    """Search your list (data/usernames.txt) first, then legacy bank files."""
    motif = (motif or "").lower()
    resultats, vus = [], set()
    for p in (LISTE_PSEUDOS, BANQUE, PSEUDOS_TXT):
        for ligne in _lire_pseudos(p):
            if motif in ligne.lower() and to_id(ligne) not in vus:
                vus.add(to_id(ligne)); resultats.append(ligne)
                if len(resultats) >= maximum:
                    return resultats
    return resultats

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


# --- Outils independants : catalogue libre, telechargement + connexion ---
OUTILS_CATALOGUE = {
    "smogon/pokemon-showdown": {"licence": "MIT", "web": "https://play.pokemonshowdown.com/"},
    "smogon/damage-calc": {"licence": "MIT", "web": "https://calc.pokemonshowdown.com/"},
    "smogon/pokemon-showdown-client": {"licence": "AGPL-3.0", "web": "https://play.pokemonshowdown.com/"},
    "doshidak/showdex": {"licence": "AGPL-3.0", "web": "https://github.com/doshidak/showdex"},
    "hsahovic/poke-env": {"licence": "MIT", "web": "https://github.com/hsahovic/poke-env"},
    "pkmn/ps": {"licence": "MIT", "web": "https://github.com/pkmn/ps"},
    "pkmn/smogon": {"licence": "MIT", "web": "https://github.com/pkmn/smogon"},
    "pkmn/calc": {"licence": "MIT", "web": "https://github.com/pkmn/calc"},
    "pokepc/koffing": {"licence": "MIT", "web": "https://github.com/pokepc/koffing"},
    "FullLifeGames/Smogon-Team-Crawler": {"licence": "MIT", "web": "https://github.com/FullLifeGames/Smogon-Team-Crawler"},
    "Antar1011/Smogon-Usage-Stats": {"licence": "MIT", "web": "https://github.com/Antar1011/Smogon-Usage-Stats"},
    "felixphew/pokepaste": {"licence": "BSD-3-Clause", "web": "https://pokepast.es/"},
    "Intenzi/ShowdownReplayStudio": {"licence": "MIT", "web": "https://github.com/Intenzi/ShowdownReplayStudio"},
}

def catalogue_outils():
    return [{"outil": k, "licence": v["licence"], "web": v["web"],
             "installe": (OUTILS / k.replace("/", "_")).exists()}
            for k, v in OUTILS_CATALOGUE.items()]

def telecharger_outil(nom):
    """Telecharge un outil independant depuis son propre depot (archive zip),
    l'extrait localement, ne l'execute jamais automatiquement."""
    import io, urllib.request, zipfile
    if nom not in OUTILS_CATALOGUE:
        return {"erreur": "outil inconnu", "outil": nom}
    dest = OUTILS / nom.replace("/", "_")
    if dest.exists() and any(dest.iterdir()):
        return {"outil": nom, "etat": "deja installe", "dossier": str(dest)}
    derniere = None
    for branche in ("master", "main"):
        url = f"https://codeload.github.com/{nom}/zip/refs/heads/{branche}"
        try:
            req = urllib.request.Request(url, headers={"User-Agent": "PokemonShowdownForge"})
            with urllib.request.urlopen(req, timeout=120) as r:
                data = r.read()
            break
        except Exception as e:
            derniere = e; data = None
    if not data:
        return {"erreur": f"telechargement impossible: {derniere}", "outil": nom}
    dest.mkdir(parents=True, exist_ok=True)
    fichiers = 0
    with zipfile.ZipFile(io.BytesIO(data)) as z:
        for info in z.infolist():
            parts = info.filename.split("/", 1)
            if len(parts) < 2 or not parts[1]:
                continue
            cible = (dest / parts[1]).resolve()
            if not str(cible).startswith(str(dest.resolve())):
                continue
            if info.is_dir():
                cible.mkdir(parents=True, exist_ok=True)
            else:
                cible.parent.mkdir(parents=True, exist_ok=True)
                cible.write_bytes(z.read(info)); fichiers += 1
    return {"outil": nom, "licence": OUTILS_CATALOGUE[nom]["licence"],
            "etat": "telecharge", "fichiers": fichiers, "dossier": str(dest),
            "note": "installe localement, jamais lance automatiquement"}

def connecter_outil(nom):
    """URL officielle en ligne de l'outil (connexion/ouverture par l'usager)."""
    if nom not in OUTILS_CATALOGUE:
        return {"erreur": "outil inconnu", "outil": nom}
    return {"outil": nom, "url": OUTILS_CATALOGUE[nom]["web"],
            "licence": OUTILS_CATALOGUE[nom]["licence"]}

def speed_tiers(maximum=30):
    """Vitesses de base depuis le pokedex telecharge (smogon/pokemon-showdown, MIT)."""
    f = OUTILS / "smogon_pokemon-showdown" / "data" / "pokedex.ts"
    rows = []
    if f.exists():
        txt = f.read_text(encoding="utf-8", errors="replace")
        for m in re.finditer(r"^\t(\w+): \{.*?name: \"([^\"]+)\".*?baseStats: \{[^}]*spe: (\d+)", txt, re.S | re.M):
            rows.append((m.group(2), int(m.group(3))))
    if not rows:
        # Official public pokedex JSON fallback, cached locally for 7 days.
        cache = DATA_DIR / "pokedex-cache.json"
        try:
            if cache.exists() and time.time() - cache.stat().st_mtime < 7 * 86400:
                dex = json.loads(cache.read_text(encoding="utf-8"))
            else:
                dex = fetch_json("https://play.pokemonshowdown.com/data/pokedex.json", timeout=60)
                cache.parent.mkdir(parents=True, exist_ok=True)
                cache.write_text(json.dumps(dex))
            for entry in dex.values():
                spe = (entry.get("baseStats") or {}).get("spe")
                if entry.get("name") and spe:
                    rows.append((entry["name"], int(spe)))
        except Exception as e:
            return {"obstacle": f"pokedex indisponible: {e}"}
    rows = sorted(set(rows), key=lambda x: -x[1])[:maximum]
    return {"source": "pokedex officiel (local ou play.pokemonshowdown.com/data/pokedex.json)", "plus_rapides": rows}

def damage_calc(attaquant, defenseur, move, gen=9, options=None):
    """Calculateur de dégâts complet, pont @smogon/calc (MIT), aucun réseau.

    Sans options : sets par défaut de @smogon/calc (talent par défaut de
    l'espèce, 0 EV, nature neutre) — le résultat les étiquette.
    Avec options (dict) : talents des deux côtés (Guts/Cran inclus),
    objets, natures, niveaux, statuts, téracristal, EVs/IVs/boosts,
    PV actuels %, critique, coups multiples, et terrain de combat
    (météo, terrain, écrans, doubles/multi-cibles, Helping Hand...).
    Forme : {"attacker": {...}, "defender": {...}, "field": {...},
             "crit": bool, "hits": int} — voir src/calc-bridge.mjs."""
    if not (attaquant or "").strip() or not (defenseur or "").strip() or not (move or "").strip():
        return {"obstacle": "attaquant, défenseur et attaque sont requis"}
    payload = {"gen": gen, "move": move,
               "attacker": {"species": attaquant},
               "defender": {"species": defenseur}}
    if options:
        for cote in ("attacker", "defender"):
            if isinstance(options.get(cote), dict):
                payload[cote].update(options[cote])
                payload[cote]["species"] = (attaquant if cote == "attacker"
                                            else defenseur)
        for cle in ("field", "crit", "hits", "useZ", "useMax",
                    "isStellarFirstUse"):
            if cle in options:
                payload[cle] = options[cle]
    resultat, obstacle = _pont_node("calc-bridge.mjs", payload)
    if obstacle:
        return {"obstacle": obstacle}
    return resultat


# --- Servers: main, registered side servers, and custom/unregistered ---
SERVER_LIST_CACHE = DATA_DIR / "server-list-cache.json"
SERVER_LIST_REFRESH_SECONDS = 900  # auto-refresh every 15 minutes

def _read_server_cache():
    try: return json.loads(SERVER_LIST_CACHE.read_text(encoding="utf-8"))
    except Exception: return None

def lister_serveurs(force=False, max_age=SERVER_LIST_REFRESH_SECONDS):
    """Active registered servers, auto-updated from the official public list.

    Cached in data/server-list-cache.json (git-ignored). A fresh cache
    (< max_age seconds) is served instantly; otherwise the official list is
    re-fetched, the cache rewritten, and added/removed servers reported.
    On network failure the stale cache is served instead of failing."""
    cache = _read_server_cache(); now = int(time.time())
    if cache and not force and now - int(cache.get("updated_at", 0)) < max_age:
        return {**cache, "source": "cache", "cache_age_seconds": now - int(cache["updated_at"]),
                "auto_refresh_seconds": SERVER_LIST_REFRESH_SECONDS}
    try:
        res = _lancer_collecteur(["--list-servers"], timeout=60)
    except Exception:
        if cache: return {**cache, "source": "stale-cache", "auto_refresh_seconds": SERVER_LIST_REFRESH_SECONDS}
        raise
    servers = res.get("servers", [])
    old_ids = {x.get("id") for x in (cache or {}).get("servers", [])}
    new_ids = {x.get("id") for x in servers}
    out = {"status": "ok", "mode": "list-servers", "source": "https://pokemonshowdown.com/servers/",
           "updated_at": now, "servers_total": len(servers), "servers": servers,
           "added": sorted(new_ids - old_ids) if cache else [],
           "removed": sorted(old_ids - new_ids) if cache else [],
           "auto_refresh_seconds": SERVER_LIST_REFRESH_SECONDS}
    try:
        SERVER_LIST_CACHE.parent.mkdir(parents=True, exist_ok=True)
        tmp = SERVER_LIST_CACHE.with_suffix(".tmp"); tmp.write_text(json.dumps(out, ensure_ascii=False))
        tmp.replace(SERVER_LIST_CACHE)
    except Exception: pass
    return out


# --- Battle formats: every official format, auto-updated at startup ---
FORMAT_LIST_CACHE = Path(__file__).resolve().parent.parent / "data" / "format-list-cache.json"
FORMAT_LIST_REFRESH_SECONDS = 900  # re-checked every 15 minutes
FORMATS_SOURCE = "https://play.pokemonshowdown.com/data/formats.js"

def _fetch_text(url, timeout=30):
    try:
        req = urllib.request.Request(url, headers={"User-Agent": UA, "Accept-Encoding": "identity"})
        with urllib.request.urlopen(req, timeout=timeout) as r:
            return r.read().decode("utf-8", "replace")
    except Exception:
        out = subprocess.run(["curl", "-sS", "--max-time", str(timeout), "-A", UA, url],
                             capture_output=True, timeout=timeout + 10)
        if out.returncode == 0 and out.stdout:
            return out.stdout.decode("utf-8", "replace")
        raise

def _parse_formats_js(text):
    """exports.Formats = [{section:"..."}, {name:"[Gen 9] OU", ...}, ...]"""
    formats, section = [], None
    for m in re.finditer(r'\{(section|name):"((?:[^"\\]|\\.)*)"', text):
        kind, value = m.group(1), m.group(2).replace('\\"', '"')
        if kind == "section":
            section = value
        else:
            formats.append({"id": to_id(value), "name": value, "section": section})
    return formats

def lister_formats(force=False, max_age=FORMAT_LIST_REFRESH_SECONDS):
    """Every official battle format, auto-updated from Showdown itself.

    Checked at application startup and re-checked every 15 minutes against
    https://play.pokemonshowdown.com/data/formats.js (the official list).
    Cached in data/format-list-cache.json (git-ignored, never published);
    a fresh cache is served instantly, added/removed formats are reported,
    and on network failure the stale cache is served instead of failing."""
    cache = None
    try: cache = json.loads(FORMAT_LIST_CACHE.read_text(encoding="utf-8"))
    except Exception: pass
    now = int(time.time())
    if cache and not force and now - int(cache.get("updated_at", 0)) < max_age:
        return {**cache, "source": "cache", "cache_age_seconds": now - int(cache["updated_at"]),
                "auto_refresh_seconds": FORMAT_LIST_REFRESH_SECONDS}
    try:
        formats = _parse_formats_js(_fetch_text(FORMATS_SOURCE))
        if len(formats) < 50: raise RuntimeError("format list too small")
    except Exception:
        if cache: return {**cache, "source": "stale-cache", "auto_refresh_seconds": FORMAT_LIST_REFRESH_SECONDS}
        raise
    old_ids = {x.get("id") for x in (cache or {}).get("formats", [])}
    new_ids = {x.get("id") for x in formats}
    out = {"status": "ok", "mode": "list-formats", "source": FORMATS_SOURCE,
           "updated_at": now, "formats_total": len(formats),
           "sections": sorted({x["section"] for x in formats if x.get("section")}),
           "formats": formats,
           "added": sorted(new_ids - old_ids) if cache else [],
           "removed": sorted(old_ids - new_ids) if cache else [],
           "auto_refresh_seconds": FORMAT_LIST_REFRESH_SECONDS}
    try:
        FORMAT_LIST_CACHE.parent.mkdir(parents=True, exist_ok=True)
        tmp = FORMAT_LIST_CACHE.with_suffix(".tmp"); tmp.write_text(json.dumps(out, ensure_ascii=False))
        tmp.replace(FORMAT_LIST_CACHE)
    except Exception: pass
    return out

def lister_salons_publics_serveur(server="main"):
    return _lancer_collecteur(["--server", str(server), "--list-rooms"], timeout=60)

def collecter_pseudos_serveur(server="main", selection="all", server_name=None):
    args = ["--server", str(server)]
    if server_name: args += ["--server-name", str(server_name)]
    if selection is None or (isinstance(selection, str) and selection.strip().lower() in ("", "all", "*")):
        return _lancer_collecteur(args + ["all"])
    if isinstance(selection, (list, tuple, set)):
        salons = [str(x).strip() for x in selection if str(x).strip()]
    else:
        salons = [x.strip() for x in re.split(r"[,;\n]+", str(selection)) if x.strip()]
    salons = [s for s in salons if to_id(s)][:150]
    if not salons: raise ValueError("aucun salon précis demandé")
    return _lancer_collecteur(args + (["--room", salons[0]] if len(salons)==1 else ["--rooms", ",".join(salons)]))

# --- Replay Finder + Scout (public replays only) ---
def _replay_rows(user=None, opponent=None, formatid=None, maximum=100):
    maximum=max(1,min(int(maximum),500)); rows=[]; before=None
    while len(rows)<maximum:
        q={}
        if user:q["user"]=user
        if opponent:q["user2"]=opponent
        if formatid:q["format"]=formatid
        if before:q["before"]=before
        data=fetch_json("https://replay.pokemonshowdown.com/search.json?"+urllib.parse.urlencode(q))
        page=[r for r in data if not r.get("private")]
        rows.extend(page)
        if len(data)!=51:break
        before=data[-1].get("uploadtime")
        if not before:break
        time.sleep(0.5)
    return rows[:maximum]

def _fetch_replay_log(rid):
    url=f"https://replay.pokemonshowdown.com/{urllib.parse.quote(rid)}.log"
    last=None
    for attempt in range(3):
        try:
            req=urllib.request.Request(url,headers={"User-Agent":UA,"Accept-Encoding":"identity"})
            with urllib.request.urlopen(req,timeout=20) as r:return r.read().decode("utf-8","replace")
        except Exception as e:
            last=e; time.sleep(0.5*(attempt+1))
    out=subprocess.run(["curl","-sS","--max-time","30","-A",UA,url],capture_output=True,timeout=40)
    if out.returncode==0 and out.stdout:return out.stdout.decode("utf-8","replace")
    raise last

def _parse_replay_log(txt):
    """Parse a replay log WITH side attribution: moves/items/abilities are
    credited to the side (p1/p2) that actually used/revealed them, never
    pooled across both players. Aggregate keys stay for compatibility."""
    players={}; species={"p1":[],"p2":[]}; winner=None; fmt=None; turns=0
    par_camp={c:{"moves":Counter(),"items":set(),"abilities":set()} for c in ("p1","p2")}
    for line in txt.splitlines():
        p=line.split("|")
        if len(p)>3 and p[1]=="player":players[p[2]]=p[3]
        elif len(p)>2 and p[1]=="tier":fmt=p[2]
        elif len(p)>2 and p[1]=="win":winner=p[2]
        elif len(p)>2 and p[1]=="turn":
            try:turns=max(turns,int(p[2]))
            except Exception:pass
        elif len(p)>3 and p[1] in ("poke","switch","drag","replace"):
            side=p[2][:2]; name=p[3].split(",")[0].strip()
            if side in species and name and name not in species[side]:species[side].append(name)
        elif len(p)>3 and p[1]=="move":
            side=p[2][:2]
            if side in par_camp:par_camp[side]["moves"][p[3].strip()]+=1
        elif len(p)>3 and p[1] in ("-item","-enditem"):
            side=p[2][:2]
            if side in par_camp:par_camp[side]["items"].add(p[3].strip())
        elif len(p)>3 and p[1] in ("-ability","ability"):
            side=p[2][:2]
            if side in par_camp:par_camp[side]["abilities"].add(p[3].strip())
    moves=par_camp["p1"]["moves"]+par_camp["p2"]["moves"]
    items=par_camp["p1"]["items"]|par_camp["p2"]["items"]
    abilities=par_camp["p1"]["abilities"]|par_camp["p2"]["abilities"]
    return {"players":players,"species":species,"moves":moves,"winner":winner,
            "format":fmt,"turns":turns,"items":sorted(items),
            "abilities":sorted(abilities),
            "par_camp":{c:{"moves":par_camp[c]["moves"],
                           "items":sorted(par_camp[c]["items"]),
                           "abilities":sorted(par_camp[c]["abilities"])}
                        for c in ("p1","p2")}}

def rechercher_replays(user=None, opponent=None, formatid=None, pokemon=None, move=None,
                       winner=None, min_rating=None, maximum=50, download_logs=True):
    """Enriched public replay search: native user/opponent/format filters,
    then local log filtering by Pokémon, move, winner and rating."""
    rows=_replay_rows(user,opponent,formatid,maximum=max(maximum*3,maximum))
    out=[]
    for r in rows:
        if min_rating is not None and (r.get("rating") or 0)<min_rating:continue
        item={"id":r.get("id"),"format":r.get("format"),"players":r.get("players"),"rating":r.get("rating"),
              "uploadtime":r.get("uploadtime"),"url":f"https://replay.pokemonshowdown.com/{r.get('id')}"}
        if download_logs and (pokemon or move or winner):
            try:parsed=_parse_replay_log(_fetch_replay_log(r["id"]))
            except Exception:continue
            all_species=parsed["species"]["p1"]+parsed["species"]["p2"]
            if pokemon and to_id(pokemon) not in [to_id(x) for x in all_species]:continue
            if move and to_id(move) not in [to_id(x) for x in parsed["moves"]]:continue
            if winner and to_id(winner)!=to_id(parsed["winner"] or ""):continue
            item.update({"winner":parsed["winner"],"turns":parsed["turns"],"species":parsed["species"],
                         "moves_top":parsed["moves"].most_common(10)})
            time.sleep(0.25)
        out.append(item)
        if len(out)>=maximum:break
    return {"filters":{"user":user,"opponent":opponent,"format":formatid,"pokemon":pokemon,"move":move,"winner":winner,"min_rating":min_rating},
            "replays":out,"count":len(out),"public_only":True,
            "serveur":"main (archives officielles replay.pokemonshowdown.com)"}

def scout_joueur(user, maximum=30):
    """Aggregate revealed teams/sets from a player's public replays (scouting)."""
    rows=_replay_rows(user=user,maximum=maximum); species=Counter(); moves=Counter(); items=Counter(); abilities=Counter(); leads=Counter(); wins=losses=0; formats=Counter()
    for r in rows:
        try:parsed=_parse_replay_log(_fetch_replay_log(r["id"]))
        except Exception:continue
        side=next((s for s,n in parsed["players"].items() if to_id(n)==to_id(user)),None)
        if not side:continue
        formats[r.get("format","?")]+=1
        if parsed["winner"] and to_id(parsed["winner"])==to_id(user):wins+=1
        elif parsed["winner"]:losses+=1
        team=parsed["species"].get(side,[])
        species.update(team)
        if team:leads[team[0]]+=1
        camp=parsed["par_camp"][side]
        moves.update(camp["moves"]); items.update(camp["items"]); abilities.update(camp["abilities"])
        time.sleep(0.25)
    return {"pseudo":user,"replays_analyses":wins+losses,"victoires":wins,"defaites":losses,
            "winrate_pct":round(100*wins/(wins+losses),1) if wins+losses else None,
            "formats":formats.most_common(10),"especes":species.most_common(20),"leads":leads.most_common(10),
            "moves":moves.most_common(20),"items_reveles":items.most_common(15),"abilities_revelees":abilities.most_common(15),
            "serveur":"main (archives officielles replay.pokemonshowdown.com)",
            "note":"Revealed information from public replays only, credited to the scouted player's side only; teams are partial."}

# --- Team Vault: local backup/organization (no upload) ---
TEAM_VAULT = DATA_DIR / "team-vault"
def coffre_equipes(action="list", name=None, paste=None, confirmer=False):
    """Team vault. Saving over an existing team NEVER overwrites silently:
    without confirmer=True it returns a conflict describing what would be
    replaced (this also catches sanitized-name collisions, e.g.
    "Mon équipe!" vs "Mon équipe?"); with confirmer=True the previous
    version is kept as a timestamped .bak file before writing."""
    TEAM_VAULT.mkdir(parents=True,exist_ok=True)
    if action=="save":
        if not name or not paste:raise ValueError("name and paste required")
        safe=re.sub(r"[^A-Za-z0-9._-]+","-",name).strip("-") or "team"
        f=TEAM_VAULT/(safe+".txt")
        sauvegarde=None
        if f.exists():
            ancien=f.read_text(encoding="utf-8",errors="replace")
            if ancien==paste:
                return {"saved":str(f),"inchange":True,"analysis":analyser_paste(paste)}
            if not confirmer:
                return {"conflit":True,"saved":None,"fichier":str(f),
                        "nom_sanitise":safe,
                        "message":(f"Une équipe « {safe} » existe déjà dans le "
                                   "coffre. Rien n'a été écrasé. Confirmez "
                                   "pour la remplacer (l'ancienne version "
                                   "sera conservée en .bak).")}
            sauvegarde=str(f.with_suffix(
                ".bak-"+time.strftime("%Y%m%d-%H%M%S")))
            Path(sauvegarde).write_text(ancien,encoding="utf-8")
        f.write_text(paste,encoding="utf-8")
        return {"saved":str(f),"sauvegarde_ancienne":sauvegarde,
                "analysis":analyser_paste(paste)}
    teams=[]
    for f in sorted(TEAM_VAULT.glob("*.txt")):
        txt=f.read_text(encoding="utf-8", errors="replace"); a=analyser_paste(txt)
        teams.append({"name":f.stem,"file":str(f),"pokemon":[s["espece"] for s in a["sets"]],"sets":a["pokemon"]})
    return {"vault":str(TEAM_VAULT),"teams":teams,"count":len(teams)}

# --- Ladder journal: local snapshots over time ---
def journal_ladder(formatid="gen9ou", user=None):
    data=ladder(formatid,top=100); now=time.strftime("%Y-%m-%dT%H:%M:%SZ",time.gmtime())
    folder=DATA_DIR/"ladder-journal"; folder.mkdir(parents=True,exist_ok=True)
    f=folder/f"{to_id(formatid)}.jsonl"
    with f.open("a",encoding="utf-8") as fh:fh.write(json.dumps({"at":now,"format":formatid,"top":data["top"]})+"\n")
    result={"at":now,"format":formatid,"snapshot":str(f),"top":data["top"][:10]}
    if user:
        result["user"]=[x for x in data["top"] if to_id(x["pseudo"])==to_id(user)]
    return result

def usage_details(mois, formatid, pokemon):
    """Full public chaos usage for one Pokémon: moves/items/spreads/teammates/checks."""
    cache=DATA_DIR/"donnees"/"usage-cache"; cache.mkdir(parents=True,exist_ok=True)
    f=cache/f"{mois}-{formatid}-0.json"
    if f.exists() and time.time()-f.stat().st_mtime<7*86400:data=json.loads(f.read_text(encoding="utf-8"))
    else:
        data=fetch_json(f"https://www.smogon.com/stats/{mois}/chaos/{formatid}-0.json",timeout=60);f.write_text(json.dumps(data))
    mons=data.get("data",{}); key=next((k for k in mons if to_id(k)==to_id(pokemon)),None)
    if not key:return {"pokemon":pokemon,"obstacle":"not in usage data"}
    v=mons[key]
    def top(field,n=10):return sorted(v.get(field,{}).items(),key=lambda kv:-kv[1])[:n]
    return {"mois":mois,"format":formatid,"pokemon":key,"usage_pct":round(v.get("usage",0)*100,2),
            "moves":top("Moves"),"items":top("Items"),"abilities":top("Abilities"),"spreads":top("Spreads"),
            "teammates":top("Teammates"),"checks_counters":top("Checks and Counters")}

# --- Analyseur de combat : niveau joueur, equipe mieux batie, forces/faiblesses ---
_ROLES_MOVES = {
    "hazards": {"stealthrock","spikes","toxicspikes","stickyweb"},
    "hazard_removal": {"defog","rapidspin","mortalspin","tidyup","courtchange"},
    "pivot": {"uturn","voltswitch","flipturn","partingshot","batonpass","chillyreception","shedtail"},
    "recovery": {"recover","roost","softboiled","slackoff","synthesis","moonlight","morningsun","shoreup","rest","wish","healpulse","lifedew","strengthsap"},
    "setup": {"swordsdance","dragondance","nastyplot","calmmind","bulkup","quiverdance","shellsmash","tailglow","victorydance","filletaway","shiftgear","coil","curse","bellydrum","growth","workup","honeclaws","autotomize","rockpolish","agility","trailblaze","flamecharge"},
    "speed_control": {"tailwind","trickroom","thunderwave","icywind","electroweb","stringshot","scaryface","glare","nuzzle"},
    "priority": {"extremespeed","aquajet","bulletpunch","machpunch","iceshard","shadowsneak","suckerpunch","quickattack","accelerock","grassyglide","firstimpression","fakeout","watershuriken","vacuumwave","jetpunch","thunderclap"},
    "status": {"willowisp","toxic","thunderwave","spore","sleeppowder","stunspore","yawn","hypnosis","darkvoid","glare","nuzzle","poisonpowder"},
    "phazing": {"roar","whirlwind","dragontail","circlethrow","haze","clearsmog","perishsong","yawn"},
    "screens": {"reflect","lightscreen","auroraveil"},
    "weather_terrain": {"raindance","sunnyday","sandstorm","snowscape","hail","electricterrain","grassyterrain","mistyterrain","psychicterrain"},
    "trapping": {"meanlook","block","spiderweb","infestation","magmastorm","whirlpool","sandtomb","firespin","wrap","bind","clamp","snaptrap","thundercage"},
    "protection": {"protect","detect","kingsshield","spikyshield","banefulbunker","obstruct","silktrap","burningbulwark","wideguard","quickguard","followme","ragepowder","helpinghand"},
}
_MOVE_TYPES = {}
for _t, _ms in {
    "Normal":"bodyslam extremespeed quickattack facade hypervoice boomburst triattack rapidspin fakeout return doubleedge explosion selfdestruct endeavor weatherball terablast",
    "Fire":"flamethrower fireblast flareblitz overheat heatwave willowisp firepunch flamethrower pyroball bitterblade armorcannon torchsong lava plume eruption mysticalfire flamecharge burnup",
    "Water":"surf hydropump scald aquajet waterfall liquidation flipturn wavecrash chillingwater aquatail crabhammer steam eruption originpulse",
    "Electric":"thunderbolt thunder voltswitch discharge wildcharge thunderpunch risingvoltage electroball nuzzle thunderclap",
    "Grass":"gigadrain leafstorm energyball woodhammer powerwhip seedbomb trailblaze grassyglide hornleech leafblade solarbeam pollenpuff",
    "Ice":"icebeam blizzard iceshard icepunch iciclecrash freezedry tripleaxel auroraveil avalanche",
    "Fighting":"closecombat drainpunch machpunch auralsphere focusblast bodypress brickbreak hammerarm superpower sacredsword vacuumwave",
    "Poison":"sludgebomb sludgewave gunkshot poisonjab toxic mortalspin acidspray",
    "Ground":"earthquake earthpower drillrun highhorsepower bonemerang precipiceblades stompingtantrum thousandarrows",
    "Flying":"bravebird hurricane airslash acrobatics dualwingbeat bleakwindstorm dragonascent",
    "Psychic":"psychic psyshock expandingforce storedpower zenheadbutt psychicfangs futuresight",
    "Bug":"uturn bugbuzz xscissor leechlife firstimpression pollenpuff megahorn",
    "Rock":"stoneedge rockslide powergem accelerock headsmash meteorbeam saltcure",
    "Ghost":"shadowball shadowclaw shadowsneak hex poltergeist bitterblade phantomforce moongeistbeam",
    "Dragon":"dracometeor dragonclaw outrage dragonpulse scaledshot dragonhammer glaiverush",
    "Dark":"darkpulse crunch knockoff suckerpunch foulplay nightslash throat chop wickedblow kowtowcleave",
    "Steel":"ironhead flashcannon bulletpunch steelbeam gigatonhammer makeitrain tachyoncutter",
    "Fairy":"moonblast playrough dazzlinggleam spiritbreak mistyexplosion alluringvoice",
}.items():
    for _m in _ms.split(): _MOVE_TYPES[_m] = _t

def _roles_from_moves(moves):
    ids = {to_id(m) for m in moves}
    return {role: sorted(ids & ms) for role, ms in _ROLES_MOVES.items() if ids & ms}

def _team_build_score(species, moves, items=None, abilities=None, full_team=6):
    """Score transparent /100 de construction d'equipe revelee (heuristique)."""
    roles = _roles_from_moves(moves)
    types = sorted({_MOVE_TYPES[to_id(m)] for m in moves if to_id(m) in _MOVE_TYPES})
    detail = {}
    detail["effectif_revele"] = round(20 * min(len(species), full_team) / max(1, full_team), 1)
    detail["roles_couverts"] = round(30 * min(len(roles), 8) / 8, 1)
    detail["couverture_offensive_types"] = round(20 * min(len(types), 10) / 10, 1)
    detail["diversite_moves"] = round(15 * min(len({to_id(m) for m in moves}), 24) / 24, 1)
    detail["items_abilities_reveles"] = round(15 * min(len(items or []) + len(abilities or []), 8) / 8, 1)
    return {"score": round(sum(detail.values()), 1), "detail": detail,
            "roles": roles, "types_offensifs": types}

def _forces_faiblesses(build, stats=None):
    roles = build["roles"]; forces, faiblesses, ameliorations = [], [], []
    labels = {"hazards":"pose de hazards","hazard_removal":"retrait de hazards","pivot":"pivot/momentum",
              "recovery":"soin/recovery","setup":"setup offensif","speed_control":"controle de vitesse",
              "priority":"priorite","status":"statuts","phazing":"phazing/anti-setup","screens":"screens",
              "weather_terrain":"meteo/terrain","trapping":"piegeage","protection":"protection/support"}
    for role, ms in roles.items():
        forces.append(f"{labels.get(role, role)} present ({', '.join(ms[:3])})")
    if len(build["types_offensifs"]) >= 7:
        forces.append(f"bonne couverture offensive ({len(build['types_offensifs'])} types: {', '.join(build['types_offensifs'])})")
    for role in ("hazard_removal", "pivot", "speed_control", "recovery"):
        if role not in roles:
            faiblesses.append(f"aucun {labels[role]} revele")
            ameliorations.append(f"ajouter un {labels[role]} (ex. move de la categorie {role}) ou le reveler plus tot")
    if "hazards" not in roles:
        faiblesses.append("aucun hazard revele : pression passive faible")
        ameliorations.append("considerer Stealth Rock/Spikes pour punir les switches adverses")
    if len(build["types_offensifs"]) < 5:
        faiblesses.append(f"couverture offensive etroite ({len(build['types_offensifs'])} types reveles)")
        ameliorations.append("elargir la couverture de types des moves offensifs")
    if stats:
        if stats.get("misses", 0) >= 3:
            faiblesses.append(f"{stats['misses']} moves rates : precision couteuse")
            ameliorations.append("preferer des moves plus precis ou un plan B apres un miss")
        if stats.get("crits_subis", 0) >= 2:
            faiblesses.append(f"{stats['crits_subis']} critiques subis : part de malchance a ne pas surinterpreter")
        if stats.get("switches", 0) and stats.get("turns") and stats["switches"] / max(1, stats["turns"]) > 0.6:
            faiblesses.append("switches tres frequents : momentum defensif, risque de hazards")
            ameliorations.append("reduire les switches forces : meilleurs pivots ou retrait de hazards")
    return forces[:8], faiblesses[:8], ameliorations[:8]

def _niveau_joueur(rating, score_perf):
    """Niveau estime : rating ladder si connu, sinon performance du combat."""
    if rating:
        if rating >= 1700: label = "Expert"
        elif rating >= 1500: label = "Avance"
        elif rating >= 1300: label = "Intermediaire+"
        elif rating >= 1100: label = "Intermediaire"
        else: label = "Debutant"
        return {"label": label, "base": f"rating du replay ({rating})", "score_performance": score_perf}
    if score_perf >= 75: label = "Avance (estimation 1 combat)"
    elif score_perf >= 55: label = "Intermediaire (estimation 1 combat)"
    elif score_perf >= 35: label = "En progression (estimation 1 combat)"
    else: label = "Debutant (estimation 1 combat)"
    return {"label": label, "base": "performance sur ce combat seulement", "score_performance": score_perf}

def analyser_combat(texte=None, replay_id=None, rating=None):
    """Analyse un combat : log brut, HTML de replay, id de replay public,
    ou paste d'equipe. Retourne niveau des joueurs, equipe mieux batie,
    forces, faiblesses et ameliorations par camp. Heuristique transparente :
    un seul combat ne prouve pas le niveau reel d'un joueur."""
    if replay_id and not texte:
        rid = replay_id.strip().rstrip("/").split("/")[-1]
        texte = _fetch_replay_log(rid)
    if not texte:
        return {"obstacle": "aucun texte de combat fourni (log, HTML, id de replay ou paste)"}
    if "<html" in texte[:2000].lower() or "replaylog-" in texte:
        m = re.search(r'class="log"[^>]*>(.*?)</script>', texte, re.S) or \
            re.search(r'class="battle-log-data"[^>]*>(.*?)</script>', texte, re.S)
        if m: texte = m.group(1)
    if "|player|" not in texte:
        # Paste d'equipe : analyse de construction seulement
        paste = analyser_paste(texte)
        moves = [m for s in paste["sets"] for m in s["moves"]]
        build = _team_build_score([s["espece"] for s in paste["sets"]], moves,
                                  [s["item"] for s in paste["sets"] if s["item"]],
                                  [s["ability"] for s in paste["sets"] if s["ability"]])
        forces, faiblesses, ameliorations = _forces_faiblesses(build)
        return {"mode": "paste_equipe", "pokemon": paste["pokemon"], "sets": paste["sets"],
                "construction_equipe": build, "forces": forces, "faiblesses": faiblesses,
                "ameliorations": ameliorations,
                "note": "Analyse de construction seulement : pas de combat, donc pas de niveau joueur."}
    players, species = {}, {"p1": [], "p2": []}
    moves_side = {"p1": Counter(), "p2": Counter()}
    items_side = {"p1": set(), "p2": set()}; abilities_side = {"p1": set(), "p2": set()}
    stats = {s: {"kos": 0, "faints": 0, "switches": 0, "misses": 0, "crits": 0,
                 "crits_subis": 0, "degats_infliges_pct": 0.0, "degats_subis_pct": 0.0,
                 "soins_pct": 0.0, "setup": 0, "hazards_posés": 0} for s in ("p1", "p2")}
    hp = {}; winner = None; fmt = None; turns = 0; last_move_side = None
    for line in texte.splitlines():
        p = line.split("|")
        if len(p) < 2: continue
        kind = p[1]
        if kind == "player" and len(p) > 3: players[p[2]] = p[3]
        elif kind == "tier" and len(p) > 2: fmt = p[2]
        elif kind == "win" and len(p) > 2: winner = p[2]
        elif kind == "turn" and len(p) > 2:
            try: turns = max(turns, int(p[2]))
            except Exception: pass
        elif kind in ("poke", "switch", "drag", "replace") and len(p) > 3:
            side = p[2][:2]; name = p[3].split(",")[0].strip()
            if side in species and name and name not in species[side]: species[side].append(name)
            if kind in ("switch", "drag") and side in stats: stats[side]["switches"] += 1
            if len(p) > 4:
                m = re.match(r"(\d+)(?:/(\d+))?", p[4].strip())
                if m: hp[p[2]] = 100.0 * int(m.group(1)) / int(m.group(2) or 100)
        elif kind == "move" and len(p) > 3:
            side = p[2][:2]; last_move_side = side
            if side in moves_side:
                moves_side[side][p[3].strip()] += 1
                if to_id(p[3]) in _ROLES_MOVES["setup"]: stats[side]["setup"] += 1
                if to_id(p[3]) in _ROLES_MOVES["hazards"]: stats[side]["hazards_posés"] += 1
        elif kind == "-miss" and len(p) > 2:
            side = p[2][:2]
            if side in stats: stats[side]["misses"] += 1
        elif kind == "-crit" and len(p) > 2:
            side = p[2][:2]
            if side in stats: stats[side]["crits_subis"] += 1
            if last_move_side in stats: stats[last_move_side]["crits"] += 1
        elif kind in ("-damage", "-heal") and len(p) > 3:
            side = p[2][:2]
            m = re.match(r"(\d+)(?:/(\d+))?", p[3].strip())
            if side in stats and m:
                now = 100.0 * int(m.group(1)) / int(m.group(2) or 100)
                before = hp.get(p[2], 100.0); delta = before - now
                if kind == "-damage" and delta > 0:
                    stats[side]["degats_subis_pct"] += delta
                    other = "p2" if side == "p1" else "p1"
                    stats[other]["degats_infliges_pct"] += delta
                elif kind == "-heal" and delta < 0:
                    stats[side]["soins_pct"] += -delta
                hp[p[2]] = now
        elif kind == "faint" and len(p) > 2:
            side = p[2][:2]
            if side in stats:
                stats[side]["faints"] += 1
                other = "p2" if side == "p1" else "p1"
                stats[other]["kos"] += 1
        elif kind in ("-item", "-enditem") and len(p) > 3:
            side = p[2][:2]
            if side in items_side: items_side[side].add(p[3].strip())
        elif kind in ("-ability", "ability") and len(p) > 3:
            side = p[2][:2]
            if side in abilities_side: abilities_side[side].add(p[3].strip())
    camps = {}
    for side in ("p1", "p2"):
        build = _team_build_score(species[side], list(moves_side[side]),
                                  sorted(items_side[side]), sorted(abilities_side[side]))
        st = dict(stats[side]); st["turns"] = turns
        for k in ("degats_infliges_pct", "degats_subis_pct", "soins_pct"):
            st[k] = round(st[k], 1)
        perf = 50 + 6 * (st["kos"] - st["faints"]) \
            + min(20, st["degats_infliges_pct"] / 25) - min(15, st["degats_subis_pct"] / 35) \
            - 3 * st["misses"] + (10 if winner and to_id(winner) == to_id(players.get(side, "")) else 0)
        perf = max(0, min(100, round(perf, 1)))
        forces, faiblesses, ameliorations = _forces_faiblesses(build, st)
        camps[side] = {"joueur": players.get(side, side), "equipe_revelee": species[side],
                       "construction_equipe": build, "statistiques": st,
                       "niveau": _niveau_joueur(rating, perf),
                       "forces": forces, "faiblesses": faiblesses, "ameliorations": ameliorations}
    s1, s2 = camps["p1"]["construction_equipe"]["score"], camps["p2"]["construction_equipe"]["score"]
    if abs(s1 - s2) < 3:
        verdict = "Equipes comparables sur les informations revelees (ecart < 3 points)."
        mieux = None
    else:
        mieux = "p1" if s1 > s2 else "p2"
        verdict = (f"Equipe mieux batie (revele) : {camps[mieux]['joueur']} "
                   f"({max(s1, s2)}/100 contre {min(s1, s2)}/100).")
    return {"mode": "combat", "format": fmt, "tours": turns, "vainqueur": winner,
            "camps": camps, "equipe_mieux_batie": mieux, "verdict": verdict,
            "note": "Heuristique sur informations revelees seulement (equipes partielles si pas de team preview complet). Un combat ne prouve pas le niveau reel."}


# --- Analyseur temps reel : information claire pour l'usager moyen ---
class AnalyseurTempsReel:
    """Analyse incrémentale d'un combat en cours, ligne par ligne.
    Pensé pour l'usager moyen : résumé en langage clair à chaque tour,
    qui mène, pourquoi, et quoi surveiller. Heuristique transparente."""
    def __init__(self):
        self.players = {}; self.turn = 0; self.winner = None; self.format = None
        self.active = {"p1": None, "p2": None}
        self.hp = {"p1": {}, "p2": {}}          # espece -> % PV restants
        self.fainted = {"p1": set(), "p2": set()}
        self.revealed = {"p1": [], "p2": []}
        self.boosts = {"p1": {}, "p2": {}}
        self.status = {"p1": {}, "p2": {}}
        self.hazards = {"p1": set(), "p2": set()}  # hazards SUR ce camp
        self.weather = None; self.terrain = None
        self.moments = []; self.last_events = []
        self.kos = {"p1": 0, "p2": 0}
    def _name(self, side): return self.players.get(side, side)
    def feed(self, line):
        line = line.strip()
        if not line.startswith("|"): return None
        p = line.split("|")
        if len(p) < 2: return None
        kind = p[1]
        event = None
        if kind == "player" and len(p) > 3: self.players[p[2]] = p[3]
        elif kind == "tier" and len(p) > 2: self.format = p[2]
        elif kind == "turn" and len(p) > 2:
            try: self.turn = int(p[2])
            except Exception: pass
            return self.snapshot()
        elif kind == "win" and len(p) > 2:
            self.winner = p[2]; event = f"🏆 {self.winner} gagne le combat."
            self.moments.append(event)
        elif kind in ("poke", "switch", "drag", "replace") and len(p) > 3:
            side = p[2][:2]; name = p[3].split(",")[0].strip()
            if side in self.revealed and name:
                if name not in self.revealed[side]: self.revealed[side].append(name)
                if kind != "poke":
                    self.active[side] = name
                    self.boosts[side] = {}
                    if len(p) > 4:
                        m = re.match(r"(\d+)(?:/(\d+))?", p[4].strip())
                        if m: self.hp[side][name] = round(100.0 * int(m.group(1)) / int(m.group(2) or 100), 1)
        elif kind == "move" and len(p) > 3:
            side = p[2][:2]
            if to_id(p[3]) in _ROLES_MOVES["setup"]:
                event = f"⚠ Tour {self.turn} : {self._name(side)} se booste avec {p[3].strip()} — danger si on le laisse faire."
                self.moments.append(event)
            elif to_id(p[3]) in _ROLES_MOVES["hazards"]:
                event = f"Tour {self.turn} : {self._name(side)} pose {p[3].strip()} (dégâts à chaque entrée adverse)."
                self.moments.append(event)
        elif kind in ("-damage", "-heal") and len(p) > 3:
            side = p[2][:2]; name = self.active.get(side)
            m = re.match(r"(\d+)(?:/(\d+))?", p[3].strip())
            if side in self.hp and name and m:
                self.hp[side][name] = round(100.0 * int(m.group(1)) / int(m.group(2) or 100), 1)
        elif kind == "faint" and len(p) > 2:
            side = p[2][:2]; name = self.active.get(side)
            if side in self.fainted:
                if name: self.fainted[side].add(name); self.hp[side][name] = 0
                other = "p2" if side == "p1" else "p1"; self.kos[other] += 1
                event = f"💥 Tour {self.turn} : {name or 'Un Pokémon'} de {self._name(side)} est K.O. ({self._name(other)} mène {self.kos[other]}-{self.kos[side]} en K.O.)."
                self.moments.append(event)
        elif kind == "-boost" and len(p) > 4:
            side = p[2][:2]
            if side in self.boosts:
                try: self.boosts[side][p[3]] = self.boosts[side].get(p[3], 0) + int(p[4])
                except Exception: pass
        elif kind == "-unboost" and len(p) > 4:
            side = p[2][:2]
            if side in self.boosts:
                try: self.boosts[side][p[3]] = self.boosts[side].get(p[3], 0) - int(p[4])
                except Exception: pass
        elif kind == "-status" and len(p) > 3:
            side = p[2][:2]
            if side in self.status and self.active.get(side):
                self.status[side][self.active[side]] = p[3].strip()
                event = f"Tour {self.turn} : {self.active[side]} ({self._name(side)}) est maintenant {p[3].strip()}."
        elif kind == "-sidestart" and len(p) > 3:
            side = p[2][:2]
            if side in self.hazards: self.hazards[side].add(p[3].split(":")[-1].strip())
        elif kind == "-sideend" and len(p) > 3:
            side = p[2][:2]
            if side in self.hazards: self.hazards[side].discard(p[3].split(":")[-1].strip())
        elif kind == "-weather" and len(p) > 2:
            self.weather = None if p[2] == "none" else p[2]
        elif kind == "-fieldstart" and len(p) > 2:
            self.terrain = p[2].split(":")[-1].strip()
        elif kind == "-crit" and len(p) > 2:
            event = f"🍀 Tour {self.turn} : coup critique sur {self.active.get(p[2][:2], '?')} — part de chance."
            self.moments.append(event)
        elif kind == "-miss" and len(p) > 2:
            event = f"Tour {self.turn} : {self.active.get(p[2][:2], '?')} rate son attaque."
            self.moments.append(event)
        if event: self.last_events = (self.last_events + [event])[-5:]
        return None
    def _side_score(self, side):
        alive = max(0, 6 - len(self.fainted[side]))
        hp_total = sum(v for k, v in self.hp[side].items() if k not in self.fainted[side])
        # Pokémon non révélés comptés pleins (100 %) : estimation prudente
        unrevealed = max(0, 6 - len(self.revealed[side]))
        hp_total += 100 * unrevealed
        boosts = sum(v for v in self.boosts[side].values() if v > 0)
        other = "p2" if side == "p1" else "p1"
        return alive * 100 + hp_total + boosts * 25 - len(self.hazards[side]) * 20 \
            - len(self.status[side]) * 15 + self.kos[side] * 40
    def snapshot(self):
        import math
        s1, s2 = self._side_score("p1"), self._side_score("p2")
        prob1 = round(100 / (1 + math.exp(-(s1 - s2) / 180)), 1)
        alive = {s: max(0, 6 - len(self.fainted[s])) for s in ("p1", "p2")}
        leader = "p1" if prob1 > 55 else ("p2" if prob1 < 45 else None)
        lines = []
        titre = f"Tour {self.turn}" + (f" — {self.format}" if self.format else "")
        lines.append(titre)
        for side in ("p1", "p2"):
            act = self.active.get(side)
            hp = self.hp[side].get(act) if act else None
            lines.append(f"• {self._name(side)} : {alive[side]} Pokémon en vie, "
                         f"{self.kos[side]} K.O. infligé(s)"
                         + (f", actif {act} à {hp} % PV" if act and hp is not None else "")
                         + (f", hazards subis : {', '.join(sorted(self.hazards[side]))}" if self.hazards[side] else ""))
        if self.winner:
            lines.append(f"🏆 Combat terminé : {self.winner} gagne.")
        elif leader:
            lines.append(f"➡ Avantage estimé : {self._name(leader)} "
                         f"({prob1 if leader == 'p1' else round(100 - prob1, 1)} % — heuristique, pas une certitude).")
        else:
            lines.append(f"➡ Combat serré pour l'instant ({self._name('p1')} {prob1} % / {self._name('p2')} {round(100 - prob1, 1)} %).")
        if self.weather: lines.append(f"Météo : {self.weather}.")
        if self.terrain: lines.append(f"Terrain : {self.terrain}.")
        for e in self.last_events[-2:]: lines.append(e)
        return {"tour": self.turn, "format": self.format, "vainqueur": self.winner,
                "joueurs": dict(self.players), "en_vie": alive, "kos": dict(self.kos),
                "actifs": dict(self.active), "pv_actifs": {s: self.hp[s].get(self.active.get(s)) for s in ("p1", "p2")},
                "probabilite_victoire_pct": {"p1": prob1, "p2": round(100 - prob1, 1)},
                "avantage": self._name(leader) if leader else "serré",
                "resume_usager_moyen": "\n".join(lines), "moments_cles": list(self.moments[-10:])}

def analyser_temps_reel(texte=None, replay_id=None):
    """Rejoue un combat tour par tour comme en temps réel, en langage clair."""
    if replay_id and not texte:
        rid = replay_id.strip().rstrip("/").split("/")[-1]
        texte = _fetch_replay_log(rid)
    if not texte:
        return {"obstacle": "aucun combat fourni (log, HTML ou id de replay)"}
    if "<html" in texte[:2000].lower() or "replaylog-" in texte:
        m = re.search(r'class="log"[^>]*>(.*?)</script>', texte, re.S) or \
            re.search(r'class="battle-log-data"[^>]*>(.*?)</script>', texte, re.S)
        if m: texte = m.group(1)
    rt = AnalyseurTempsReel(); timeline = []
    for line in texte.splitlines():
        snap = rt.feed(line)
        if snap: timeline.append(snap)
    final = rt.snapshot()
    return {"mode": "temps_reel_replay", "tours": rt.turn, "vainqueur": rt.winner,
            "timeline": timeline, "etat_final": final, "moments_cles": rt.moments,
            "resume_usager_moyen": final["resume_usager_moyen"],
            "note": "Probabilités heuristiques sur informations révélées; le direct se fait via l'onglet Analyseur (salle battle-...)."}


# --- Tableau de bord personnel : coach a partir des replays publics ---
def tableau_de_bord_personnel(user, maximum=30):
    """Personal dashboard from a player's public replays: record, rating by
    format, frequent opponents, best-performing revealed Pokemon, recurring
    mistakes (heuristic, transparent) and concrete coaching points."""
    if not user or not str(user).strip():
        return {"obstacle": "pseudo requis"}
    user = str(user).strip(); uid = to_id(user)
    maximum = max(1, min(int(maximum), 50))
    rows = _replay_rows(user=user, maximum=maximum)
    formats = {}; opponents = Counter(); species = {}
    wins = losses = analysed = 0
    totals = Counter(); turns_total = 0; build_scores = []
    recent = []
    for r in rows:
        fmt = r.get("format", "?")
        slot = formats.setdefault(fmt, {"replays": 0, "ratings": [], "wins": 0, "losses": 0})
        slot["replays"] += 1
        if r.get("rating"): slot["ratings"].append(r["rating"])
        for p in r.get("players", []):
            if to_id(p) != uid: opponents[p] += 1
        try:
            txt = _fetch_replay_log(r["id"])
            parsed = _parse_replay_log(txt)
            analysis = analyser_combat(texte=txt, rating=r.get("rating"))
        except Exception:
            continue
        side = next((s for s, n in parsed["players"].items() if to_id(n) == uid), None)
        if not side or analysis.get("mode") != "combat":
            continue
        analysed += 1
        won = bool(parsed["winner"] and to_id(parsed["winner"]) == uid)
        if parsed["winner"]:
            if won: wins += 1; slot["wins"] += 1
            else: losses += 1; slot["losses"] += 1
        camp = analysis["camps"][side]; st = camp["statistiques"]
        turns_total += analysis.get("tours") or 0
        build_scores.append(camp["construction_equipe"]["score"])
        for k in ("kos", "faints", "switches", "misses", "crits", "crits_subis",
                  "setup", "hazards_posés"):
            totals[k] += st.get(k, 0)
        totals["degats_infliges_pct"] += st.get("degats_infliges_pct", 0)
        totals["degats_subis_pct"] += st.get("degats_subis_pct", 0)
        for name in camp["equipe_revelee"]:
            s = species.setdefault(name, {"appearances": 0, "wins": 0, "losses": 0})
            s["appearances"] += 1
            if parsed["winner"]: s["wins" if won else "losses"] += 1
        if len(recent) < 10:
            recent.append({"id": r.get("id"), "format": fmt, "rating": r.get("rating"),
                           "winner": parsed["winner"], "turns": analysis.get("tours"),
                           "url": f"https://replay.pokemonshowdown.com/{r.get('id')}"})
        time.sleep(0.2)
    decided = wins + losses
    per_format = []
    for fmt, s in sorted(formats.items(), key=lambda kv: -kv[1]["replays"]):
        d = s["wins"] + s["losses"]
        per_format.append({"format": fmt, "replays": s["replays"],
            "rating_moyen_replays": round(sum(s["ratings"]) / len(s["ratings"]), 1) if s["ratings"] else None,
            "rating_max_replay": max(s["ratings"]) if s["ratings"] else None,
            "victoires": s["wins"], "defaites": s["losses"],
            "winrate_pct": round(100 * s["wins"] / d, 1) if d else None})
    best = []
    for name, s in species.items():
        d = s["wins"] + s["losses"]
        best.append({"pokemon": name, **s,
                     "winrate_pct": round(100 * s["wins"] / d, 1) if d else None})
    best.sort(key=lambda x: (-(x["winrate_pct"] or 0), -x["appearances"]))
    avg_turns = round(turns_total / analysed, 1) if analysed else None
    mistakes = []
    if analysed:
        if totals["misses"] / analysed >= 1:
            mistakes.append(f"Attaques ratées fréquentes ({totals['misses']} en {analysed} combats) : vérifier la précision des moves clés et prévoir un plan B.")
        if totals["faints"] > totals["kos"]:
            mistakes.append(f"Plus de K.O. subis qu'infligés ({totals['faints']} contre {totals['kos']}) : préserver les checks défensifs plus longtemps.")
        if avg_turns and totals["switches"] / max(turns_total, 1) > 0.45:
            mistakes.append("Switches très fréquents par tour : risque de perdre l'initiative et de subir les hazards; envisager plus de pivots offensifs.")
        if totals["hazards_posés"] == 0:
            mistakes.append("Aucun hazard posé sur l'échantillon : ajouter Stealth Rock/Spikes ou un moyen de pression passive.")
        if totals["setup"] == 0:
            mistakes.append("Aucun setup tenté sur l'échantillon : un win condition clair aiderait à conclure les parties serrées.")
        if build_scores and sum(build_scores) / len(build_scores) < 55:
            mistakes.append("Score moyen de construction d'équipe faible sur les informations révélées : revoir les rôles couverts (hazards, removal, pivot, speed control).")
    if not mistakes and analysed:
        mistakes.append("Aucune erreur récurrente nette sur cet échantillon; continuer à accumuler des replays pour affiner.")
    summary = (f"{user} : {wins}V-{losses}D"
               + (f" ({round(100*wins/decided,1)} %)" if decided else "")
               + f" sur {analysed} replay(s) public(s) analysé(s). "
               + (f"Meilleur Pokémon révélé : {best[0]['pokemon']}." if best else ""))
    return {"pseudo": user, "resume_coach": summary,
            "replays_publics_trouves": len(rows), "replays_analyses": analysed,
            "victoires": wins, "defaites": losses,
            "winrate_pct": round(100 * wins / decided, 1) if decided else None,
            "tours_moyens": avg_turns,
            "score_construction_moyen": round(sum(build_scores) / len(build_scores), 1) if build_scores else None,
            "rating_par_format": per_format,
            "adversaires_frequents": opponents.most_common(10),
            "pokemon_qui_performent": best[:12],
            "totaux": dict(totals), "erreurs_recurrentes": mistakes,
            "derniers_replays": recent,
            "note": "Données publiques seulement; équipes révélées partielles; rating = rating du replay, pas un Elo ladder officiel en direct."}


def url_serveur(server="main"):
    """Official page of the chosen server, for quick-connect.

    Doctrine (ROADMAP): Forge NEVER asks for, stores or relays a Showdown
    password. Quick-connect only opens the chosen server's own page in
    the browser; the password is typed there, on the official page."""
    srv = str(server or "main").strip()
    if srv in ("main", "showdown", ""):
        return "https://play.pokemonshowdown.com/"
    if srv.startswith(("http://", "https://")):
        return srv
    if re.fullmatch(r"[a-z0-9-]+", srv):
        return f"https://{srv}.psim.us/"
    return "https://play.pokemonshowdown.com/"


# --- Mode tournoi en direct : plusieurs combats publics, alertes, resumes ---
class GestionnaireTournoi:
    """Multiplex live public battles: one AnalyseurTempsReel per room,
    alert when a followed player enters a battle, automatic summary when
    a battle ends. Feed lines as (room, line); returns event dicts."""
    def __init__(self, followed=None):
        self.followed = {to_id(x): x for x in (followed or []) if to_id(x)}
        self.battles = {}; self.finished = []; self.alerts = []
    def feed(self, room, line):
        events = []
        if not room or not str(room).startswith("battle-"):
            return events
        rt = self.battles.setdefault(room, AnalyseurTempsReel())
        before_players = dict(rt.players)
        snap = rt.feed(line)
        for side, name in rt.players.items():
            if before_players.get(side) != name and to_id(name) in self.followed:
                alert = {"type": "alerte_joueur_suivi", "room": room, "joueur": name,
                          "message": f"🔔 {name} vient d'entrer en combat public ({room})."}
                self.alerts.append(alert); events.append(alert)
        if snap:
            events.append({"type": "tour", "room": room, "snapshot": snap})
        if rt.winner and room not in [f["room"] for f in self.finished]:
            final = rt.snapshot()
            done = {"type": "combat_termine", "room": room, "vainqueur": rt.winner,
                    "joueurs": dict(rt.players), "tours": rt.turn,
                    "resume_automatique": final["resume_usager_moyen"],
                    "moments_cles": list(rt.moments[-10:])}
            self.finished.append(done); events.append(done)
        return events
    def etat(self):
        return {"combats_suivis": len(self.battles),
                "combats_termines": len(self.finished),
                "alertes": list(self.alerts),
                "en_cours": {room: rt.snapshot() for room, rt in self.battles.items()
                             if not rt.winner},
                "termines": list(self.finished)}


if __name__ == "__main__":
    import sys
    cmd = sys.argv[1] if len(sys.argv) > 1 else "banque"
    arg = sys.argv[2] if len(sys.argv) > 2 else ""
    if cmd == "profil":
        print(json.dumps(profil_joueur(arg), ensure_ascii=False, indent=1))
    elif cmd == "ladder":
        print(json.dumps(ladder(arg or "gen9ou"), ensure_ascii=False, indent=1))
    elif cmd == "usage":
        mois, fmt = (arg.split(":") + ["gen9ou"])[:2] if arg else (mois_usage_defaut(), "gen9ou")
        print(json.dumps(usage_top(mois, fmt), ensure_ascii=False, indent=1))
    elif cmd == "replays":
        print(json.dumps(analyser_replays_locaux(), ensure_ascii=False, indent=1))
    elif cmd == "outils":
        print(json.dumps(inventaire_outils(), ensure_ascii=False, indent=1))
    elif cmd in ("servers", "list-servers", "serveurs"):
        print(json.dumps(lister_serveurs(), ensure_ascii=False, indent=1))
    elif cmd in ("formats", "list-formats"):
        print(json.dumps(lister_formats(), ensure_ascii=False, indent=1))
    elif cmd in ("rooms", "list-rooms", "salons"):
        print(json.dumps(lister_salons_publics_serveur(arg or "main"), ensure_ascii=False, indent=1))
    elif cmd in ("collect-server",):
        # arg: server[:room]  (custom address may contain ':'; use -- via collecter in UI for those)
        server, _, room = arg.partition(":")
        print(json.dumps(collecter_pseudos_serveur(server or "main", room or "all"), ensure_ascii=False, indent=1))
    elif cmd in ("analyse-combat", "battle-analyzer"):
        # arg: replay id, or empty = log/HTML/paste on stdin
        print(json.dumps(analyser_combat(texte=None if arg else sys.stdin.read(), replay_id=arg or None), ensure_ascii=False, indent=1))
    elif cmd in ("temps-reel", "live-analyzer"):
        print(json.dumps(analyser_temps_reel(texte=None if arg else sys.stdin.read(), replay_id=arg or None), ensure_ascii=False, indent=1))
    elif cmd in ("dashboard", "tableau-de-bord", "coach"):
        print(json.dumps(tableau_de_bord_personnel(arg), ensure_ascii=False, indent=1))
    elif cmd in ("scout",):
        print(json.dumps(scout_joueur(arg), ensure_ascii=False, indent=1))
    elif cmd in ("replay-search", "finder"):
        # arg: user|opponent|format|pokemon|move
        parts=(arg.split("|")+[""]*5)[:5]
        print(json.dumps(rechercher_replays(user=parts[0] or None, opponent=parts[1] or None,
            formatid=parts[2] or None, pokemon=parts[3] or None, move=parts[4] or None), ensure_ascii=False, indent=1))
    elif cmd in ("vault", "coffre"):
        print(json.dumps(coffre_equipes(), ensure_ascii=False, indent=1))
    elif cmd in ("journal",):
        print(json.dumps(journal_ladder(arg or "gen9ou"), ensure_ascii=False, indent=1))
    elif cmd in ("collect", "collecter"):
        print(json.dumps(collecter_pseudos(arg or "all"), ensure_ascii=False, indent=1))
    elif cmd in ("ajouter", "add-usernames"):
        # Names may be passed as one comma-separated argument or piped on stdin,
        # one per line. They are deduplicated into data/usernames.txt.
        saisie = arg if arg else sys.stdin.read()
        print(json.dumps(ajouter_pseudos(saisie), ensure_ascii=False, indent=1))
    elif cmd in ("meta","meta-explorer","bo3","planner","multicalc","generate","probabilites","probabilities"):
        import meta_tools, sys as _sys
        _sys.argv=[_sys.argv[0], {"meta-explorer":"meta","probabilities":"probabilites"}.get(cmd,cmd)]+_sys.argv[2:]
        import runpy; runpy.run_module("meta_tools", run_name="__main__")
    elif cmd in ("banque", "bank", "statut", "status"):
        print(json.dumps(banque(), ensure_ascii=False, indent=1))
    elif cmd in ("chercher", "search-user"):
        print(json.dumps(chercher_pseudo(arg), ensure_ascii=False, indent=1))
    else:
        print(f"Commande inconnue : {cmd}", file=sys.stderr)
        print("Commandes : profil, ladder, usage, replays, outils, servers, "
              "formats, rooms, collect, collect-server, ajouter, chercher, "
              "banque, analyse-combat, temps-reel, dashboard, scout, "
              "replay-search, vault, journal, meta, bo3, multicalc, "
              "generate, probabilites", file=sys.stderr)
        sys.exit(2)
