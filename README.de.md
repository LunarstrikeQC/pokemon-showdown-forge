# Pokemon Showdown Forge — Deutsch

> **Inoffizielles Fan-Tool** (früher Showdown Registry Toolkit). Nicht mit Pokémon, Nintendo, Game Freak, Smogon oder Pokémon Showdown verbunden. Pokémon und Pokémon Showdown sind Marken ihrer jeweiligen Eigentümer; keine geschützten Logos oder Assets enthalten.

Kostenloses Open-Source-Desktop-Toolkit für kompetitive Pokémon-Showdown-Spieler: Spieler, Meta und Replays in einem Fenster, standardmäßig nur mit **öffentlichen Daten**.

**Sprachen:** English (default) · [Français](README.fr.md) · [Español](README.es.md) · [Deutsch](README.de.md) · [Italiano](README.it.md) · [Português](README.pt.md) · [日本語](README.ja.md) · [中文](README.zh.md)

Oberfläche in 8 Sprachen (Englisch als Standard), Auswahl oben, Showdown-inspiriertes Thema zu 100 % selbst gemacht, keine geschützten Assets: unabhängiges inoffizielles Tool.

## Funktionen

- **Benutzernamen-Bank ab Werk leer**: keine Benutzernamen im Repository, `data/usernames.txt.example` ist leer, du baust deine eigene Liste. Sie bleibt auf deinem Rechner, wird von Git ignoriert und nie hochgeladen.
- **Benutzernamen-Sammler**: Gast nur zum Lesen, keine Chatnachrichten, zählt alle öffentlichen Räume auf (Haupt- + Nebenräume), nimmt Stichproben öffentlicher Kämpfe, dedupliziert und aktualisiert `data/usernames.txt`. Wahl: **alle öffentlichen Räume in einem Lauf** (Standard) oder **ein genauer Raum** nach Aktualisieren der Liste; ein genauer Raum bleibt genau.
- **Manuelle Eingabe**: ein Benutzername, mehrere kommagetrennt oder einer pro Zeile, dedupliziert nach normalisierter Showdown-ID hinzugefügt.
- **ALLE Benutzernamen prüfen → eine ZIP**: jeder Benutzername wird einzeln auf replay.pokemonshowdown.com geprüft, alle öffentlichen Replays in einer ZIP (`replays/*.log`, `manifest.json`, `index.csv`), Ziel frei wählbar; **Abbrechen bricht den Download ab**, keine ZIP wird erstellt. Fortschrittsbalken, Deduplizierung per Replay-ID.
- **ALLE Replays als HTML herunterladen**: eine HTML-Datei pro Kampf (`replays-html/*.html` + Manifest + Index), Duplikate per ID und identischem Inhalt (SHA-256) entfernt.
- **Profile, Scout, Replay-Finder**: gespielte Formate, häufige Gegner, durchschnittliches Rating, enthüllte Arten/Leads/Attacken/Items; Filter nach Spieler, Gegner, Format, Pokémon, Attacke, Sieger und Rating.
- **Lokale Analyse, Ladders, Smogon-Nutzung**: Arten, Attacken, Leads, Sieger; Top öffentlicher Ladders (Elo, GXE, Siege/Niederlagen); monatliche Nutzung mit lokalem Cache; lokales Ladder-Journal.
- **Team / Paste und Team-Tresor**: Export/Paste analysieren und Teams lokal sichern.
- **Schadensrechner und Geschwindigkeitsstufen**: offizielle `@smogon/calc`-Engine als npm-Abhängigkeit, nicht im Repo enthalten.
- **Kampf-Analysator**: Replay-ID/URL, Log, HTML oder Paste; geschätztes Niveau, besser gebautes Team (transparente Punktzahl), Stärken, Schwächen und konkrete Verbesserungen, nur aus enthüllten Informationen.
- **Echtzeitanalyse**: öffentlichen Live-Kampf verfolgen (nur lesender Zuschauer, kein Konto), klare Zusammenfassung pro Zug, wer führt, geschätzte Wahrscheinlichkeit, K.O.s, KP, Hazards, Boosts, Schlüsselmomente; jedes Replay Zug für Zug wiederholbar.
- **Mein Dashboard**: Bilanz, Winrate, Rating pro Format, häufige Gegner, beste Pokémon, wiederkehrende Fehler und Coaching. Optionale Verbindung zu deinem Showdown-Konto in der App: Passwort wird nie gespeichert, Sitzung nur im Speicher, sammelt Elo pro Format, Konto-Teams und deine öffentlichen **und privaten** Replays.
- **Live-Turnier**: mehrere öffentliche Kämpfe gleichzeitig, Alarm wenn ein verfolgter Spieler kämpft, automatische Zusammenfassung am Ende jedes Kampfes.
- **Unabhängige Tools**: freie Tools (damage-calc, poke-env, pkmn-Tools, pokepaste…) aus ihren eigenen Repositories herunterladen, nie automatisch gestartet, oder offizielle Seite öffnen; Lizenzen werden angezeigt.

## Eingebaute Regeln (Fair Play)

- Standardmäßig nur öffentliche Daten; private Replays nur von deinem eigenen, von dir verbundenen Konto. Keine Umgehungen.
- Begrenzt und höflich: begrenzte Parallelität, Anfrage-Obergrenze, Deduplizierung, Wiederverwendung lokaler Logs und **sofortiger Stopp bei HTTP 403/429**.
- Kein automatisches Löschen: Replays und ZIPs bleiben, bis du sie selbst löschst. Manueller Knopf **⚠ ALLE lokalen Replays löschen…** mit sehr klarer irreversibler Warnung und ausdrücklicher Bestätigung (Benutzernamen und ZIPs bleiben).

## Server und Formate, automatisch aktualisiert

Serverauswahl: **Main** als Standard, registrierte Side-Server oder deine eigene benutzerdefinierte/nicht registrierte Adresse (`https://Host:Port`, nur lokal, nie veröffentlicht). Die offizielle Liste aktiver Server wird **beim Start und alle 15 Minuten geprüft**, lokaler Cache nie veröffentlicht, Auswahl bleibt erhalten, Knopf für sofortige Prüfung. Gleiches für **alle offiziellen Kampfformate**: Liste beim Start und alle 15 Minuten geprüft, Filter für Replay-Downloads und Replay-Finder (Standard: alle Formate).

## Installation

**Native Installer:** Windows `Pokemon-Showdown-Forge-Setup.exe`, macOS `Pokemon-Showdown-Forge-macOS-arm64.zip`/`-x64.zip` (.app in Programme ziehen), Linux `pokemon-showdown-forge_1.0.0_amd64.deb`, Handy-PWA (Chrome > App installieren / Safari > Zum Home-Bildschirm). Alles eingebettet, nichts weiter zu laden.

**Portable Edition (empfohlen): nichts zu installieren.** Portable ZIP für dein System aus den GitHub Releases laden, entpacken, Starter doppelklicken. Python mit Tkinter, Node.js und die Damage-Calc-Abhängigkeit sind **eingebettet**. Deine Liste startet leer.

Aus dem Quellcode (Python 3.10+ mit Tkinter, Node.js 18+):

```bash
git clone https://github.com/LunarstrikeQC/showdown-registry-toolkit.git
cd showdown-registry-toolkit
npm install --ignore-scripts
cp data/usernames.txt.example data/usernames.txt
python3 src/showdown_registry_app.py
```

Oder Ein-Klick-Installer für Windows/Linux/macOS aus den GitHub Releases (oder `python3 installers/build_installers.py`): Doppelklick, Installation nur für deinen Benutzer ohne Admin, Desktop-/Menü-Starter, leere Liste zum Start.

## Kommandozeile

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

`REGISTRE_BASE` wählt, wo deine lokalen Daten liegen (Standard `./data`).

## Repository-Aufbau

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

## Lizenzen und Zugehörigkeit

MIT für den Code dieses Repositorys. Drittanbieter-Tools sind nicht enthalten; siehe `THIRD_PARTY.md` (meist MIT, AGPL für Showdown-Client und Showdex, außerhalb des Repos). `@smogon/calc` ist eine npm-Abhängigkeit.

Pokémon und Pokémon Showdown sind Marken ihrer jeweiligen Eigentümer. Unabhängiges inoffizielles Drittanbieter-Tool, nicht mit Nintendo, Game Freak, Smogon oder Pokémon Showdown verbunden.

## Android & iOS (PWA)

`mobile/` ist eine installierbare Telefon-App: Android Chrome → Installieren; iOS Safari → Teilen → Zum Home-Bildschirm. Server/Formate beim Start und alle 15 Minuten aktualisiert, leere Namensliste auf dem Telefon, öffentliche Replays, Analyse, Dashboard und Turnier live, in 8 Sprachen. Siehe `mobile/README.md`.

## Meta / Bo3 / MultiCalc

Eigene Neuimplementierungen der Prioritätsfunktionen der wichtigsten Showdown-Tools (kein kopierter Code): Meta-Explorer (Trends, Archetypen, Leads, Checks), Bo3-Journal (Sets, Lead-Paare, Winrate, Notizen, Matchup-Planer), MultiCalc (Massenschaden), visuelle Team-Seiten (HTML), nutzungsgewichteter Team-Generator, Import öffentlicher Turnierteams, Wahrscheinlichkeiten/Hax. Neuer Tab, 8 Sprachen. CLI: `meta`, `bo3`, `multicalc`, `generate`, `probabilites`.
