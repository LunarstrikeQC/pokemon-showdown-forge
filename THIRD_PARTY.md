# Third-party projects — licence audit

Pokemon Showdown Forge ships only its own MIT-licensed code plus one runtime
dependency installed via npm (`@smogon/calc`, MIT, not vendored in this
repository; the separate Protocole X integrated page embeds the official
browser bundles of the same package, MIT notice included in the page).
Nothing below is vendored, copied, or redistributed here unless the
verdict column says so. Audit performed 2026-12-26 against the
upstream repositories; licences can change — re-check upstream before
relying on this table.

Verdicts:

- **Integrated** — used as a dependency, licence/attribution kept.
- **Integrable, not integrated** — permissive licence, but no real gain
  over the house-made implementation, or integration would add weight,
  a runtime, or a data-redistribution risk. Revisit if a concrete need
  appears.
- **Original reimplementation only** — the feature idea may inspire
  house-made code; no code, text, or data is copied.
- **Dropped (duplicate)** — superseded by a maintained equivalent.

## Integrable permissive projects (13)

| Tool | Flagship feature | Licence | Verdict | Link |
|---|---|---|---|---|
| @smogon/calc | Damage calculation engine | MIT | **Integrated** — only runtime dependency, installed via npm, not vendored | https://github.com/smogon/damage-calc |
| pkmn/randbats + Randbats Tooltip | Random Battle set data and in-battle set tooltip | MIT | Integrable, not integrated as a dependency: the companion extension already fetches the public randbats JSON at runtime (data.pkmn.cc, falling back to play.pokemonshowdown.com) instead of bundling a copy that would go stale; attribution in `extension/shared/content.js` | https://github.com/pkmn/randbats |
| NCP VGC Damage Calculator | VGC/doubles damage calculator | MIT | Integrable, not integrated: @smogon/calc already covers the damage engine | https://github.com/nerd-of-now/NCP-VGC-Damage-Calculator |
| Antar1011/Smogon-Usage-Stats + smogon/usage-stats | Monthly usage statistics compiler | MIT | Integrable, not integrated: the toolkit reads the published Smogon chaos stats (public data, cached locally, attribution kept) instead of recompiling them | https://github.com/Antar1011/Smogon-Usage-Stats · https://github.com/smogon/usage-stats |
| pkmn/ps + @pkmn/* | Extracted simulator, data, protocol and client libraries | MIT | Integrable, not integrated: would add a JS dependency tree for data the toolkit already reads from public endpoints | https://github.com/pkmn/ps |
| pkmn/smogon | Smogon Dex data extraction (code) | MIT (code) | Integrable code only — the extracted analyses/sets themselves are **not** redistributable, so nothing is bundled | https://github.com/pkmn/smogon |
| pokepc/koffing | Team paste parser | MIT | Integrable, not integrated: house-made paste parser already covers the need, no extra dependency | https://github.com/pokepc/koffing |
| felixphew/pokepaste | Team paste sharing service | BSD-3-Clause | Integrable, not integrated: visual team sharing is house-made and fully offline | https://github.com/felixphew/pokepaste |
| FullLifeGames/Smogon-Team-Crawler | Team paste crawler (code) | MIT (code) | Integrable code only; crawled teams belong to their authors and are never redistributed | https://github.com/FullLifeGames/Smogon-Team-Crawler |
| smogon/pokemon-showdown | Simulator server and data | MIT | **Optional first-click download** for the temporary self-hosted server (see `TEMP_SERVER.md`): not vendored, downloaded from upstream only with host consent, LICENSE/attribution kept in the local cache, locked config, local gateway. Note the asymmetry: server MIT, official web client AGPL-3.0 (below) — the client is never downloaded or embedded; guests get an original minimal connection page | https://github.com/smogon/pokemon-showdown |
| hsahovic/poke-env | Python bot/agent interface | MIT | Integrable, not integrated: out of scope (no automated battling in this toolkit) | https://github.com/hsahovic/poke-env |
| FullLifeGames/Showdown-Replay-Scouter | Replay scouting | MIT | Integrable, not integrated: scouting/journal/deep replay analysis are house-made original code | https://github.com/FullLifeGames/Showdown-Replay-Scouter |
| Intenzi/ShowdownReplayStudio | Replay video export | MIT | Integrable, not integrated: video export is out of scope for now | https://github.com/Intenzi/ShowdownReplayStudio |

## Original reimplementation only (6)

No code, text, analyses, sets, or sprites are copied from these.
Features are reimplemented house-made from the public protocol/data.

| Tool | Flagship feature | Licence | Verdict | Link |
|---|---|---|---|---|
| Showdex (doshidak/showdex) | In-battle calc/sets browser extension | AGPL-3.0 | Original reimplementation only — the companion extension is independent MIT code | https://github.com/doshidak/showdex |
| Pikalytics | Usage/metagame analytics | No licence (proprietary) | Original reimplementation only — meta explorer uses public Smogon chaos stats | https://www.pikalytics.com |
| smogon/pokemon-showdown-client | Official web client | AGPL-3.0 | Original reimplementation only — no client code copied (server is MIT, client is not) | https://github.com/smogon/pokemon-showdown-client |
| Smogon Dex analyses | Written analyses and recommended sets | Proprietary | Original reimplementation only — analyses/sets are never redistributed; only links to Smogon are shown | https://www.smogon.com/dex/ |
| Marriland | Team builder / damage calculator | No free licence | Original reimplementation only | https://marriland.com |
| Showdown Scout | Opponent scouting | No licence | Original reimplementation only — scouting is house-made | — |

## Dropped duplicates (2)

| Tool | Flagship feature | Licence | Verdict | Link |
|---|---|---|---|---|
| Honko damage calculator | Damage calculator | — | Dropped: superseded by @smogon/calc | — |
| pikalytics-calc | Damage calculator | — | Dropped: frozen/unmaintained, superseded by @smogon/calc | — |

## Standing cautions

- **Server MIT vs client AGPL**: `smogon/pokemon-showdown` (MIT) and
  `smogon/pokemon-showdown-client` (AGPL-3.0) are different projects
  with different licences; never assume one covers the other.
- **Analyses, sets, sprites are not free**: even where extraction code
  is MIT (pkmn/smogon), the Smogon analyses/sets and the Pokémon
  sprites/artwork are not redistributable. This repository bundles
  none of them; it links out instead.
- **Smogon usage stats**: read from the public chaos endpoints with a
  local cache and attribution; do not republish bulk copies.
- Projects without a clear licence file are excluded from any
  bundling and are not referenced as dependencies.
- Unofficial third-party tool; not affiliated with Nintendo, Game
  Freak, Smogon, or Pokémon Showdown.
