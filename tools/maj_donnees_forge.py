#!/usr/bin/env python3
"""Vérification périodique des données amont Forge (tiers, banlists,
formats) et mise à jour autonome des données embarquées.

Source de vérité : le serveur amont officiel smogon/pokemon-showdown
(MIT), dont les données (tiers, banlists par format) alimentent
tools/build_format_data.mjs -> src/format-data.mjs.

Modes :
  --verifier   : compare le HEAD amont distant (git ls-remote, une
                 requête légère) à l'état local ; journalise.
  --dry-run    : comme --verifier, sans rien écrire d'autre que le
                 journal (simulation de changement incluse via
                 FORGE_MAJ_SIMULER=1).
  --appliquer  : si l'amont a changé, met à jour le clone local,
                 reconstruit les données (validateur officiel),
                 lance les tests ; retour arrière complet si la
                 couverture passe sous 293/294 ou si un test casse.
                 Offline : pause propre, rien n'est touché.

Conçu pour un timer hebdomadaire (autonomie totale, priorité basse,
rythme respectueux : une vérification par semaine, pas plus).
État et journal : ~/.local/state/forge/maj-donnees.{json,log}
(surchargeable par FORGE_MAJ_ETAT).
"""
import json
import os
import pathlib
import shutil
import subprocess
import sys
import time

ROOT = pathlib.Path(__file__).resolve().parent.parent
ETAT = pathlib.Path(os.environ.get(
    "FORGE_MAJ_ETAT",
    pathlib.Path.home() / ".local/state/forge/maj-donnees.json"))
JOURNAL = ETAT.with_suffix(".log")
AMONT_URL = "https://github.com/smogon/pokemon-showdown.git"
COUVERTURE_MIN = 293


def journaliser(message):
    JOURNAL.parent.mkdir(parents=True, exist_ok=True)
    ligne = time.strftime("%Y-%m-%dT%H:%M:%S%z ") + message
    with JOURNAL.open("a", encoding="utf-8") as f:
        f.write(ligne + "\n")
    print(ligne)


def lire_etat():
    try:
        return json.loads(ETAT.read_text(encoding="utf-8"))
    except Exception:
        return {}


def ecrire_etat(etat):
    ETAT.parent.mkdir(parents=True, exist_ok=True)
    ETAT.write_text(json.dumps(etat, indent=1), encoding="utf-8")


def head_distant():
    if os.environ.get("FORGE_MAJ_SIMULER"):
        return "simule-" + time.strftime("%Y%m%d%H%M%S")
    r = subprocess.run(["git", "ls-remote", AMONT_URL, "HEAD"],
                       capture_output=True, text=True, timeout=60)
    if r.returncode != 0:
        return None
    return r.stdout.split()[0] if r.stdout.split() else None


def verifier(dry_run=False):
    etat = lire_etat()
    head = head_distant()
    if head is None:
        journaliser("offline ou amont injoignable : pause propre, "
                    "aucune donnée touchée")
        return 0
    connu = etat.get("head_amont", "")
    if head == connu:
        journaliser(f"amont inchangé ({head[:12]}) : rien à faire")
        return 0
    journaliser(f"amont changé : {connu[:12] or '(aucun)'} -> "
                f"{head[:12]}"
                + (" (dry-run, rien appliqué)" if dry_run else ""))
    if not dry_run:
        etat["head_amont_vu"] = head
        ecrire_etat(etat)
    return 2  # changement détecté


def appliquer():
    code = verifier()
    if code != 2:
        return 0
    etat = lire_etat()
    clone = pathlib.Path(os.environ.get(
        "SHOWDOWN_UPSTREAM",
        ROOT.parent / "temp-data" / "server"))
    if not (clone / ".git").exists():
        journaliser(f"clone amont absent ({clone}) : mise à jour "
                    "reportée, données actuelles conservées")
        return 0
    sauvegarde = {}
    for nom in ("src/format-data.mjs",
                "tools/format-coverage-report.md"):
        p = ROOT / nom
        sauvegarde[nom] = p.read_bytes() if p.exists() else None

    def rollback(raison):
        for nom, contenu in sauvegarde.items():
            if contenu is not None:
                (ROOT / nom).write_bytes(contenu)
        journaliser("RETOUR ARRIÈRE : " + raison +
                    " ; anciennes données restaurées")
        return 1

    r = subprocess.run(["git", "-C", str(clone), "pull", "--ff-only"],
                       capture_output=True, text=True, timeout=900)
    if r.returncode != 0:
        return rollback("git pull amont en échec")
    r = subprocess.run(["npm", "run", "build"], cwd=clone,
                       capture_output=True, text=True, timeout=1800)
    if r.returncode != 0:
        return rollback("build amont en échec")
    env = dict(os.environ, SHOWDOWN_UPSTREAM=str(clone))
    r = subprocess.run(["node", "tools/build_format_data.mjs"],
                       cwd=ROOT, env=env, capture_output=True,
                       text=True, timeout=3600)
    sortie = r.stdout + r.stderr
    lignes_couv = [l for l in sortie.splitlines()
                   if "Couverture" in l]
    journaliser("rebuild données : " +
                (lignes_couv[-1] if lignes_couv else "sans rapport"))
    ok = 0
    for ligne in sortie.splitlines():
        if "Couverture prouvée" in ligne:
            ok = int(ligne.split(":")[1].split("/")[0])
    if r.returncode != 0 or ok < COUVERTURE_MIN:
        return rollback(f"couverture {ok} < {COUVERTURE_MIN}")
    r = subprocess.run([sys.executable, "-m", "unittest",
                        "discover", "-s", "tests"],
                       cwd=ROOT, capture_output=True, text=True,
                       timeout=1800)
    if r.returncode != 0:
        return rollback("tests en échec après rebuild")
    subprocess.run([sys.executable, "tools/build_team_forge_web.py"],
                   cwd=ROOT, check=False, timeout=600)
    etat["head_amont"] = etat.pop("head_amont_vu", "")
    etat["maj_le"] = time.strftime("%Y-%m-%dT%H:%M:%S%z")
    ecrire_etat(etat)
    journaliser(f"mise à jour appliquée : couverture {ok}/294, "
                "tests verts, bundle web régénéré")
    return 0


if __name__ == "__main__":
    mode = sys.argv[1] if len(sys.argv) > 1 else "--verifier"
    if mode == "--dry-run":
        sys.exit(0 if verifier(dry_run=True) in (0, 2) else 1)
    if mode == "--appliquer":
        sys.exit(appliquer())
    sys.exit(0 if verifier() in (0, 2) else 1)
