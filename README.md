# Pokemon Showdown Forge

> **Unofficial fan-made tool** (formerly Showdown Registry Toolkit). Not affiliated with Pokémon, Nintendo, Game Freak, Smogon, or Pokémon Showdown. Pokémon and Pokémon Showdown are trademarks of their respective owners; no protected logos or assets are bundled.

[![CI](https://github.com/LunarstrikeQC/pokemon-showdown-forge/actions/workflows/ci.yml/badge.svg)](https://github.com/LunarstrikeQC/pokemon-showdown-forge/actions/workflows/ci.yml) [![License: MIT](https://img.shields.io/badge/License-MIT-blue.svg)](LICENSE) [![Latest release](https://img.shields.io/github/v/release/LunarstrikeQC/pokemon-showdown-forge)](https://github.com/LunarstrikeQC/pokemon-showdown-forge/releases)

A free, open-source desktop toolkit for competitive Pokémon Showdown players.
One window to know the players, the meta, and your replays — using **public
data only**. No account, no private replays, no bypassing anything.

**Languages / Langues:** English (default) · [Français](README.fr.md) · [Español](README.es.md) · [Deutsch](README.de.md) · [Italiano](README.it.md) · [Português](README.pt.md) · [日本語](README.ja.md) · [中文](README.zh.md)

The desktop interface ships in the same 8 languages (EN default, FR, ES, DE, IT, PT, JA, ZH) with a language selector in the top bar.

The interface wears a Showdown-inspired theme (navy gradient banner, blue/green/red differentiated buttons, room-style tabs), 100% home-made with no protected assets: an unofficial fan tool.

## 🏠 Your own temporary server, in one click

The feature players ask for first: open the **Server** tab, click
**“Open my server”**, and you host your own temporary Showdown server
on your machine — for friends, a league night, or testing formats.

- **No router port, no home IP shown to guests**, no central hosting:
  the server listens locally and guests reach it only through *your
  own* outbound tunnel (ngrok / Tailscale / custom), or not at all.
- **Invite code** for friends (chat + battles); without it, guests are
  read-only. The host code is yours alone. **Auto-stop** after the
  duration you choose, clean stop, no orphan process.
- The MIT `smogon/pokemon-showdown` server is downloaded from upstream
  on first click only, with your explicit consent — never bundled.
  Honest limits and details: [`TEMP_SERVER.md`](TEMP_SERVER.md).

New here? The first-launch guide (5 simple screens, skippable, shown
once) walks you through language, server, **your temporary server**,
your first username and your first download.

## Screenshots

![Animated tour: first-launch guide, then the Players / Bank and Local replays tabs](assets/demo.svg)

![First launch: a five-screen guided setup (language, server, your temporary server, first username, first download), shown once and skippable](assets/screenshot-wizard-language.svg)

![Players / Bank tab: username profile, Replay Finder, public-room collector and manual username entry, with an empty list](assets/screenshot-players-bank.svg)

![Local replays tab: analyse local replays, or verify every username and download all their public replays into one ZIP](assets/screenshot-local-replays.svg)

![Damage Calc / Speed tab: damage calculation powered by @smogon/calc, plus speed tiers](assets/screenshot-damage-calc.svg)

Screenshots use neutral example data (`ExamplePlayer`) and an empty
username list — the toolkit ships with no usernames.

## What it does

- **Randbats Overlay (Chrome/Firefox companion)** — `extension/` adds an in-battle panel: possible Random Battle sets, stats, weaknesses/type chart, damage estimate, optional auto `/timer` and auto `/weak`, 8 languages, main + side (`*.psim.us`) + custom servers (optional host permission). Home-made, unofficial, no protected assets.

- **Username bank (ships empty)** — this repository contains **no usernames**.
  `data/usernames.txt.example` is an empty list; you build your own. Your list
  stays on your machine, is git-ignored, and is never uploaded anywhere.
- **Username collector plugin** — `src/collect_usernames.mjs` connects as a
  guest (read-only, sends no chat messages), enumerates every public room
  (main + side rooms), reads the connected usernames, samples public battles,
  deduplicates everything, and writes/updates your `data/usernames.txt`.
  Run it whenever you want to grow your list; each run only adds new names.
  **Your choice:** collect **all public rooms in one run** (the default), or
  refresh the public-room list in the Players / Bank tab and collect **one
  precise room** instead. A precise room stays precise — public-battle
  players are only sampled in all-rooms mode.
- **Manual username entry** — in the Players / Bank tab, type or paste one
  username, several comma-separated usernames, or one username per line, then
  click **Add to usernames.txt (deduplicated)**. Existing names are kept and
  duplicates are ignored using Showdown's normalized username ID.
- **Verify ALL usernames → one ZIP** — one button checks every username in
  your list, one by one, on <https://replay.pokemonshowdown.com/>, and
  downloads **all of their public replays** into a **single ZIP file**
  containing `replays/*.log`, a `manifest.json` (counts, per-replay metadata)
  and an `index.csv`. You pick the destination in a save dialog; if you
  **cancel, the download is cancelled** — nothing is downloaded and no ZIP
  is created. The suggested file name is `replays-showdown-YYYY-MM-DD.zip`. A progress bar follows the run
  (usernames checked / total, unique replays found).
  Example: a list of a few thousand usernames produces one ZIP with all
  of their public replays, deduplicated by replay ID.
- **Downloaded tools / independent tools** — download free/open-source
  neighbour tools (damage-calc, poke-env, pkmn tools, pokepaste…) from their
  own repositories into a local folder (never auto-run), or connect/open
  their official online page. Button labels are translated in all 8 languages.
- **Player profiles** — public replays of any username: formats played,
  frequent opponents, average replay rating, latest public replays.
- **Local replay analysis** — point it at replay `.log` files you downloaded
  and get species, moves, leads, winners and formats, aggregated — handy to
  study strategies: what to do, and what not to do.
- **Ladders** — top of any public ladder (Elo, GXE, wins/losses).
- **Smogon usage stats** — monthly chaos usage: top Pokémon, moves, items,
  with a local cache so you never hammer the source.
- **Team paste analysis** — not just a re-display of your team: a plain-
  language verdict with what works, what works less, the structural
  flaws (cumulative type weaknesses, defensive holes, speed, hazards
  set/removal, recovery, pivots, poorly covered threats, synergies) and
  prioritized concrete suggestions, then the details. The format is
  **auto-detected** — Pokémon Champions BSS Reg M-D (SP 66/32, level 50,
  Mega formes, format-legal items, pick-3) or classic Gen 9 (EVs) — and
  can be forced with a clear Champions / non-Champions selector; the
  format used is shown at the top of the result.
- **Team generator** — one click for a random legal team in **any
  teambuilding format of the main server** (searchable selector grouped
  by section; random-team formats are labelled as such), or impose
  criteria: archetype (balance, offense, stall, rain, sun, sand),
  Pokémon to include or exclude, excluded types, Mega
  required/forbidden. Every set in the pool was validated against
  every format with the official upstream team validator, and each
  generated team is self-checked before display — no more illegal
  teams (the Gen 9 OU Alakazam/Volcarona/Scald bug is covered by
  tests). Scored by the same analyzer, copyable paste. Same button in
  the desktop app and the PWA (Équipe/Team tab).
- **Replay team extraction** — upload a replay HTML (or paste a replay
  URL), pick p1/p2/both, complete the unknown fields Pokémon by
  Pokémon (role/style guided, every completed field marked
  *inferred* vs *known from the log* — a replay does not contain full
  sets, except open team sheets), export as TXT after confirming the
  save location.
- **Damage calculator** — complete, powered by the official
  `@smogon/calc` engine (npm dependency, not vendored here): abilities
  on both sides (**Guts included**), items, natures, levels, status,
  Terastallization, EVs/IVs/boosts, current HP %, critical hits, weather,
  terrains, screens, doubles/spread and multi-hit moves. The default
  example is a burned Guts Conkeldurr, so the ability is visibly applied.
- **Speed tiers** — fastest base speeds from a local Pokémon Showdown
  pokedex checkout, if you provide one.
- **Tool inventory** — list third-party tools you keep locally, with their
  license files, so attribution stays honest.

## Rules built in (fair play)

- **Public data only**: public replays, public ladders, public usage stats,
  public rooms. Private replays are filtered out; no account access, no
  login, no bypassing.
- **Bounded and polite**: limited concurrency (8 workers by default), a
  global request-rate cap (6 requests/second by default), deduplication by
  replay ID, reuse of already-downloaded local logs, and an **immediate stop
  on HTTP 403/429** (rate limiting). Caps are configurable but always finite.
- **No usernames bundled**: the shipped list is empty, your list and your
  replays live in git-ignored `data/`, and ZIP exports are git-ignored too.
- **Your files stay yours**: nothing is automatically deleted. Locally
  stored replay logs and ZIP exports are kept until you delete them yourself.
  A **⚠ Purge ALL local replays…** button is available if you want to clear
  them manually; it shows a clear irreversible-deletion warning and asks for
  explicit confirmation first (usernames and saved ZIPs are not deleted).

## Honest limits & local-first privacy

- **Local first**: no account, no telemetry, username list ships
  **empty** and never leaves your machine. What leaves, when, and to
  whom is tabled in [`SECURITY.md`](SECURITY.md).
- **Public data only** by default; bounded, polite requests with an
  immediate stop on HTTP 403/429. Nothing is auto-deleted.
- **Compatibility**: Showdown export/pokepaste, packed teams,
  teambuilder backup JSON, replay HTML/JSON/log — see
  [`COMPATIBILITY.md`](COMPATIBILITY.md). No cartridge rental codes,
  no game save files, no closed proprietary formats.
- The phone PWA cannot host the temporary server (browser limit);
  hosting needs the desktop app. Builds are unsigned (your OS may warn
  on first launch). Development is occasional and feedback-driven —
  see [`ROADMAP.md`](ROADMAP.md) and the issue templates.

## Installation

**Native installers (simplest):** download ONE file for your system from
GitHub Releases and double-click it - nothing else to download, Python,
Tkinter and Node.js are embedded:

- **Windows:** `Pokemon-Showdown-Forge-Setup.exe` - per-user install (no admin), Desktop + Start Menu
  launchers, your username list is preserved.
- **macOS:** `Pokemon-Showdown-Forge-macOS-arm64.zip` (Apple Silicon) or
  `-x64.zip` (Intel) - drag **Pokemon Showdown Forge.app** into Applications;
  first launch right-click > Open (unsigned build).
- **Linux:** `pokemon-showdown-forge_1.3.0_amd64.deb` - double-click or
  `sudo apt install ./pokemon-showdown-forge_1.3.0_amd64.deb`, then launch
  **Pokemon Showdown Forge** from your menu (or `pokemon-showdown-forge`; the old `showdown-toolkit` command still works).
- **Phone:** open the PWA link below - Android Chrome > Install app,
  iOS Safari > Share > Add to Home Screen. No store build yet.

**Portable edition (recommended): nothing to install.** Download the portable ZIP for your OS from GitHub Releases, unzip it, and double-click the launcher (`Pokemon Showdown Forge.bat` / `.sh` / `.command`). Python with Tkinter, Node.js and the damage-calc dependency are **embedded** in the package. Your username list starts empty. Upgrading from Showdown Registry Toolkit? Installed editions keep their existing install folder, so your username list and settings are preserved; for the portable edition, copy your old `data/usernames.txt` into the new folder's `data/`.

Developers can still run from source (Python 3.10+ with Tkinter, Node.js 18+):

```bash
git clone https://github.com/LunarstrikeQC/pokemon-showdown-forge.git
cd pokemon-showdown-forge
npm install --ignore-scripts   # installs @smogon/calc (damage calc only)
cp data/usernames.txt.example data/usernames.txt   # your empty list
python3 src/showdown_registry_app.py               # desktop interface
```

Linux is the reference platform; the code is plain Python + Node and should
run anywhere Tkinter is available.

## Usage

On first launch, a short guided setup walks you through language,
server, your own temporary server, your first username and your
first download — five simple
screens, skippable at any time, shown only once. Your language and
server choices are remembered (`data/settings.json`, local only).

Desktop interface: short whole-word tabs — Players, Dashboard, Live,
Replays, Ladder, Team, Battle, Calc, Meta, Server, More — controls
always above a bounded result area, readable summary first with JSON
details below. The update check is in the top bar; deep analysis is in
Replays (and Meta); team sharing is in Team; probabilities are in
Battle. The **"Vérifier TOUS les pseudos → ZIP"** button (Verify ALL
usernames → ZIP) is in the Replays tab.

Command line:

```bash
# 1. Build your username list from public rooms (guest, read-only)
node src/collect_usernames.mjs all
#    -> ALL public rooms (main + side rooms) in one run, writes/updates
#       data/usernames.txt (union, deduplicated)
node src/collect_usernames.mjs --list-rooms
#    -> list the public rooms you can choose from (ids, titles, counts)
node src/collect_usernames.mjs --room lobby
#    -> one precise room only (several: --rooms lobby,tournaments)

# 2. Verify every username and download all their public replays into one ZIP
python3 src/ps_replay_downloader.py --verify-all \
  --users-file data/usernames.txt --out data/replays --zip-out ~/replays.zip
#    ZIP destination: --zip-out PATH (required; without it nothing downloads)
#    Options: --per-user 0 (all, default in verify-all), --global-cap 20000,
#             --workers 8, --rate 6.0, --max-users N

# 3. Explore
python3 src/showdown_registry_core.py profil "Some Username"
python3 src/showdown_registry_core.py ladder gen9ou
python3 src/showdown_registry_core.py usage 2026-11:gen9ou
python3 src/showdown_registry_core.py replays
python3 src/showdown_registry_core.py banque
```

Set `REGISTRE_BASE` to choose where your local data lives (default `./data`).

## Repository layout

```
src/showdown_registry_app.py    desktop interface (Tkinter)
src/showdown_registry_core.py   profiles, ladders, usage, replay analysis
src/ps_replay_downloader.py     replay search/download, verify-all → ZIP
src/collect_usernames.mjs       public-room username collector → usernames.txt
src/calc-bridge.mjs             bridge to @smogon/calc
src/translations.py             interface strings, 8 languages (EN default)
data/usernames.txt.example      empty list — build your own
THIRD_PARTY.md                  third-party projects and their licenses
```

## Dependencies

Pokemon Showdown Forge has exactly one runtime dependency:

- [**@smogon/calc**](https://www.npmjs.com/package/@smogon/calc)
  (`^0.12.0`, MIT) — the damage calculator engine from
  [smogon/damage-calc](https://github.com/smogon/damage-calc), installed
  via npm and pinned in `package-lock.json`. Its code is **not** copied or
  vendored into this repository; the desktop packages embed the installed
  dependency so end users have nothing extra to install.

Everything else named in `THIRD_PARTY.md` is an optional neighbour project,
not a dependency of Pokemon Showdown Forge.

## Licenses

MIT for the code in this repository (see `LICENSE`). Third-party tools are
**not** included; see `THIRD_PARTY.md` for the projects Pokemon Showdown Forge can sit
next to and their licenses (MIT for most, AGPL for the Showdown client and
Showdex — those stay out of this repository). `@smogon/calc` is an npm
dependency, not vendored code.

Pokémon and Pokémon Showdown are trademarks of their respective owners. This
is an unofficial fan-made tool, not affiliated with Nintendo, Game Freak,
Smogon, or Pokémon Showdown.

## Servers: main, registered side servers, and custom servers

The server selector at the top of the interface defaults to **main**. The
registered side-server list **updates itself automatically**: checked at
startup and re-checked every 15 minutes against the official public server
list, cached locally in `data/server-list-cache.json` (never published),
with newly appeared/disappeared servers reflected in the selector while
your current choice is preserved. **Refresh server list** forces an
immediate check. Pick one — username collection,
room listing, and replay verification all follow your choice. You can also
type your own **custom/unregistered server address** (`https://host:port`,
`host:port`, or a `ws://`/`wss://` URL); it is used locally only and never
published. Registered side-server replays are filtered by their server prefix
in the central public replay archive; unregistered servers can point
`--replay-base` at their own replay host if they expose one.

```bash
node src/collect_usernames.mjs --list-servers
node src/collect_usernames.mjs --server dawn --list-rooms
node src/collect_usernames.mjs --server dawn all
node src/collect_usernames.mjs --server https://your-server.example:8000 all
python3 src/ps_replay_downloader.py --verify-all --server dawn --users-file data/usernames.txt
```

## Replay Finder, Scout, Team Vault, Ladder Journal

Built from what competitive players keep asking for and what the native tools
don't provide: **Replay Finder** filters public replays by player, opponent,
format, Pokémon, move, winner and rating (indexing public logs locally);
**Scout** aggregates a player's revealed species, leads, moves, items and
winrate from public replays; **Team Vault** backs up and organizes your
teams locally so a cleared browser never loses them; **Ladder Journal**
snapshots ladders locally over time. Everything stays public-data-only,
bounded, and on your machine.

## Download ALL replays as HTML

The **⬇ Automatically download ALL replays of ALL usernames (HTML per battle, deduplicated) → ZIP** button checks every username in your list and downloads every public replay as **one HTML file per battle** (`replays-html/*.html` in a single ZIP, plus `manifest.json` and `index.csv`). Duplicates are eliminated by replay ID (the same battle seen through both players is kept once) and by identical content (SHA-256). CLI: add `--file-format html` to the `--verify-all` command.

## Battle analyzer

The **Battle analyzer** tab takes a public replay ID/URL, a raw battle log, a replay HTML file, or a team paste. It estimates each player's level (replay rating when known, otherwise performance in that battle), scores which team is better built from revealed information (roles covered, offensive type coverage, move diversity), and lists strengths, weaknesses and concrete improvements per side. CLI: `python3 src/showdown_registry_core.py analyse-combat <replay-id>` or pipe a log/paste on stdin. One battle never proves a player's real level.

## Real-time battle analysis (plain language)

Not just a downloader: the Battle analyzer tab also follows a **live public battle** (`battle-...` room, read-only guest spectator, no account) and explains every turn in plain language for the average user — who is ahead, estimated win probability (heuristic), K.O.s, active Pokémon HP, hazards, boosts to watch, and key moments. Any replay can also be replayed turn by turn the same way. CLI: `python3 src/showdown_registry_core.py temps-reel <replay-id>`.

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

## One-click installers (Windows / Linux / macOS)

No command line needed: download the installer ZIP for your OS from the
GitHub Releases page (or build them with
`python3 installers/build_installers.py`), unzip, and double-click the
installer — `install-windows.bat`, `install-linux.sh`, or
`install-macos.command`. It installs the app for your user only (no admin
rights), creates a Desktop/menu launcher, and starts with an **empty**
username list. The portable edition embeds Python (with Tkinter) and Node.js: nothing to install. Release
packages are currently built locally with the scripts in `installers/`
(a GitHub Actions release workflow is planned but not active yet).

## My dashboard (personal coach)

The **My dashboard** tab builds your personal dashboard from your public
replays: win/loss record and winrate, replay rating by format, frequent
opponents, your best-performing revealed Pokémon, recurring mistakes
(missed moves, K.O. balance, over-switching, missing hazards/setup, team
build score) and concrete coaching points. CLI:
`python3 src/showdown_registry_core.py dashboard <username>`.

## Live tournament mode

The **Live tournament** tab follows **several public battles at once**
(read-only guest spectator, no account): enter followed players
(comma-separated) and you get an **alert when a followed player enters a
public battle**, a plain-language view of every followed battle, and an
**automatic summary at the end of each battle**. Freed slots refill with
new public battles automatically. CLI:
`node src/tournament_live.mjs --followed "Player1,Player2" --max-battles 6`.

## Android & iOS (PWA)

`mobile/` is an installable phone web app, published with GitHub Pages
from the `docs/` copy at
<https://lunarstrikeqc.github.io/pokemon-showdown-forge/>:
Android Chrome → Install app; iOS Safari → Share → Add to Home Screen. Servers/formats auto-refresh at startup and every 15 minutes, empty username bank on the phone, public Replay Finder (honouring the chosen server), battle analyzer, public dashboard and tournament live, in 8 languages. Mobile replay download is honestly bounded (100 usernames / 20 replays each / 200 total, one grouped HTML file — the desktop app makes a ZIP per battle). A private replay pasted by link is fetched directly only: never through a CORS relay, never cached. See `mobile/README.md` for hosting and honest iOS/CORS limits.

## Meta / Bo3 / MultiCalc

House-made reimplementations of the priority features of the main Showdown tools (no copied code; Showdex AGPL and Pikalytics proprietary are respected): **meta explorer** (usage trends, top movers, archetype pairs, leads, checks/counters), **Bo3 journal** (sets, lead pairs, winrate, notes, matchup planner), **MultiCalc** (mass damage via @smogon/calc MIT, speed benchmarks), **visual team share pages** (HTML, multi-team), **usage-weighted team generator**, **tournament team import** from public pages, and **probabilities/hax** assessment. New **Meta / Bo3 / MultiCalc** tab, 8 languages. CLI: `python3 src/showdown_registry_core.py meta 2026-11:gen9ou:2026-10`, `bo3 <username>`, `multicalc "Pikachu|Thunderbolt|Charizard,Garchomp"`, `generate 2026-11:gen9ou`, `probabilites <replay-id>`. The companion extension also enriches battle tooltips (weaknesses) with Smogon/Damage Calc links.

## Development

Development is occasional and feedback-driven (see `DEVELOPMENT.md` and
`CONTRIBUTING.md`). Before any sync or release:

```bash
python3 -m unittest discover -s tests -v   # offline tests (103)
node --test tests/test_extension_offline.mjs  # extension logic (8)
python3 tools/privacy_audit.py             # must print CLEAN
```

The privacy audit scans for e-mail addresses, local home paths, private
IPs, token-shaped strings, a non-empty bundled username list, and drift
between `mobile/` and its GitHub Pages copy `docs/`. See `SECURITY.md`
for the data-handling rules.
