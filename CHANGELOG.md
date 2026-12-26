# Changelog

## Unreleased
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

## 1.1.0
- Native installers: Windows Setup.exe, macOS .app, Linux .deb, mobile PWA.
- Team download/upload and direct Showdown team validation.
- Meta explorer, Bo3 journal, MultiCalc, team share/generator, probabilities.
- Randbats overlay companion extension for Chrome and Firefox.
- Portable edition with embedded Python (Tkinter) and Node.js.
- PWA for Android/iOS, 8 languages throughout.
