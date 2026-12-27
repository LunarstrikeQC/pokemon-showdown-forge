# Temporary server — "Ouvrir mon serveur"

Pokemon Showdown Forge can open a **temporary Pokémon Showdown server
hosted on your own machine**, from the *Mon serveur temporaire* tab.
This document states plainly what it does, what it does not do, and
where the limits are.

Unofficial fan-made tool; not affiliated with Nintendo, Game Freak,
Smogon, or Pokémon Showdown.

## What happens when you click "Ouvrir mon serveur"

1. **First click only, with your explicit consent:** the MIT-licensed
   server (`smogon/pokemon-showdown`) is downloaded from its own GitHub
   repository into `data/temp-server/server/`, its dependencies are
   installed with `npm ci --ignore-scripts` (no dependency install
   scripts run), and it is built locally with `node build`. The server
   is **not vendored** in Forge; its `LICENSE`/attribution stays in the
   downloaded tree, and the exact commit + zip SHA-256 are recorded in
   `data/temp-server/server-install.json`. Refusing the consent dialog
   downloads nothing and opens nothing. Node.js ≥ 22.18 and npm are
   required (upstream requirement).
2. Each session copies the server into a **disposable runtime folder**
   (`data/temp-server/runtime-*/`, `node_modules` symlinked read-only
   where possible), writes a **locked generated config**, and starts
   the server bound to **127.0.0.1 only**. Stopping — manually, at
   auto-stop, or by closing Forge — kills the whole process group and
   deletes the runtime folder. No orphan process is left behind.
3. A small **local gateway** in Forge serves an original minimal
   connection page and proxies the websocket. That gateway is the only
   surface a tunnel may expose.

The official web client is AGPL-3.0 and is **never downloaded or
embedded**. Guests get Forge's original page: connect, join the lobby,
chat, and send battle commands as text (e.g.
`/challenge Pseudo, gen9randombattle`, then `/choose move 1` in the
battle room). It is a connection page, not a full graphical client —
that limit is deliberate and stated on the page itself.

## Locked-down configuration

The generated config pins, among others: `bindaddress 127.0.0.1`,
`backdoor false`, `consoleips []` (dev console disabled), `repl false`,
`watchconfig false`, `disablehotpatchall true`, chat/battle logging
off, `loginserver` pointed at a dead local address so no login server
is contacted, and `noguestsecurity true` (local names, see below).
Custom chat plugins found in the download cache are stripped from the
runtime copy; the upstream built-in plugins that ship with the MIT
server remain, and Forge adds none. There is no pre-seeded staff:
nobody has server rank, and the gateway blocks dangerous commands
(`/eval`, console `>>`, `/hotpatch`, promote/ban/IP-lookup, …) for
every session, host included. Multi-line messages are checked line by
line, because the server treats each line as a separate message.

Process sandbox, honestly: scrubbed environment (no inherited secrets),
`HOME`/`TMPDIR` inside the disposable folder, stdin closed, heap cap
(`--max-old-space-size=512`), limited subprocess counts, and on POSIX
`rlimits` (open files, file size, CPU time, no core dumps) plus a
dedicated process group. This is **process isolation with minimal
rights, not a virtual machine**: the server still runs as your user,
so only run it with the upstream code you consented to download, and
keep the session short. Outbound network from the server process is
not firewalled by Forge; the locked config removes its reasons to call
out (no login server, no crash-guard email, no routes), but a strict
egress firewall is your OS's job if you want one.

## Guests, invite code, host moderation

- **Guests without a code are read-only:** they can connect, join
  rooms and spectate, but cannot chat, choose a name, or battle.
- **The invite code confirms a session** for chat and battles. Share
  it only with people you want playing; anyone with the code and the
  link can join until the server stops.
- **The host code is yours alone.** Your host name is reserved to it;
  other confirmed guests cannot claim it.
- Why a code instead of official accounts? Official account assertions
  require a *registered* side server. A temporary unregistered server
  cannot verify them, so names are local to the session and the invite
  code is the honest equivalent gate. Do not reuse an important
  password as a name, and expect names to mean nothing outside the
  session.
- Anti-bot/rate limits in the gateway: connection attempts and code
  attempts per IP, messages per session, maximum sessions, frame size
  cap, cross-origin websocket refusal, and host moderation from the
  tab (list sessions, disconnect, ban by IP, stop everything).

## Reaching guests: outbound tunnel, your choice, none by default

Forge opens **no router port, uses no UPnP, exposes no home IP to
guests, and runs no central relay**. By default the server is reachable
only on your machine. To invite people, pick an outbound tunnel that
you control; the page and server are then served **from your machine
through your tunnel**:

| Option | What it is | Honest notes |
|---|---|---|
| None (default) | Local only | Nobody else can connect. Safest. |
| ngrok | Your ngrok account/agent | You install ngrok and configure your own authtoken; Forge never asks for or stores it. Free-tier limits/terms are ngrok's. |
| Tailscale Funnel | Your tailnet | You install Tailscale and must enable Funnel in your tailnet policy; guests reach a `*.ts.net` name. |
| Cloudflare Quick Tunnel | `cloudflared tunnel --url …` | **Test/development only** under Cloudflare's terms — not a production hosting path. Forge requires an explicit acknowledgement checkbox and never enables it by default. |
| Custom command | Any tunnel you trust | Must contain `{port}`, run without a shell, e.g. `my-tunnel --local 127.0.0.1:{port}`. You are responsible for its terms. |

Whichever tunnel you choose, **the tunnel provider can see the
traffic** (it terminates the public connection) and knows your
machine connected; guests see only the tunnel address. Tunnel
binaries are never downloaded by Forge: if the chosen tool is not
installed, Forge says so and stays local.

## Session limits

Default duration 2 hours, configurable up to 24 hours, then automatic
stop. Everything (rooms, names, battles, logs in the runtime folder)
is disposable and deleted at stop. The downloaded server cache stays
for the next session; delete `data/temp-server/` to remove it.

## Proven locally, and what is not claimed

Proven end-to-end against the real downloaded MIT server on
2026-12-26 and again on 2026-12-27 (local connection; the 27 Dec run
played a real 6-turn battle with switches, moves and damage before
the forfeit): page served by the gateway, guest
read-only (chat/challenge blocked), two invite-confirmed players
named, chatting, challenging in `[Gen 9] Random Battle`, battle room
created, forfeit/win, host name reserved, `/eval` blocked, clean stop
with no orphan process and the runtime folder removed. Offline tests
(`tests/test_temp_server_offline.py`) cover the gateway, filtering,
consent, tunnel rules and auto-stop without the network.

Not claimed: a public/external connection was not proven from the
development machine, because no compliant host tunnel account was
available there and Cloudflare Quick Tunnels are test/dev only. With
your own ngrok/Tailscale/custom tunnel the same gateway is exposed;
verify the public link yourself before inviting people.
