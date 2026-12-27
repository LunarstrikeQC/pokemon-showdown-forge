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
- CI: `.github/workflows/ci.yml` runs the full offline tests, the
  privacy audit and smoke imports on real Windows/macOS/Linux runners
  on every push, PR and version tag; a portable-build smoke runs on
  tags/dispatch. CI never publishes a release by itself.
- Replay downloads are resumable: a visible checkpoint
  (`download-resume-state.json` in the output folder) is rewritten
  atomically while downloading; re-running resumes without re-checking
  finished usernames or re-downloading files already on disk
  (`--no-resume` ignores the checkpoint, `--checkpoint PATH` moves it).
- The update check (`src/update_check.py`, Tools tab) is read-only: it
  compares the running version with the latest GitHub release and links
  to the release page. It never downloads or installs anything, and a
  network failure is reported honestly instead of pretending.

## Release process / Processus de release

Frequent, small, honest releases — feedback-driven, never rushed:

1. Offline tests green (`python3 -m unittest discover -s tests -v`
   and `node --test tests/test_extension_offline.mjs`), privacy audit
   `CLEAN`, `mobile/` and `docs/` in sync.
2. `CHANGELOG.md` updated under a dated version heading; version
   bumped consistently (`package.json`, update check).
3. CI green on Windows, macOS and Linux for the release commit.
4. Build installers/portables locally with `installers/` scripts,
   smoke-test at least one artifact per OS family available.
5. Publish the GitHub release with the changelog excerpt, the honest
   limits, and checksums. No release is published without the
   maintainer's explicit go.

Releases fréquentes, petites et honnêtes : tests et audit verts, CI
verte sur les trois systèmes, journal de versions à jour, limites
honnêtes dans les notes, et aucune publication sans le go explicite
du mainteneur.
