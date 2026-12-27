# Changelog

## Unreleased
- **4 moves mandatory on every generated Pokemon** (27 Dec 2026).
  The set builder capped movepools at 3 moves, so most generated
  sets were incomplete. Pool rebuilt with exactly 4 legal moves per
  set (incomplete sets excluded), runtime self-validation rejects
  any team with a set != 4 moves, and replay completion fills to 4
  from other legal sets of the species. Only exception:
  [Gen 9] Metronome Battle, whose validator imposes exactly
  1 move (Metronome). BH/Hackmons EV totals 508/510 also fixed
  (+1 EV), restoring 293/294 oracle-proven formats.

## 1.3.0 — 2026-12-27
- **Team generator rebuilt — every main-server format, legality proven**
  (27 Dec 2026, after a generated Gen 9 OU team was rejected by
  Showdown: Alakazam does not exist in Gen 9, Volcarona is Uber,
  Toxapex Scald cannot transfer). Root cause: hand-curated pool with
  wrong format flags and no validation. Now `tools/build_format_data.mjs`
  builds the embedded data from the official upstream server (MIT):
  all 346 main formats, a viable-set pool (official random/factory
  sets + curated), and a legality matrix — every set validated against
  every format with the real upstream `TeamValidator`. 293/294
  teambuilding formats proven by oracle-validated generated teams
  (only [Gen 9] Inheritance excluded: the upstream validator itself
  throws on it; reason shown in the selector), 52 random-team formats
  labelled. Generated teams are self-checked (clauses, size, level,
  Champions SP) before display. Coverage report:
  `tools/format-coverage-report.md`.
- **Replay team extraction + guided completion** (`src/replay-teams.mjs`):
  upload a replay HTML or URL, pick p1/p2/both, known fields (proven
  by the log) vs inferred completion per Pokémon (role/style), TXT
  export after save-location confirmation, chat never exported.
- **Local team base** (`src/team_base.py`, private data, never
  published): structured storage, deduplication, pre-entry legality +
  analyzer verdict, search/export, documented JSONL dataset export.
  Ingestion from already-downloaded replays runs as a separate
  low-priority bounded process (`tools/ingerer_replays_base.py`),
  disk-only, never slowing the replay downloaders.

## 1.2.0 — 2026-12-27
- **Audit bugs fixed** (27 Dec 2026, full audit in the project notes):
  the home-grown Showdown **password field is gone** — quick-connect now
  opens the chosen server's official page and the password is typed
  there only (account dashboard helper removed); **scout credits
  moves/items/abilities to the scouted player's side only**; local data
  folder is stable (`data/` next to `src/` or `$REGISTRE_BASE`, never
  cwd-relative) and shown in the UI; Tools buttons open paths on
  Windows/macOS/Linux with a plain message when missing; Calc labels
  are translated (8 languages); the **chosen server is honored by live
  spectator and tournament mode** (shared resolver), while profile /
  scout / finder / dashboard state clearly that they read the official
  main-server replay archive; the 500-file analysis caps are **visible
  and adjustable**, deep analysis is recursive; the team vault never
  overwrites silently (confirmation + timestamped backup, sanitized
  name collisions surfaced); duplicate Meta-tab buttons removed (one
  function, one place); single version source (`src/version.py`,
  package.json kept in sync by test), no stale User-Agents, no
  hard-coded generation date.
- **Team analyzer understands Pokémon Champions BSS Reg M-D** (defects
  found 27 Dec 2026: Champions SP read as EVs so speeds were wrong,
  Mega Golisopod analyzed as base Bug/Water with Emergency Exit instead
  of Bug/Steel Tough Claws, Heavy-Duty Boots suggested although they do
  not exist in Champions, Ancient Power called a setup move). Now: SP
  formula (66 total, 32/stat, level 50), Mega formes from the held
  stone, format-legal item pool with warnings, Item/Species Clause,
  pick-3 reminder, random-boost moves no longer counted as setup.
  **Auto-detection** of Champions vs classic Gen 9 (SP bounds, level 50,
  Mega stones, Tera, illegal items) plus a manual Champions /
  non-Champions selector; the format used is printed first.
- **Team generator** (`src/team-generator.mjs`): one-click random legal
  team or imposed criteria — format (Champions BSS Reg M-D / Gen 9 OU),
  archetype (balance, offense, stall, rain, sun, sand), include/exclude
  Pokémon, excluded types, Mega required/forbidden. Curated coherent
  sets, role-guided assembly, scored by the analyzer, legality checks
  and copyable paste. Same **“Générer une team”** button in the desktop
  app and the PWA (new Équipe/Team tab with the analyzer + selector);
  `docs/team-forge.js`/`mobile/team-forge.js` are generated from the
  same sources by `tools/build_team_forge_web.py`.
- **Privacy**: personal server domain removed from the public extension
  manifests (custom servers use the generic optional host permission);
  privacy audit CLEAN.
- **Usage stats month** is now the latest complete month computed at
  runtime instead of a hard-coded `2026-11`.
- Temporary server re-proven end-to-end on 2026-12-27 against the real
  downloaded upstream server: two invite-confirmed players, a real
  6-turn Random Battle played to a forfeit/win, read-only guest, host
  name reserved, `/eval` blocked, clean stop (no orphan process,
  runtime removed). Public tunnel connection still not claimed — see
  `TEMP_SERVER.md`.

## 1.1.0 — 2026-12-26
- **Reference-tool plan (approved 26 Dec 2026)**: the temporary server
  is now the front door — hero section in the English and French
  READMEs, a bilingual card on the GitHub Pages/PWA page (with the
  honest "a phone cannot host it" limit), and a dedicated
  "Your own temporary server" screen in the 5-screen first-launch
  guide (8 languages) opening the Server tab. Trust: CI/license/
  release badges, `SECURITY.md` local-first table (what leaves your
  machine, when, to whom), honest-limits sections in both READMEs.
  Compatibility (`COMPATIBILITY.md`): packed teams and teambuilder
  backup JSON import/export, replay HTML/JSON/log extraction,
  Dynamax/Gigantamax paste fields, old and new packed Tera slots —
  `team_tools.py` CLI `unpack` / `import-any` / `export-json` /
  `replay-log`, with tests. Public bilingual `ROADMAP.md`, a
  "Retour utilisateur / User feedback" issue template, and a
  documented frequent-release process in `DEVELOPMENT.md` (CI status
  corrected: active on Windows/macOS/Linux). 103 Python + 8 Node
  offline tests, privacy audit CLEAN.
- **Complete damage calculator + explained team analysis** (defects
  reported 26 Dec 2026: the calc had no way to set the Guts ability,
  and team analysis only returned the team): `calc-bridge.mjs` now
  takes full JSON options (abilities both sides, items, status,
  weather, terrains, screens, Tera, boosts, crits, doubles/spread,
  multi-hit, current HP %, Supreme Overlord allies, generations 1-9)
  with clear French errors instead of silent defaults; the desktop
  Calc tab exposes every field with a burned-Guts default example.
  New `src/team-analysis.mjs`: verdict first, then what works / what
  works less / flaws / prioritized suggestions (cumulative type
  weaknesses, defensive holes, speed, hazards, recovery, pivots,
  poorly covered OU threats, synergies), details after. 17 new exact
  tests against the @smogon/calc reference (burned Guts 57-67 vs
  22-27 without Guts, Reflect/crit, weather, terrain, Tera, doubles,
  Multiscale, boosts) and three real teams incl. a deliberately
  holed one; 98 Python + 8 Node offline tests.
- **Corrections after the 26 Dec 2026 comparative test** (interface must
  stay simple, sober, easy to find): private PWA replays are never sent
  to a CORS relay nor cached; username search/bank status read
  `data/usernames.txt` (and `REGISTRE_BASE` is honoured by the team
  vault); GitHub Pages URL fixed after the rename and `mobile/`/`docs/`
  resynced (privacy audit CLEAN); short whole-word tabs, controls always
  above a bounded result area, readable summary before JSON details,
  update check in the top bar, deep analysis in Replays, team sharing
  in Team, probabilities in Battle, labelled Calc fields; calc immunity
  is a clean 0 and invalid species/move is a clear error; meta leads are
  labelled estimates when chaos has no Leads field, archetype weights
  normalized, generated pastes carry EVs/nature; extension shows its
  damage estimate, accepts Flabébé/Nidoran♀, persists randbats sets
  offline, wires optional host permission, and matches the Protocole X
  client domain; PWA honours the chosen server and documents its
  bounded grouped download; unknown CLI commands exit 2 with usage;
  README asset names/workers/rate/test counts aligned honestly
  (81 Python + 8 Node offline tests).
- **Temporary self-hosted server** ("Mon serveur temporaire" tab,
  "Ouvrir mon serveur"): the MIT `smogon/pokemon-showdown` server is
  downloaded from upstream only on first click with explicit consent
  (never vendored, attribution kept, AGPL client never embedded —
  guests get an original minimal connection page). Disposable
  sandboxed runtime, locked config (no backdoor/console/REPL),
  127.0.0.1 only, no router port/UPnP/central relay; public access
  only via the host's own outbound tunnel (ngrok/Tailscale/custom;
  Cloudflare Quick Tunnels test/dev only, explicit acknowledgement,
  never default). Guests without the invite code are read-only;
  host moderation, rate limits, auto-stop, clean stop with no orphan.
  See `TEMP_SERVER.md` for the honest limits.
- **Deep replay analysis is now in the GUI**: Meta tab button
  "Analyse profonde des replays locaux" with a replay-folder field,
  wired to `analyse_profonde_interface` over local logs.
- Adoption: README screenshots + animated tour from the real interface
  (neutral example data, empty list); first-launch guided setup
  (language, server, first username, first download — 8 languages,
  skippable, shown once, choices saved to local `data/settings.json`);
  GitHub Pages PWA documented for the `docs/` copy (Deploy from a
  branch, `main` + `/docs`), verified by a real local load of `docs/`.
  Also fixed: the "all battle formats" label now follows the interface
  language instead of staying in the previous one.
- **Renamed to Pokemon Showdown Forge** (formerly Showdown Registry
  Toolkit). Unofficial fan-made tool, not affiliated with Pokémon,
  Nintendo, Game Freak, Smogon, or Pokémon Showdown; no protected
  logos/assets. Future installer/portable/PWA/extension artifacts carry
  the new name. Compatibility kept on purpose: existing install
  folders, `data/usernames.txt` and settings paths, the Firefox
  extension ID, the macOS bundle ID, PWA local-storage keys, and the
  Linux `showdown-toolkit` command (alias of `pokemon-showdown-forge`)
  are unchanged, so upgrades preserve your username list. Portable
  users: copy your old `data/usernames.txt` into the new folder.
- Reliability: replay downloads now resume after a cut. A visible,
  atomically-written checkpoint (`download-resume-state.json`) tracks
  checked usernames, known replays and content hashes; re-running skips
  finished usernames and never re-downloads files already on disk.
  Half-written downloads stay visible `.part` files, never counted as
  complete. Polite rate and immediate 403/429 stop unchanged; resuming
  after such a stop is a manual re-run. Proven by an offline test that
  simulates a 429 cut mid-download and counts requests on resume.
- Reliability: read-only update check (Tools tab + `src/update_check.py`)
  against the latest GitHub release — version comparison and a link to
  the release page, never an automatic download/install, honest
  "could not check" on network failure.
- Reliability: GitHub Actions CI workflow ready to activate
  (`ci/github-actions-ci.yml`) — full offline tests + privacy audit on
  Windows/macOS/Linux on every push, PR and version tag; portable
  build smoke on tags/dispatch; never publishes a release. NOT active
  yet: pushing into `.github/workflows/` was refused (403, GitHub App
  lacks the Workflows permission); activation steps are in the file
  header and DEVELOPMENT.md.
- Power phase: deep offline replay analysis (`analyse_replays_profonde`,
  CLI `deep <folder>|<username>`) over downloaded logs — per-format
  trends, losing/favourable species matchups, lead-pair outcomes,
  recurring-error indicators (early faints, hazard damage, missed
  moves, lost turns) and chronological trend, all transparent counts.
- Bo3 journal grouping is now reliable instead of heuristic-only:
  deduplicated, chronological, keyed by opponent+format (interleaved
  opponents keep their series), split when a series is decided
  (2 wins, winners read from the logs), with a confidence label.
- Companion extension: opponent detection now reads battle-log
  protocol lines first (revealed species, active Pokémon, revealed
  moves/item/ability), labels only as fallback; possible sets are
  ranked by compatibility with revealed info. Pure logic unit-tested
  offline (`node --test tests/test_extension_offline.mjs`); real-browser
  validation still pending.
- `THIRD_PARTY.md` is now the full licence audit (21 tools: verdict,
  flagship feature, licence, link) including why permissive tools are
  not integrated and the server-MIT vs client-AGPL asymmetry.
- Offline tests: 30 Python + 6 Node, all passing; privacy audit CLEAN.
- Replay downloader hardening: replay IDs from the server are validated
  before they become file/ZIP paths, gzip responses are decompressed
  (less bandwidth at the same polite request rate), `--global-cap 0`
  now means unlimited as documented, and the request rate is clamped
  to a responsible maximum.
- Portable builder: safe ZIP extraction (no path traversal) and a loud
  failure instead of a silently broken package when @smogon/calc is
  missing. Version aligned on 1.0.0 everywhere.
- Privacy audit tool (`tools/privacy_audit.py`): scans for e-mail
  addresses, local home paths, private IPs, token-shaped strings, a
  non-empty bundled username list, and `mobile/` vs `docs/` drift.
  Run it (must print `CLEAN`) before every sync/release.
- `CONTRIBUTING.md`, `SECURITY.md`, and GitHub issue templates.
- Offline test suite expanded to 17 tests (meta tools + privacy audit).
- Fixed MultiCalc crash when a damage description has `%` but no
  `(min - max%)` range; fixed generated-team paste emitting empty
  ` @ ` / `Ability: ` lines; deduplicated the unrevealed-species pool.
- Offline unit-test suite (`tests/test_core_offline.py`, 7 tests).
- Fixed local replay analysis counting only one lead; both players' leads
  are now counted.
- Fixed paste parsing for `Nickname (Species) (M/F)` headers.
- Project moved to occasional, feedback-driven development
  (see `DEVELOPMENT.md`).

## 1.0.0
- Native installers: Windows Setup.exe, macOS .app, Linux .deb, mobile PWA.
- Team download/upload and direct Showdown team validation.
- Meta explorer, Bo3 journal, MultiCalc, team share/generator, probabilities.
- Randbats overlay companion extension for Chrome and Firefox.
- Portable edition with embedded Python (Tkinter) and Node.js.
- PWA for Android/iOS, 8 languages throughout.
