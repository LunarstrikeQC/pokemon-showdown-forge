# Showdown Registry Toolkit — Français

Boîte à outils bureau gratuite et open-source pour joueurs compétitifs de Pokémon Showdown. Données publiques seulement.

Liste de pseudos livrée **vide** : constituez la vôtre avec `src/collect_usernames.mjs` (salons publics, invité, lecture seule) vers `data/usernames.txt`. Vous pouvez aussi saisir ou coller un pseudo, plusieurs pseudos séparés par des virgules, ou un pseudo par ligne dans l’onglet Joueurs / Banque, puis les ajouter à `data/usernames.txt` avec dédoublonnage. Bouton **Vérifier TOUS les pseudos → ZIP** : vérifie chaque pseudo un par un sur replay.pokemonshowdown.com, télécharge tous ses replays publics en un seul ZIP (`replays/*.log`, `manifest.json`, `index.csv`), destination au choix ou dossier **Téléchargements** par défaut, barre de progression, concurrence bornée, dédup, arrêt immédiat sur 403/429, aucune suppression automatique, tout est conservé jusqu’à ce que vous l’effaciez vous-même ; bouton **⚠ Purger TOUS les replays locaux…** manuel avec avertissement irréversible et confirmation explicite (pseudos et ZIP conservés). Plus : profils joueurs, analyse de replays locaux, ladders, usage Smogon, analyse de paste, damage calc (@smogon/calc), speed tiers. Interface en 8 langues, anglais par défaut.

## Installation / Install

```bash
npm install --ignore-scripts
cp data/usernames.txt.example data/usernames.txt
python3 src/showdown_registry_app.py
```

Requirements: Python 3.10+ (Tkinter), Node.js 18+. Full documentation in English: [README.md](README.md). MIT license; third-party tools not included, see THIRD_PARTY.md. Unofficial fan-made tool.
Choix de collecte : **tous les salons publics en une fois** par défaut, ou actualisez la liste des salons dans l’onglet Joueurs / Banque et collectez **un salon précis** (`node src/collect_usernames.mjs --list-rooms`, puis `--room lobby`) ; un salon précis reste précis, les joueurs de combats publics ne sont échantillonnés qu’en mode tous salons.
