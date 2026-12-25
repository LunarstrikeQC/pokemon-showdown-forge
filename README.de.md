# Showdown Registry Toolkit — Deutsch

Kostenloses Open-Source-Desktop-Tool für kompetitive Pokémon-Showdown-Spieler. Nur öffentliche Daten.

Benutzernamenliste wird **leer** ausgeliefert: eigene Liste mit `src/collect_usernames.mjs` (öffentliche Räume, Gast, nur Lesen) in `data/usernames.txt` aufbauen. Du kannst im Tab Spieler / Bank auch einen Benutzernamen, mehrere durch Kommas getrennte Namen oder einen Namen pro Zeile eingeben und sie dedupliziert zu `data/usernames.txt` hinzufügen. Schaltfläche **ALLE Benutzernamen prüfen → ZIP**: prüft jeden Namen einzeln auf replay.pokemonshowdown.com und lädt alle öffentlichen Replays in eine einzige ZIP-Datei, Ziel wählbar; **Abbrechen bricht den Download ab**, keine ZIP wird erstellt, Fortschrittsbalken, begrenzte Parallelität, Deduplizierung, sofortiger Stopp bei 403/429, keine automatische Löschung, alles bleibt erhalten, bis du es selbst löschst; manueller Button **⚠ ALLE lokalen Replays löschen…** mit deutlicher Warnung vor unwiderruflicher Löschung und ausdrücklicher Bestätigung (Benutzernamen und ZIPs bleiben). Dazu: Spielerprofile, lokale Replay-Analyse, Ladders, Smogon-Nutzung, Paste-Analyse, Schadensrechner, Geschwindigkeitsstufen. Oberfläche in 8 Sprachen, Englisch Standard.

Oberfläche im Showdown-inspirierten Design (marineblauer Verlauf, differenzierte blaue/grüne/rote Schaltflächen, Raum-Tabs), 100 % eigenständig, keine geschützten Assets: inoffizielles Tool.

## Installation / Install

```bash
npm install --ignore-scripts
cp data/usernames.txt.example data/usernames.txt
python3 src/showdown_registry_app.py
```

Requirements: Python 3.10+ (Tkinter), Node.js 18+. Full documentation in English: [README.md](README.md). MIT license; third-party tools not included, see THIRD_PARTY.md. Unofficial fan-made tool.
Sammelwahl: standardmäßig **alle öffentlichen Räume in einem Lauf**, oder Raumliste im Tab Spieler / Bank aktualisieren und **einen bestimmten Raum** sammeln (`node src/collect_usernames.mjs --list-rooms`, dann `--room lobby`); ein bestimmter Raum bleibt präzise, Spieler öffentlicher Kämpfe werden nur im Alle-Räume-Modus abgetastet.

## Server und neue Werkzeuge

Serverauswahl: Main als Standard, aktive registrierte Side-Server aus der offiziellen Liste oder deine eigene benutzerdefinierte/nicht registrierte Adresse (`https://Host:Port`), nur lokal. Sammlung, Raumliste und Replay-Prüfung folgen deiner Wahl. Neue Werkzeuge: Replay Finder (Filter nach Spieler, Gegner, Format, Pokémon, Attacke, Sieger, Rating), Scout (offenbarte Teams und Winrate aus öffentlichen Replays), Team Vault (lokale Team-Sicherung) und Ladder Journal (lokale Ladder-Snapshots). Nur öffentliche Daten.

Die Serverliste aktualisiert sich automatisch: Prüfung beim Start und alle 15 Minuten gegen die offizielle öffentliche Liste, lokaler Cache (`data/server-list-cache.json`, nie veröffentlicht), neue/verschwundene Server werden übernommen, deine Auswahl bleibt erhalten.

```bash
node src/collect_usernames.mjs --list-servers
node src/collect_usernames.mjs --server dawn all
node src/collect_usernames.mjs --server https://your-server.example:8000 all
```

## ALLE Replays als HTML herunterladen

Die Schaltfläche zum automatischen Download prüft jeden Benutzernamen deiner Liste und lädt jedes öffentliche Replay als **eine HTML-Datei pro Kampf** herunter (`replays-html/*.html` in einer ZIP-Datei, plus `manifest.json` und `index.csv`). Duplikate werden per Replay-ID und identischem Inhalt (SHA-256) entfernt. CLI: `--file-format html` zu `--verify-all` hinzufügen.

## Battle analyzer

`python3 src/showdown_registry_core.py analyse-combat <replay-id>` — player level estimate, better-built team, strengths, weaknesses, improvements (revealed information only).

## Real-time battle analysis

Live public battle spectator (`battle-...`, read-only) with plain-language turn-by-turn explanation. CLI: `python3 src/showdown_registry_core.py temps-reel <replay-id>`.

## Battle formats: all of them, auto-updated, filterable

The **battle-format selector** lists **every official format** directly from
Showdown (`https://play.pokemonshowdown.com/data/formats.js`). The list is
**checked at every startup and re-checked every 15 minutes**, cached locally
in `data/format-list-cache.json` (never published), with added/removed
formats reflected while your choice is preserved. **Refresh format list**
forces an immediate check. Default is **all formats**; pick one (e.g.
`gen9ou — [Gen 9] OU`) and replay downloads (log or HTML ZIP) plus the
Replay Finder only fetch that format, using Showdown's native
`search.json?format=` filter. CLI: `--format gen9ou`, and
`python3 src/showdown_registry_core.py formats` prints the current list.

## Ein-Klick-Installer, persönliches Dashboard und Live-Turnier

Ein-Klick-Installer für Windows/Linux/macOS in den Releases (Doppelklick, ohne Admin, leere Liste; Python 3 + Node.js erforderlich). Der Tab **Mein Dashboard** erstellt dein persönliches Dashboard aus öffentlichen Replays: Bilanz, Rating pro Format, häufige Gegner, beste Pokémon, wiederkehrende Fehler. Der Tab **Live-Turnier** verfolgt mehrere öffentliche Kämpfe gleichzeitig, alarmiert bei verfolgten Spielern und fasst jeden Kampf automatisch zusammen.
