# Security & privacy

## What Pokemon Showdown Forge does with data

- **Public data only**: public replays, public ladders, public usage stats,
  public rooms. Private replays are filtered out.
- **No account, no login** is required for the public-data features, and
  nothing bypasses rate limits or access controls. Requests are bounded
  (limited concurrency, a global rate cap) and stop immediately on
  HTTP 403/429.
- **Your files stay on your machine.** The username list ships empty, lives
  in git-ignored `data/`, and is never uploaded anywhere. Replay ZIPs,
  caches and team vaults are local too.
- **Nothing is auto-deleted.** The only purge is a manual button with an
  explicit irreversible-deletion confirmation.

## Reporting a problem

If you find a privacy leak (personal data in the repository or in a release
package), a way Pokemon Showdown Forge could hammer a server, or any other security
issue, please open a GitHub issue **without** pasting the sensitive data
itself — describe where it is and what kind of data it is. For anything you
would rather not post publicly, use GitHub's private vulnerability reporting
on this repository if available.

Before every sync/release the maintainer runs:

```bash
python3 -m unittest discover -s tests -v
python3 tools/privacy_audit.py
```

The audit scans for e-mail addresses, local home paths, private IPs,
token-shaped strings, a non-empty bundled username list, and `mobile/` vs
`docs/` drift.
