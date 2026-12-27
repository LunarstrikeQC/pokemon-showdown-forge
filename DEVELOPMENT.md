# Development status / État du développement

**Occasional development.** Pokemon Showdown Forge is feature-complete for its current
scope: desktop app (8 languages), mobile PWA, Chrome/Firefox companion
extension, portable and native installers, public-data collection, replay
tools, ladders/usage, team tools and damage calculation. New work is driven
by user feedback and bug reports rather than a fixed roadmap.

**Développement occasionnel.** Pokemon Showdown Forge est complet pour son périmètre
actuel : application desktop (8 langues), PWA mobile, extension compagnon
Chrome/Firefox, installateurs portables et natifs, collecte de données
publiques, outils de replays, ladders/usage, outils d'équipe et calculateur
de dégâts. La suite dépend des retours des utilisateurs et des rapports de
bugs, pas d'une feuille de route fixe.

## Ground rules / Règles

- Public data only; no private replays, no account automation on the main
  server, no bypassing rate limits or access controls.
- The shipped username list stays empty; users build their own.
- No automatic purge of user data; deletion is manual and confirmed.
- `mobile/` and `docs/` (GitHub Pages copy) must stay in sync.
- Run the offline tests before every sync:
  `python3 -m unittest discover -s tests -v` and
  `node --test tests/test_extension_offline.mjs`
- Privacy audit before every sync (must print `CLEAN`):
  `python3 tools/privacy_audit.py` — no personal usernames, addresses, or
  private lists in tracked files; also checks `mobile/` vs `docs/` drift.
- Release packages are built locally (`installers/`); a GitHub Actions
  release workflow is planned but not active yet.
