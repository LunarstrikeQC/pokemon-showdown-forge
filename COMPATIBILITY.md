# Compatibilité / Compatibility

Forge parle les formats que les joueurs utilisent déjà. Tout est
local : importer/exporter ne téléverse rien, sauf l'action explicite
« publier sur pokepaste » quand vous la cliquez.

Forge speaks the formats players already use. Everything is local:
import/export uploads nothing, except the explicit "publish to
pokepaste" action when you click it.

## Équipes / Teams

| Format | Import | Export | Notes |
|---|---|---|---|
| Showdown export / pokepaste (texte) | ✅ | ✅ | Le format universel : teambuilder, pokepaste, damage calc, forums. Nickname, genre, shiny, niveau, bonheur, Tera, Dynamax/Gigantamax, EVs/IVs, nature, moves (dont Hidden Power `[HP …]`). |
| Pokepaste URL (`pokepast.es/…`) | ✅ | ✅ (action explicite) | Téléchargement de la version `/raw` ; publication seulement sur votre clic. |
| Packed (`Nom\|\|objet\|talent\|moves\|…]…`) | ✅ | ✅ | Format de stockage du teambuilder et de `/utm` ; ancien emplacement Tera et nouveau (Dynamax + Tera) lus. |
| Sauvegarde JSON du teambuilder (`[{name, format, folder, team}]`) | ✅ | ✅ | « Backup/Restore teams » de Showdown, dans les deux sens, multi-équipes à l'import. |
| Fichier texte local (`.txt`) | ✅ | ✅ | Coffre d'équipes local, jamais téléversé. |

CLI (`src/team_tools.py`) :

```bash
python3 src/team_tools.py pack        < equipe.txt   # paste -> packed
python3 src/team_tools.py unpack      < packed.txt   # packed -> paste
python3 src/team_tools.py import-any  < entree.txt   # détecte paste/packed/JSON
python3 src/team_tools.py export-json "Mon équipe" gen9ou < equipe.txt
python3 src/team_tools.py download https://pokepast.es/xxxxxxxx
```

## Replays

| Format | Import/analyse | Export | Notes |
|---|---|---|---|
| Replay HTML (un fichier par combat) | ✅ | ✅ ZIP `replays-html/*.html` | Log extrait du bloc `battle-log-data`, entités HTML décodées. |
| Replay log brut (`.log`) | ✅ | ✅ ZIP `replays/*.log` | Format natif de l'archive publique. |
| Replay JSON (`{"log": …}`) | ✅ | — | Réponse JSON de l'archive de replays. |
| ID ou URL de replay public | ✅ | — | Analyseur de combat, temps réel tour par tour. |
| `manifest.json` + `index.csv` | — | ✅ | Dans chaque ZIP : comptes, métadonnées par replay, index tableur. |

```bash
python3 src/team_tools.py replay-log < replay.html   # HTML/JSON -> log brut
```

## Autres outils / Other tools

- **Damage calc (@smogon/calc)** : même format d'export pour les sets ;
  le calculateur intégré utilise le moteur officiel en dépendance.
- **Extension compagnon** : Chrome et Firefox, mêmes données locales.
- **Serveurs** : main, side servers enregistrés (liste auto-actualisée)
  et adresse personnalisée ; votre serveur temporaire reste local ou
  passe par votre propre tunnel sortant.
- **Limites honnêtes** : pas de codes de location (rental codes)
  cartouche, pas de fichiers de sauvegarde de jeu, pas de formats
  propriétaires fermés. Si un format public vous manque, ouvrez une
  issue « Retour utilisateur » avec un exemple anonymisé.
