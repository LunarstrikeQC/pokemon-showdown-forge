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

## Local-first: what leaves your machine, and when

Nothing leaves your machine by default. There is no account, no
telemetry, no analytics, and the shipped username list is empty.
Network traffic happens only for the feature you are using:

| Action | What is sent | To whom |
|---|---|---|
| Collect usernames / list rooms | Guest (read-only) connection, no chat messages | The Showdown server you selected |
| Verify usernames → replay ZIP | Public replay searches for *your* list | `replay.pokemonshowdown.com` |
| Ladders / usage stats / formats / server list | Public page requests, cached locally | Showdown / Smogon public pages |
| Team validation | Your packed team, as a guest | The Showdown server you selected |
| Publish to pokepaste | Your team text | `pokepast.es` — only on your explicit click |
| Update check | Read-only version comparison | GitHub Releases |
| Temporary server, first click | Download of the MIT server from upstream, with your consent | GitHub (`smogon/pokemon-showdown`) |
| Temporary server with a tunnel | Guest traffic through *your own* outbound tunnel | Your tunnel provider (ngrok / Tailscale / custom) |

Your username list, team vault, replay ZIPs, caches and settings live
in git-ignored local `data/` and are never uploaded. The temporary
server listens on `127.0.0.1` only: no router port is opened, no home
IP is shown to guests, guests without the invite code are read-only,
and the host code must never be shared. See `TEMP_SERVER.md`.

## Supported versions

Only the latest release is supported. Please update before reporting,
and include your version, OS and install type in the report.
