# Contributing

Development is **occasional and feedback-driven** (see `DEVELOPMENT.md`).
Bug reports and small, focused pull requests are welcome.

## Ground rules

- **Public data only.** No private replays, no account automation on the
  main server, no bypassing rate limits or access controls. Keep every
  network feature bounded (concurrency + rate caps, stop on HTTP 403/429).
- **No personal data in the repository.** The shipped username list stays
  empty; never commit usernames, e-mail addresses, local paths, or private
  server addresses. Run the privacy audit before pushing (below).
- **No copied code** from AGPL/proprietary tools (Showdex, Pikalytics…).
  House-made reimplementations only; `@smogon/calc` (MIT) is a dependency,
  never vendored.
- `mobile/` and `docs/` (the GitHub Pages copy) must stay in sync — the
  audit checks this.
- Nothing is deleted automatically; user-data deletion stays manual and
  confirmed.

## Before you push

```bash
python3 -m unittest discover -s tests -v   # offline tests, no network
python3 tools/privacy_audit.py             # must print CLEAN
```

Both must pass. New pure/offline logic should come with a test in `tests/`
(no network in tests — stub fetchers like `tests/test_meta_offline.py` does).

## Reporting bugs

Use the bug-report issue template. Include your OS, how you installed
(installer / portable / from source), the tab or command involved, and the
exact error text. **Never paste your username list or private replay links**
into an issue.
