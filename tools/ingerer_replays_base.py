#!/usr/bin/env python3
"""Ingestion des replays déjà sur le disque vers la base d'équipes.

Contraintes (Eric-Carl, 27 déc. 2026) : processus SÉPARÉ des
téléchargeurs de replays (principal, delta 10k, delta 15 682, delta
automatique), aucune requête réseau, lecture des HTML déjà sur le
disque seulement, priorité basse CPU/IO (nice/ionice), débit borné
et réglable, pause automatique si la charge système est élevée.
Les téléchargements gardent la priorité absolue et leur rythme sûr.

Usage :
  python3 tools/ingerer_replays_base.py \
      --replays /chemin/dossier-replays \
      --base /chemin/base-equipes \
      --max 200 --debit 2
"""
import argparse
import json
import os
import pathlib
import sys
import time

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent
                       / "src"))
import showdown_registry_core as core  # noqa: E402
from team_base import BaseEquipes  # noqa: E402


def priorite_basse():
    try:
        os.nice(15)
    except Exception:
        pass
    try:
        # ionice idle class via syscall ioprio_set si disponible.
        import ctypes
        libc = ctypes.CDLL(None, use_errno=True)
        # IOPRIO_WHO_PROCESS=1, classe idle=3 << 13
        libc.syscall(251, 1, 0, 3 << 13)
    except Exception:
        pass


def charge_systeme():
    try:
        return os.getloadavg()[0]
    except Exception:
        return 0.0


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--replays", required=True,
                        help="dossier des replays HTML déjà téléchargés")
    parser.add_argument("--base", required=True,
                        help="dossier de la base d'équipes (privée)")
    parser.add_argument("--max", type=int, default=200,
                        help="nombre max de replays ce lot (défaut 200)")
    parser.add_argument("--debit", type=float, default=2.0,
                        help="replays/seconde max (défaut 2)")
    parser.add_argument("--charge-max", type=float, default=4.0,
                        help="pause si loadavg 1min dépasse ce seuil")
    parser.add_argument("--filtre", default="",
                        help="préfixe de nom de fichier (ex. gen9ou-)")
    parser.add_argument("--etat", default="",
                        help="fichier d'état (reprise sans re-traiter)")
    args = parser.parse_args()

    priorite_basse()
    base = BaseEquipes(args.base)
    dossier = pathlib.Path(args.replays)
    etat_path = pathlib.Path(args.etat) if args.etat else \
        pathlib.Path(args.base) / "ingestion-etat.json"
    vus = set()
    if etat_path.exists():
        try:
            vus = set(json.loads(etat_path.read_text())["vus"])
        except Exception:
            vus = set()

    fichiers = sorted(
        [p for p in dossier.rglob("*.html") if p.name not in vus
         and p.name.startswith(args.filtre)],
        key=lambda p: p.name)[:args.max]
    print("Lot : %d replay(s), base actuelle %d team(s), débit max "
          "%.1f/s, priorité basse" % (len(fichiers), len(base),
                                      args.debit), flush=True)
    traites = ajoutees = doublons = erreurs = 0
    debut = time.time()
    for chemin in fichiers:
        # Pause automatique sous charge : les téléchargements d'abord.
        while charge_systeme() > args.charge_max:
            print("Pause (charge %.2f > %.2f)…" %
                  (charge_systeme(), args.charge_max), flush=True)
            time.sleep(10)
        try:
            contenu = chemin.read_text(encoding="utf-8",
                                       errors="replace")
            res = core.extraire_team_replay(contenu, camp="both")
            if res.get("erreur"):
                erreurs += 1
            else:
                analyse = res["analyse"]
                for camp, eq in res["equipes"].items():
                    joueur = analyse["joueurs"][camp]
                    resultat = "gagne" if joueur.get("gagne") else \
                        ("perdu" if analyse.get("vainqueur")
                         else "inconnu")
                    entree, creee = base.ajouter(
                        analyse["formatId"], eq["paste"],
                        source=chemin.name, resultat=resultat,
                        resultats=eq.get("resultats"))
                    if creee:
                        ajoutees += 1
                    else:
                        doublons += 1
        except Exception as e:
            erreurs += 1
            print("Erreur", chemin.name, str(e)[:160], flush=True)
        vus.add(chemin.name)
        traites += 1
        # Débit borné.
        ecoule = time.time() - debut
        attendu = traites / max(args.debit, 0.01)
        if attendu > ecoule:
            time.sleep(min(attendu - ecoule, 5))
    etat_path.write_text(json.dumps({"vus": sorted(vus)}),
                         encoding="utf-8")
    print("Terminé : %d replay(s) traités, %d team(s) ajoutée(s), "
          "%d doublon(s), %d erreur(s), base = %d team(s) en %.1f s"
          % (traites, ajoutees, doublons, erreurs, len(base),
             time.time() - debut), flush=True)
    print("Par format :", json.dumps(base.statistiques(),
                                     ensure_ascii=False), flush=True)
    return 0


if __name__ == "__main__":
    sys.exit(main())
