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
- CI is READY BUT NOT ACTIVE YET: `ci/github-actions-ci.yml` is a
  complete GitHub Actions workflow (full offline tests + privacy audit
  on real Windows/macOS/Linux runners on every push, PR and version
  tag; portable build smoke on tags/dispatch; never publishes a
  release). It could not be pushed into `.github/workflows/` from
  here — GitHub answered 403, the maintaining GitHub App lacks the
  Workflows permission. Activation (owner, ~1 min): create
  `.github/workflows/ci.yml` in the GitHub web UI and paste that file,
  or `cp ci/github-actions-ci.yml .github/workflows/ci.yml` and push
  with a token that has the `workflow` scope; the Actions tab then
  shows the first run. Until activated, tests run locally before
  every sync — no CI result should be claimed.
- Replay downloads are resumable: a visible checkpoint
  (`download-resume-state.json` in the output folder) is rewritten
  atomically while downloading; re-running resumes without re-checking
  finished usernames or re-downloading files already on disk
  (`--no-resume` ignores the checkpoint, `--checkpoint PATH` moves it).
- The update check (`src/update_check.py`, Tools tab) is read-only: it
  compares the running version with the latest GitHub release and links
  to the release page. It never downloads or installs anything, and a
  network failure is reported honestly instead of pretending.
