# Third-party projects (not included in this repository)

This toolkit ships only its own MIT-licensed code. The following projects are
useful neighbours; download them from their own repositories and respect
their licenses. Nothing below is vendored, copied, or redistributed here.

| Project | What it is | License (check upstream) |
|---|---|---|
| smogon/pokemon-showdown | Simulator, data, team validator | MIT |
| [smogon/damage-calc](https://github.com/smogon/damage-calc) ([@smogon/calc](https://www.npmjs.com/package/@smogon/calc)) | Damage calculator engine — the toolkit's only runtime dependency, installed via npm, not vendored | MIT |
| smogon/pokemon-showdown-client | Web client | AGPL-3.0 |
| doshidak/showdex | In-battle calc browser extension | AGPL-3.0 |
| hsahovic/poke-env | Python bot/agent interface | MIT |
| pkmn/ps, pkmn/smogon, pkmn/calc | Extracted simulator / Smogon data / calc | MIT |
| pokepc/koffing | Team paste parser | MIT |
| FullLifeGames/Smogon-Team-Crawler | Team paste crawler | MIT |
| Antar1011/Smogon-Usage-Stats | Usage stats compiler | MIT |

Projects without a clear license file were **excluded** from any bundling and
are not referenced as dependencies. AGPL projects stay separate programs;
this toolkit does not link or copy their code.
| FullLifeGames/Showdown-Replay-Scouter | Replay scouting reference (not copied; our Scout is original code) | check upstream |
| felixphew/pokepaste | Team paste sharing | BSD-3-Clause |
| Intenzi/ShowdownReplayStudio | Replay video export reference (not bundled) | MIT |
