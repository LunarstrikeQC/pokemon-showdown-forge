# Pokemon Showdown Forge — Randbats Overlay (Chrome / Firefox companion)

Home-made (MIT) browser companion for Pokemon Showdown Forge (formerly Showdown Registry Toolkit).
Unofficial third-party tool; not affiliated with Nintendo, Game Freak,
Smogon or Pokémon Showdown. No protected assets are bundled.

Features: in-battle panel with possible Random Battle sets, stats,
weaknesses from a bundled type chart, a damage-estimate helper, optional
auto `/timer on` and auto `/weak <opponent>` (off by default, user toggles),
8 UI languages (EN default, FR, ES, DE, IT, PT, JA, ZH).
Opponent detection reads battle-log protocol lines first (revealed
species, active Pokémon, revealed moves/item/ability), with page
labels only as a fallback; possible sets are ranked by compatibility
with the revealed information (✓ = compatible). Set data is fetched
at runtime from the public randbats JSON (pkmn/randbats, MIT) and is
not bundled. Pure extraction/ranking logic is unit-tested offline
(`node --test tests/test_extension_offline.mjs` from the repo root);
real-browser validation on a live battle is still pending.

Servers: main (`play.pokemonshowdown.com`), every registered side server
(`*.psim.us`), localhost, and any non-registered/custom server after the
user grants the optional host permission for that origin.

Install (developer/unpacked): Chrome → `chrome://extensions` → Developer
mode → Load unpacked → `extension/chrome`. Firefox → `about:debugging` →
This Firefox → Load Temporary Add-on → `extension/firefox/manifest.json`.
Store publication requires the owner's Chrome Web Store / AMO accounts.
