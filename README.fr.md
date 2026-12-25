# Showdown Registry Toolkit — Français

Boîte à outils bureau gratuite et open-source pour joueurs compétitifs de Pokémon Showdown. Données publiques seulement.

Liste de pseudos livrée **vide** : constituez la vôtre avec `src/collect_usernames.mjs` (salons publics, invité, lecture seule) vers `data/usernames.txt`. Vous pouvez aussi saisir ou coller un pseudo, plusieurs pseudos séparés par des virgules, ou un pseudo par ligne dans l’onglet Joueurs / Banque, puis les ajouter à `data/usernames.txt` avec dédoublonnage. Bouton **Vérifier TOUS les pseudos → ZIP** : vérifie chaque pseudo un par un sur replay.pokemonshowdown.com, télécharge tous ses replays publics en un seul ZIP (`replays/*.log`, `manifest.json`, `index.csv`), destination au choix ; **annuler annule le téléchargement**, aucun ZIP créé, barre de progression, concurrence bornée, dédup, arrêt immédiat sur 403/429, aucune suppression automatique, tout est conservé jusqu’à ce que vous l’effaciez vous-même ; bouton **⚠ Purger TOUS les replays locaux…** manuel avec avertissement irréversible et confirmation explicite (pseudos et ZIP conservés). Plus : profils joueurs, analyse de replays locaux, ladders, usage Smogon, analyse de paste, damage calc (@smogon/calc), speed tiers. Interface en 8 langues, anglais par défaut.

Interface au thème inspiré de Showdown (dégradé bleu marine, boutons bleu/vert/rouge différenciés, onglets type salons), 100 % maison, aucun asset protégé : outil non officiel.

## Installation / Install

```bash
npm install --ignore-scripts
cp data/usernames.txt.example data/usernames.txt
python3 src/showdown_registry_app.py
```

Requirements: Python 3.10+ (Tkinter), Node.js 18+. Full documentation in English: [README.md](README.md). MIT license; third-party tools not included, see THIRD_PARTY.md. Unofficial fan-made tool.
Choix de collecte : **tous les salons publics en une fois** par défaut, ou actualisez la liste des salons dans l’onglet Joueurs / Banque et collectez **un salon précis** (`node src/collect_usernames.mjs --list-rooms`, puis `--room lobby`) ; un salon précis reste précis, les joueurs de combats publics ne sont échantillonnés qu’en mode tous salons.

## Serveurs : main, side servers enregistrés et serveurs personnalisés

Le sélecteur de serveur en haut de l'interface est sur **main** par défaut.
La liste des side servers enregistrés **se met à jour automatiquement** :
vérifiée au démarrage et revérifiée toutes les 15 minutes contre la liste
publique officielle, mise en cache locale (`data/server-list-cache.json`,
jamais publiée), serveurs apparus/disparus reflétés dans le sélecteur en
préservant votre choix ; **Actualiser les serveurs** force une vérification
immédiate. Choisissez-en un : collecte de
pseudos, liste des salons et vérification des replays suivent votre choix.
Vous pouvez aussi saisir votre **adresse personnalisée/non enregistrée**
(`https://hôte:port`, `hôte:port`, ou URL `ws://`/`wss://`) ; elle reste
locale et n'est jamais publiée. Les replays des side servers enregistrés sont
filtrés par leur préfixe dans l'archive publique centrale ; un serveur non
enregistré peut utiliser `--replay-base` vers son propre hôte de replays.

```bash
node src/collect_usernames.mjs --list-servers
node src/collect_usernames.mjs --server dawn --list-rooms
node src/collect_usernames.mjs --server dawn all
node src/collect_usernames.mjs --server https://votre-serveur.example:8000 all
python3 src/ps_replay_downloader.py --verify-all --server dawn --users-file data/usernames.txt
```

## Replay Finder, Scout, Coffre d'équipes, Journal ladder

Construit à partir de ce que les joueurs compétitifs réclament et que les
outils natifs ne fournissent pas : **Replay Finder** filtre les replays
publics par joueur, adversaire, format, Pokémon, move, vainqueur et rating ;
**Scout** agrège espèces, leads, moves, items révélés et winrate depuis les
replays publics ; le **Coffre d'équipes** sauvegarde et organise vos équipes
localement ; le **Journal ladder** photographie les ladders au fil du temps.
Données publiques seulement, borné, tout reste sur votre machine.

## Télécharger TOUS les replays en HTML

Le bouton **⬇ Télécharger automatiquement TOUS les replays de TOUS les pseudos (HTML par combat, dédoublonnés) → ZIP** vérifie chaque pseudo de votre liste et télécharge chaque replay public en **un fichier HTML par combat** (`replays-html/*.html` dans un seul ZIP, plus `manifest.json` et `index.csv`). Les doublons sont éliminés par ID de replay (le même combat vu via les deux joueurs n'est gardé qu'une fois) et par contenu identique (SHA-256). CLI : ajoutez `--file-format html` à la commande `--verify-all`.

## Analyseur de combat

L'onglet **Analyseur de combat** accepte un ID/URL de replay public, un log brut, un HTML de replay ou un paste d'équipe. Il estime le niveau de chaque joueur (rating du replay si connu, sinon performance dans ce combat), note l'équipe mieux bâtie selon les informations révélées (rôles couverts, couverture offensive, diversité des moves) et liste forces, faiblesses et améliorations concrètes par camp. CLI : `python3 src/showdown_registry_core.py analyse-combat <replay-id>` ou log/paste via stdin. Un seul combat ne prouve jamais le niveau réel.

## Analyse de combat en temps réel (langage clair)

Pas juste un téléchargeur : l'onglet Analyseur de combat suit aussi un **combat public en direct** (salle `battle-...`, spectateur lecture seule, aucun compte) et explique chaque tour en langage clair pour l'usager moyen — qui mène, probabilité de victoire estimée (heuristique), K.O., PV des actifs, hazards, boosts à surveiller, moments clés. Tout replay peut aussi être rejoué tour par tour. CLI : `python3 src/showdown_registry_core.py temps-reel <replay-id>`.

## Formats de combat : tous, auto-mis à jour, filtrables

Le **sélecteur de format de combat** liste **tous les formats officiels**
directement depuis Showdown (`https://play.pokemonshowdown.com/data/formats.js`).
La liste est **vérifiée à chaque ouverture et revérifiée toutes les
15 minutes**, cachée localement dans `data/format-list-cache.json` (jamais
publiée), formats ajoutés/retirés reflétés, choix préservé. Par défaut
**tous les formats** ; choisissez-en un (ex. `gen9ou — [Gen 9] OU`) et les
téléchargements de replays (log ou ZIP HTML) ainsi que le Replay Finder ne
récupèrent que ce format, via le filtre natif `search.json?format=`.
CLI : `--format gen9ou`.

## Installateurs en un clic (Windows / Linux / macOS)

Aucune ligne de commande : téléchargez le ZIP d'installation de votre OS
depuis les Releases GitHub (ou construisez-les avec
`python3 installers/build_installers.py`), dézippez, double-cliquez
l'installateur — `install-windows.bat`, `install-linux.sh` ou
`install-macos.command`. Installation pour votre utilisateur seulement
(sans droits admin), lanceur Bureau/menu créé, liste de pseudos **vide** au
départ. Requiert Python 3 (avec Tkinter) et Node.js. Un tag de release
(`v*`) construit et publie les trois ZIP automatiquement via GitHub Actions.

## Mon tableau de bord (coach personnel)

L'onglet **Mon tableau de bord** construit votre tableau de bord personnel
depuis vos replays publics : victoires/défaites et winrate, rating des
replays par format, adversaires fréquents, Pokémon révélés qui performent,
erreurs récurrentes (attaques ratées, balance K.O., switches excessifs,
hazards/setup absents, score de construction) et points de coaching
concrets. CLI : `python3 src/showdown_registry_core.py dashboard <pseudo>`.

## Mode tournoi en direct

L'onglet **Tournoi en direct** suit **plusieurs combats publics en même
temps** (spectateur invité lecture seule, aucun compte) : entrez les
joueurs suivis (séparés par des virgules), **alerte quand un joueur suivi
entre en combat public**, vue en langage clair de chaque combat suivi, et
**résumé automatique à la fin de chaque combat**. Les places libérées se
remplissent de nouveaux combats publics. CLI :
`node src/tournament_live.mjs --followed "Joueur1,Joueur2" --max-battles 6`.
