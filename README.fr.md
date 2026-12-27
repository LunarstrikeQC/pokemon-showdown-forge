# Pokemon Showdown Forge — Français

> **Outil tiers non officiel** (anciennement Showdown Registry Toolkit). Non affilié à Pokémon, Nintendo, Game Freak, Smogon ou Pokémon Showdown. Pokémon et Pokémon Showdown sont des marques de leurs propriétaires respectifs ; aucun logo ni asset protégé n'est inclus.

[![CI](https://github.com/LunarstrikeQC/pokemon-showdown-forge/actions/workflows/ci.yml/badge.svg)](https://github.com/LunarstrikeQC/pokemon-showdown-forge/actions/workflows/ci.yml) [![License: MIT](https://img.shields.io/badge/License-MIT-blue.svg)](LICENSE) [![Latest release](https://img.shields.io/github/v/release/LunarstrikeQC/pokemon-showdown-forge)](https://github.com/LunarstrikeQC/pokemon-showdown-forge/releases)

Boîte à outils bureau gratuite et open-source pour joueurs compétitifs de Pokémon Showdown : connaître les joueurs, la méta et vos replays dans une seule fenêtre, avec des **données publiques seulement** par défaut.

**Langues :** English (default) · [Français](README.fr.md) · [Español](README.es.md) · [Deutsch](README.de.md) · [Italiano](README.it.md) · [Português](README.pt.md) · [日本語](README.ja.md) · [中文](README.zh.md)

Interface en 8 langues (anglais par défaut), sélecteur en haut, thème inspiré de Showdown 100 % maison, aucun asset protégé : outil tiers indépendant non officiel.

## 🏠 Votre serveur temporaire, en un clic

La fonction que les joueurs demandent en premier : ouvrez l'onglet
**Serveur**, cliquez **« Ouvrir mon serveur »**, et vous hébergez
votre serveur Showdown temporaire sur votre machine — pour vos amis,
une soirée de ligue ou tester des formats.

- **Aucun port sur le routeur, aucune IP maison montrée aux invités**,
  aucun hébergement central : le serveur écoute en local et les
  invités n'y accèdent que par *votre propre* tunnel sortant
  (ngrok / Tailscale / personnalisé), ou pas du tout.
- **Code d'invitation** pour vos amis (discussion + combats) ; sans
  lui, les invités sont en lecture seule. Le code hôte est pour vous
  seul. **Arrêt automatique** après la durée choisie, arrêt propre,
  aucun processus orphelin.
- Le serveur MIT `smogon/pokemon-showdown` est téléchargé depuis
  l'amont au premier clic seulement, avec votre accord explicite —
  jamais inclus dans Forge. Limites honnêtes et détails :
  [`TEMP_SERVER.md`](TEMP_SERVER.md).

Nouveau ici ? Le guide de premier lancement (5 écrans simples, qu'on
peut passer, affiché une fois) vous fait choisir la langue, le
serveur, **votre serveur temporaire**, votre premier pseudo et votre
premier téléchargement.

## Ce que ça fait

- **Banque de pseudos livrée vide** : aucun pseudo dans le dépôt, `data/usernames.txt.example` est vide, vous constituez la vôtre ; elle reste sur votre machine, ignorée par Git, jamais téléversée.
- **Collecteur de pseudos** : invité lecture seule, aucun message de chat, énumère les salons publics (principal + secondaires), échantillonne les combats publics, dédoublonne et met à jour `data/usernames.txt`. Choix : **tous les salons publics en une fois** (défaut) ou **un salon précis** après actualisation de la liste ; un salon précis reste précis.
- **Saisie manuelle** : un pseudo, plusieurs séparés par des virgules, ou un par ligne, ajoutés avec dédoublonnage selon l'identifiant normalisé Showdown.
- **Vérifier TOUS les pseudos → un ZIP** : chaque pseudo vérifié un par un sur replay.pokemonshowdown.com, tous ses replays publics dans un seul ZIP (`replays/*.log`, `manifest.json`, `index.csv`), destination au choix ; **annuler annule le téléchargement**, aucun ZIP créé. Barre de progression, dédup par ID de replay.
- **Télécharger TOUS les replays en HTML** : un fichier HTML par combat (`replays-html/*.html` + manifest + index), doublons éliminés par ID et par contenu identique (SHA-256).
- **Profils, Scout, Replay Finder** : formats joués, adversaires fréquents, rating moyen, espèces/leads/moves/items révélés, filtre par joueur, adversaire, format, Pokémon, move, vainqueur et rating.
- **Analyse locale, ladders, usage Smogon** : espèces, moves, leads, vainqueurs ; top des ladders publics (Elo, GXE, victoires/défaites) ; usage mensuel avec cache local ; journal de ladder local.
- **Équipe / Paste et Coffre d'équipes** : analyse d'export/paste expliquée (forces, failles, suggestions), sauvegarde locale de vos équipes. Le format est **détecté automatiquement** — Pokémon Champions BSS Reg M-D (SP 66/32, niveau 50, formes Méga, objets du format, pick-3) ou classique Gen 9 (EV) — avec sélecteur manuel Champions / non-Champions ; le format retenu est affiché en tête du résultat.
- **Générateur de teams** : bouton « Générer une team », aléatoire pur en un clic ou critères imposés, dans **tous les formats teambuilding du serveur principal** (sélecteur avec recherche, groupes par section, formats aléatoires étiquetés). Chaque set du pool a été validé contre chaque format par le validateur officiel amont et chaque team générée est auto-validée avant affichage. Archétype, Pokémon à inclure/exclure, types exclus, Méga requise/interdite, notée par l'analyseur, paste copiable. Même bouton dans l'application et la PWA.
- **Extraction de teams depuis un replay** : téléverse un replay HTML (ou URL), choisis p1/p2/les deux, complétion guidée Pokémon par Pokémon (rôle/style), champs connus (prouvés par le log) distincts des inférés, export TXT après confirmation de l'emplacement.
- **Damage Calc et paliers de vitesse** : moteur officiel `@smogon/calc` en dépendance npm, non vendorisé.
- **Analyseur de combat** : ID/URL de replay, log, HTML ou paste ; niveau estimé, équipe mieux bâtie (score transparent), forces, faiblesses et améliorations concrètes, sur informations révélées seulement.
- **Analyse en temps réel** : suivi d'un combat public en direct (spectateur lecture seule, aucun compte), résumé en langage clair à chaque tour, qui mène, probabilité estimée, K.O., PV, hazards, boosts, moments clés ; tout replay peut être rejoué tour par tour.
- **Mon tableau de bord** : record, winrate, rating par format, adversaires fréquents, Pokémon qui performent, erreurs récurrentes et coaching. Connexion rapide : un bouton ouvre la page officielle du serveur choisi dans votre navigateur — Forge ne demande jamais votre mot de passe, tapez-le là seulement.
- **Tournoi en direct** : plusieurs combats publics en même temps, alerte quand un joueur suivi entre en combat, résumé automatique à la fin de chaque combat.
- **Outils indépendants** : télécharger des outils libres (damage-calc, poke-env, outils pkmn, pokepaste…) depuis leurs propres dépôts, jamais lancés automatiquement, ou ouvrir leur page officielle en ligne ; licences affichées.

## Règles intégrées (fair play)

- Données publiques seulement ; aucun mot de passe demandé, stocké ou relayé par Forge. Aucun contournement.
- Borné et poli : concurrence limitée, plafond de requêtes, déduplication, réutilisation des logs locaux, **arrêt immédiat sur HTTP 403/429**.
- Aucune suppression automatique : vos replays et ZIP restent jusqu'à ce que vous les effaciez. Bouton **⚠ Purger TOUS les replays locaux…** manuel, avertissement irréversible très clair et confirmation explicite (pseudos et ZIP conservés).

## Serveurs et formats, mis à jour automatiquement

Sélecteur de serveur : **main** par défaut, side servers enregistrés, ou votre adresse personnalisée/non enregistrée (`https://hôte:port`, locale seulement, jamais publiée). La liste officielle des serveurs actifs est **vérifiée à l'ouverture et toutes les 15 minutes**, cache local jamais publié, choix préservé, bouton d'actualisation immédiate. Même principe pour **tous les formats de combat officiels** : liste vérifiée à l'ouverture et toutes les 15 minutes, filtre appliqué aux téléchargements de replays et au Replay Finder (défaut : tous les formats).

## Limites honnêtes et vie privée locale d'abord

- **Local d'abord** : aucun compte, aucune télémétrie, banque de
  pseudos livrée **vide** et qui ne quitte jamais votre machine. Ce
  qui sort, quand et vers qui : tableau dans
  [`SECURITY.md`](SECURITY.md).
- **Données publiques seulement** par défaut ; requêtes bornées et
  polies, arrêt immédiat sur HTTP 403/429. Aucune suppression
  automatique.
- **Compatibilité** : export Showdown/pokepaste, équipes packed,
  sauvegarde JSON du teambuilder, replays HTML/JSON/log — voir
  [`COMPATIBILITY.md`](COMPATIBILITY.md). Pas de codes de location
  cartouche, pas de sauvegardes de jeu, pas de formats propriétaires
  fermés.
- La PWA téléphone ne peut pas héberger le serveur temporaire
  (limite du navigateur) ; l'hébergement demande l'application
  bureau. Les builds ne sont pas signés (votre système peut avertir
  au premier lancement). Développement occasionnel, guidé par les
  retours — voir [`ROADMAP.md`](ROADMAP.md) et les gabarits d'issues.

## Installation

**Installateurs natifs (le plus simple) :** téléchargez UN fichier pour
votre système depuis GitHub Releases et double-cliquez - rien d'autre à
télécharger, Python, Tkinter et Node.js sont intégrés :

- **Windows :** `Pokemon-Showdown-Forge-Setup.exe` - installation par utilisateur
  (sans admin), lanceurs Bureau + menu Démarrer, liste de pseudos préservée.
- **macOS :** `Pokemon-Showdown-Forge-macOS-arm64.zip` (Apple Silicon) ou
  `-x64.zip` (Intel) - glissez **Pokemon Showdown Forge.app** dans Applications ;
  premier lancement clic droit > Ouvrir (build non signé).
- **Linux :** `pokemon-showdown-forge_1.2.0_amd64.deb` - double-clic ou
  `sudo apt install ./pokemon-showdown-forge_1.2.0_amd64.deb`, puis lancez
  **Pokemon Showdown Forge** depuis le menu (ou `pokemon-showdown-forge` ; l'ancienne commande `showdown-toolkit` fonctionne toujours).
- **Téléphone :** ouvrez le lien PWA ci-dessous - Android Chrome >
  Installer l'application, iOS Safari > Partager > Sur l'écran d'accueil.

**Édition portable (recommandée) : rien à installer.** Téléchargez le ZIP portable de votre système depuis les Releases GitHub, décompressez-le et double-cliquez le lanceur. Python avec Tkinter, Node.js et la dépendance du calculateur sont **intégrés** au paquet. Votre liste de pseudos démarre vide. Vous venez de Showdown Registry Toolkit ? Les éditions installées gardent leur dossier d'installation existant : liste de pseudos et réglages sont préservés ; pour l'édition portable, copiez votre ancien `data/usernames.txt` dans le `data/` du nouveau dossier.

Les développeurs peuvent lancer depuis les sources (Python 3.10+ avec Tkinter, Node.js 18+) :

```bash
git clone https://github.com/LunarstrikeQC/pokemon-showdown-forge.git
cd pokemon-showdown-forge
npm install --ignore-scripts
cp data/usernames.txt.example data/usernames.txt
python3 src/showdown_registry_app.py
```

Ou installateur en un clic Windows/Linux/macOS depuis les Releases GitHub (ou `python3 installers/build_installers.py`) : double-clic, installation utilisateur sans admin, lanceur Bureau/menu, liste vide au départ.

## Utilisation en ligne de commande

```bash
node src/collect_usernames.mjs all
node src/collect_usernames.mjs --list-rooms
node src/collect_usernames.mjs --room lobby
node src/collect_usernames.mjs --list-servers
node src/collect_usernames.mjs --server dawn all
node src/collect_usernames.mjs --server https://your-server.example:8000 all
python3 src/ps_replay_downloader.py --verify-all --users-file data/usernames.txt --out data/replays --zip-out ~/replays.zip
python3 src/ps_replay_downloader.py --verify-all --file-format html --format gen9ou --users-file data/usernames.txt --zip-out ~/replays-html.zip
python3 src/showdown_registry_core.py profil "Some Username"
python3 src/showdown_registry_core.py ladder gen9ou
python3 src/showdown_registry_core.py usage 2026-11:gen9ou
python3 src/showdown_registry_core.py analyse-combat <replay-id>
python3 src/showdown_registry_core.py temps-reel <replay-id>
python3 src/showdown_registry_core.py dashboard <username>
python3 src/showdown_registry_core.py formats
node src/tournament_live.mjs --followed "Player1,Player2" --max-battles 6
```

`REGISTRE_BASE` choisit où vivent vos données locales (défaut `./data`).

## Structure du dépôt

```
src/showdown_registry_app.py    desktop interface (Tkinter)
src/showdown_registry_core.py   profiles, ladders, usage, analysis, dashboard
src/ps_replay_downloader.py     replay search/download, verify-all → ZIP
src/collect_usernames.mjs       public-room username collector
src/calc-bridge.mjs             bridge to @smogon/calc
src/translations.py             interface strings, 8 languages (EN default)
installers/                     one-click installers (Windows/Linux/macOS)
data/usernames.txt.example      empty list — build your own
THIRD_PARTY.md                  third-party projects and licenses
```

## Licences et affiliation

MIT pour le code de ce dépôt. Les outils tiers ne sont pas inclus ; voir `THIRD_PARTY.md` (MIT pour la plupart, AGPL pour le client Showdown et Showdex, hors dépôt). `@smogon/calc` est une dépendance npm.

Pokémon et Pokémon Showdown sont des marques de leurs propriétaires respectifs. Logiciel tiers indépendant non officiel, non affilié à Nintendo, Game Freak, Smogon ou Pokémon Showdown.

## Android et iOS (PWA)

`mobile/` est une application téléphone installable : Android Chrome → Installer ; iOS Safari → Partager → Sur l’écran d’accueil. Serveurs/formats actualisés à l’ouverture et aux 15 minutes, banque vide sur le téléphone, replays publics, analyseur, tableau public et tournoi en direct, en 8 langues. Voir `mobile/README.md` pour l’hébergement et les limites iOS/CORS.

## Meta / Bo3 / MultiCalc

Réimplémentations maison des fonctions prioritaires des principaux outils Showdown (aucun code copié ; Showdex AGPL et Pikalytics propriétaire respectés) : **meta explorer** (tendances, top movers, archétypes, leads, checks), **journal Bo3** (sets, paires de leads, winrate, notes, matchup planner), **MultiCalc** (dégâts en masse via @smogon/calc MIT), **pages visuelles d’équipe** HTML multi-équipes, **générateur pondéré par usage**, **import d’équipes de tournois** publics, **probabilités/hax**. Nouvel onglet **Meta / Bo3 / MultiCalc**, 8 langues. CLI : `meta`, `bo3`, `multicalc`, `generate`, `probabilites`. L’extension enrichit aussi les tooltips de combat (faiblesses) avec liens Smogon/Damage Calc.
