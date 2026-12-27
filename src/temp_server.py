#!/usr/bin/env python3
"""Temporary self-hosted Pokémon Showdown server for Pokemon Showdown Forge.

Design (honest by construction):

- The MIT-licensed ``smogon/pokemon-showdown`` server is *not* vendored in
  this repository. It is downloaded from its own GitHub repository only
  after the host explicitly consents on first click; its LICENSE and
  attribution stay in the downloaded tree. The AGPL official web client is
  never downloaded or embedded: guests get a small original connection
  page served by the host machine.
- The server process binds to 127.0.0.1 only, in a disposable runtime
  folder, with a locked generated config (no backdoor, no dev console,
  no REPL, no config watching, no custom plugins added, guest security
  handled locally so no login server is contacted). Nothing opens a port
  on the router and no UPnP is attempted.
- A small local gateway (this module) serves the connection page and
  proxies the websocket. It is the only thing a tunnel may expose.
  Guests without the host's invite code are read-only; the code confirms
  a session for chat/battles. Official account assertions require a
  *registered* side server, which a temporary unregistered server is
  not, so the invite code is the honest local equivalent and is
  documented as such. Dangerous commands (eval/console/hotpatch/...)
  are blocked for every session, the host name is reserved to the host
  code, and per-IP/per-session rate limits apply.
- Public reachability is only via an outbound tunnel the host chooses
  and controls (their own ngrok / Tailscale Funnel account, a custom
  command, or Cloudflare Quick Tunnels for test/dev only). No tunnel is
  enabled by default and there is no central relay: the page and the
  server are served from the host's machine through the host's tunnel.
- The server auto-stops after a bounded duration, and stopping kills
  the whole process group and deletes the disposable runtime folder.
"""
import base64
import hashlib
import hmac
import io
import json
import os
import re
import secrets
import shlex
import shutil
import signal
import socket
import struct
import subprocess
import sys
import threading
import time
import urllib.request
try:
    from version import user_agent as _user_agent
except ImportError:
    import sys as _sys; _sys.path.insert(0, str(Path(__file__).resolve().parent))
    from version import user_agent as _user_agent
import zipfile
from collections import deque
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

UPSTREAM_REPO = "smogon/pokemon-showdown"
UPSTREAM_LICENCE = "MIT"
MAX_ZIP_BYTES = 90 * 1024 * 1024
MAX_EXTRACT_BYTES = 400 * 1024 * 1024
MAX_EXTRACT_FILES = 20000
MAX_FRAME_BYTES = 256 * 1024
DEFAULT_DURATION_S = 2 * 3600
MAX_DURATION_S = 24 * 3600

# Commands a read-only guest may send (spectating / looking things up).
GUEST_COMMANDS = {
    "join", "leave", "part", "roomlist", "rooms", "cmd", "data", "dt",
    "dexsearch", "ds", "whois", "user", "uptime", "version", "help",
    "rules", "intro", "formats", "tier",
}
# Commands nobody may send through the gateway, host included. Host
# moderation is done from the toolkit (disconnect/ban/stop), not by
# giving anyone server console/eval powers.
BLOCKED_COMMANDS = {
    "eval", "hotpatch", "nohotpatch", "crash", "restart", "lockdown",
    "endlockdown", "promote", "demote", "globalpromote", "globaldemote",
    "forcepromote", "ip", "alts", "ipsearch", "userlist", "console",
    "repl", "backdoor", "declare", "announce", "modchat", "roomban",
    "ban", "lock", "mute", "warn", "kick", "forcejoin", "forcerename",
    "globalban", "globallock", "permalock", "nameban", "rangeban",
    "uncrash", "kill", "shutdown", "setauth", "auth", "giveauth",
}



def _env_enfant(extra=None):
    """Minimal child environment. On Windows SYSTEMROOT must survive:
    without it Winsock dies with WinError 10106 in the child."""
    env = {k: os.environ[k] for k in ("PATH", "HOME", "TMPDIR", "LANG")
           if k in os.environ}
    if os.name == "nt":
        for key in ("SYSTEMROOT", "WINDIR", "PATHEXT", "COMSPEC",
                    "NUMBER_OF_PROCESSORS", "PROCESSOR_ARCHITECTURE",
                    "TEMP", "TMP"):
            if os.environ.get(key):
                env[key] = os.environ[key]
    if extra:
        env.update(extra)
    return env

def to_id(name):
    return re.sub(r"[^a-z0-9]", "", str(name or "").lower())


def generate_code():
    return secrets.token_urlsafe(9)


def default_base_dir():
    return Path(__file__).resolve().parent.parent / "data" / "temp-server"


# --------------------------------------------------------------------------
# Locked server configuration
# --------------------------------------------------------------------------

def locked_config_overrides(port):
    """Config appended after upstream config-example.js. Last assignment
    wins in JS, so every security-relevant setting is pinned here and the
    file is made read-only in the disposable runtime folder."""
    return f"""

// --- Pokemon Showdown Forge: locked temporary-server config ---
// Generated per session. Do not edit: the runtime folder is disposable.
exports.port = {int(port)};
exports.bindaddress = '127.0.0.1';        // gateway/tunnel only, never LAN/WAN direct
exports.ssl = null;                       // TLS is the tunnel's job, if any
exports.proxyip = false;                  // gateway does IP rate-limiting itself
exports.backdoor = false;                 // no system-operator backdoor
exports.consoleips = [];                  // dev console (>> / >>>) disabled
exports.repl = false;                     // no REPL sockets
exports.watchconfig = false;              // config cannot be reloaded/changed live
exports.disablehotpatchall = true;
exports.noguestsecurity = true;           // local names, no login server contacted
exports.loginserver = 'http://127.0.0.1:9/';  // egress to a login server impossible
exports.routes = {{ root: '127.0.0.1', client: '127.0.0.1',
                    dex: '127.0.0.1', replays: '127.0.0.1' }};
exports.crashguard = true;
exports.crashguardemail = null;
// Invite-code gateway is the gate: local unregistered names are never
// "autoconfirmed", so modchat settings would block confirmed guests
// (and pmmodchat='autoconfirmed' crashes upstream challenge handling).
exports.chatmodchat = false;
exports.battlemodchat = false;
exports.pmmodchat = false;
exports.laddermodchat = false;
exports.restrictLinks = true;
exports.nobattlesearch = true;
exports.logchat = false;
exports.logchallenges = false;
exports.reportjoins = false;
exports.reportbattles = false;
exports.nothrottle = true;   // all guests share 127.0.0.1 here; gateway throttles
exports.noipchecks = true;   // same reason; gateway checks real IPs
exports.subprocesses = {{ network: 1, simulator: 1, validator: 1,
                          verifier: 1, localartemis: 1, remoteartemis: 0,
                          friends: 0, chatdb: 1, modlog: 1, pm: 1,
                          battlesearch: 0, datasearch: 1 }};
exports.debugsimprocesses = false;
exports.debugvalidatorprocesses = false;
exports.debugdexsearchprocesses = false;
exports.forcetimer = true;
exports.autolockdown = false;
exports.startuphook = function () {{}};
exports.lastfmkey = '';
"""


def prepare_runtime(server_dir, runtime_dir, port):
    """Copy the downloaded server into a disposable runtime folder.

    ``node_modules`` is symlinked read-only from the download cache when
    possible (copied on platforms without symlinks). Custom chat plugins
    from the cache are stripped: only the upstream built-in plugins that
    ship with the MIT server remain, and the toolkit adds none. Logs and
    databases start empty and die with the runtime folder.
    """
    server_dir, runtime_dir = Path(server_dir), Path(runtime_dir)
    if runtime_dir.exists():
        shutil.rmtree(runtime_dir)

    def ignore(dirpath, names):
        rel = Path(dirpath).relative_to(server_dir)
        skip = {".git", "node_modules", "__pycache__"}
        if str(rel) == ".":
            skip |= {"test"}
        if str(rel) in ("logs", "databases"):
            # keep schemas/migrations, drop any state from the cache
            skip |= {n for n in names
                     if n.endswith((".db", ".sqlite", ".log", ".json", ".csv"))}
        return [n for n in names if n in skip]

    shutil.copytree(server_dir, runtime_dir, ignore=ignore)
    modules_src = server_dir / "node_modules"
    if modules_src.exists():
        try:
            os.symlink(modules_src, runtime_dir / "node_modules",
                       target_is_directory=True)
        except (OSError, NotImplementedError):
            shutil.copytree(modules_src, runtime_dir / "node_modules")
    # Strip any custom chat plugins that might sit in the cache copy.
    custom_plugins = runtime_dir / "config" / "chat-plugins"
    if custom_plugins.exists():
        for child in custom_plugins.iterdir():
            if child.name != "README.md":
                if child.is_dir():
                    shutil.rmtree(child, ignore_errors=True)
                else:
                    child.unlink(missing_ok=True)
    for sub in ("logs", "databases", "tmp"):
        (runtime_dir / sub).mkdir(parents=True, exist_ok=True)
    example = runtime_dir / "config" / "config-example.js"
    if not example.exists():
        raise RuntimeError("downloaded server has no config/config-example.js")
    config = runtime_dir / "config" / "config.js"
    config.write_text(example.read_text(encoding="utf-8", errors="replace")
                      + locked_config_overrides(port), encoding="utf-8")
    try:
        config.chmod(0o444)
    except OSError:
        pass
    # No pre-seeded staff: nobody has server rank on a temporary server.
    (runtime_dir / "config" / "usergroups.csv").write_text("", encoding="utf-8")
    return runtime_dir


# --------------------------------------------------------------------------
# Optional first-click download of the MIT server (never vendored)
# --------------------------------------------------------------------------

def safe_extract_zip(data, dest):
    """Extract a GitHub zipball safely: no zip-slip, no symlinks, caps."""
    dest = Path(dest)
    dest.mkdir(parents=True, exist_ok=True)
    total, count = 0, 0
    with zipfile.ZipFile(io.BytesIO(data)) as zf:
        for info in zf.infolist():
            parts = info.filename.split("/", 1)
            if len(parts) < 2 or not parts[1]:
                continue
            rel = parts[1]
            if rel.startswith("/") or ".." in Path(rel).parts:
                raise ValueError(f"unsafe path in archive: {info.filename}")
            mode = (info.external_attr >> 16) & 0o170000
            if mode == 0o120000:
                raise ValueError(f"symlink in archive: {info.filename}")
            count += 1
            total += info.file_size
            if count > MAX_EXTRACT_FILES or total > MAX_EXTRACT_BYTES:
                raise ValueError("archive exceeds extraction caps")
            target = (dest / rel).resolve()
            if not str(target).startswith(str(dest.resolve())):
                raise ValueError(f"unsafe path in archive: {info.filename}")
            if info.is_dir():
                target.mkdir(parents=True, exist_ok=True)
            else:
                target.parent.mkdir(parents=True, exist_ok=True)
                target.write_bytes(zf.read(info))
    return count


def _fetch_bytes(url, timeout=120, cap=MAX_ZIP_BYTES):
    req = urllib.request.Request(
        url, headers={"User-Agent": _user_agent("temp server")})
    chunks, total = [], 0
    with urllib.request.urlopen(req, timeout=timeout) as resp:
        while True:
            chunk = resp.read(1024 * 256)
            if not chunk:
                break
            total += len(chunk)
            if total > cap:
                raise ValueError("download exceeds size cap")
            chunks.append(chunk)
    return b"".join(chunks)


def server_install_status(base_dir=None):
    base = Path(base_dir) if base_dir else default_base_dir()
    server_dir = base / "server"
    marker = base / "server-install.json"
    installed = (server_dir / "LICENSE").exists() and \
        (server_dir / "dist" / "server" / "index.js").exists()
    info = {}
    if marker.exists():
        try:
            info = json.loads(marker.read_text(encoding="utf-8"))
        except (OSError, ValueError):
            info = {}
    return {"installed": bool(installed), "server_dir": str(server_dir),
            "attribution": f"{UPSTREAM_REPO} ({UPSTREAM_LICENCE})",
            **info}


def _node_version(node):
    try:
        out = subprocess.run([node, "--version"], capture_output=True,
                             text=True, timeout=15)
        m = re.search(r"v(\d+)\.(\d+)\.(\d+)", out.stdout or "")
        return tuple(int(x) for x in m.groups()) if m else None
    except (OSError, subprocess.TimeoutExpired):
        return None


def ensure_server_downloaded(base_dir=None, consent=False, node="node",
                             _fetch=None, _install=True):
    """Download+build the MIT server into the local cache, once.

    Requires explicit host consent (the GUI asks on first click). Nothing
    is downloaded, installed or executed without it. ``_fetch``/``_install``
    exist so offline tests can prove the flow without the network.
    """
    base = Path(base_dir) if base_dir else default_base_dir()
    status = server_install_status(base)
    if status["installed"]:
        return status
    if not consent:
        raise PermissionError(
            "Le serveur Pokémon Showdown (MIT, smogon/pokemon-showdown) "
            "n'est pas encore téléchargé. Il ne l'est qu'au premier clic, "
            "avec votre accord explicite, depuis son dépôt GitHub officiel.")
    version = _node_version(node)
    if version is not None and version < (22, 18, 0):
        raise RuntimeError(
            f"Node.js >= 22.18 requis par le serveur amont, trouvé "
            f"{'.'.join(map(str, version))}. Mettez Node à jour ou utilisez "
            "l'édition portable à jour.")
    fetch = _fetch or _fetch_bytes
    commit = None
    try:
        meta = json.loads(fetch(
            f"https://api.github.com/repos/{UPSTREAM_REPO}/commits/master",
            timeout=30, cap=1024 * 1024).decode("utf-8", "replace"))
        commit = meta.get("sha")
    except Exception:
        commit = None  # fall back to the branch zipball, hash still recorded
    ref = commit or "master"
    data = fetch(f"https://codeload.github.com/{UPSTREAM_REPO}/zip/{ref}")
    digest = hashlib.sha256(data).hexdigest()
    staging = base / "server-staging"
    if staging.exists():
        shutil.rmtree(staging)
    safe_extract_zip(data, staging)
    licence = staging / "LICENSE"
    package = staging / "package.json"
    if not licence.exists() or "MIT" not in licence.read_text(
            encoding="utf-8", errors="replace")[:200]:
        shutil.rmtree(staging, ignore_errors=True)
        raise RuntimeError("archive sans licence MIT reconnaissable: refusée")
    try:
        pkg = json.loads(package.read_text(encoding="utf-8"))
    except (OSError, ValueError):
        pkg = {}
    if pkg.get("name") != "pokemon-showdown":
        shutil.rmtree(staging, ignore_errors=True)
        raise RuntimeError("archive inattendue (package.json): refusée")
    server_dir = base / "server"
    if server_dir.exists():
        shutil.rmtree(server_dir)
    staging.rename(server_dir)
    if _install:
        npm = shutil.which("npm") or shutil.which("npm.cmd")
        if not npm:
            raise RuntimeError(
                "npm introuvable: impossible d'installer les dépendances du "
                "serveur. Installez Node.js (avec npm) puis réessayez.")
        env = _env_enfant()
        # --ignore-scripts: no dependency install scripts run on the host.
        subprocess.run([npm, "ci", "--ignore-scripts", "--omit=dev"],
                       cwd=server_dir, env=env, check=True, timeout=900,
                       capture_output=True, text=True)
        subprocess.run([node, "build"], cwd=server_dir, env=env, check=True,
                       timeout=600, capture_output=True, text=True)
    marker = {"source": f"https://github.com/{UPSTREAM_REPO}",
              "commit": commit, "zip_sha256": digest,
              "licence": UPSTREAM_LICENCE,
              "downloaded_at": time.strftime("%Y-%m-%dT%H:%M:%SZ",
                                             time.gmtime())}
    (base / "server-install.json").write_text(
        json.dumps(marker, indent=1), encoding="utf-8")
    return server_install_status(base)


# --------------------------------------------------------------------------
# Message filtering (guests read-only, confirmed by invite code)
# --------------------------------------------------------------------------

def classify_message(message, role, host_name=""):
    """Return (allowed, reason) for one Showdown protocol message.

    ``role`` is 'guest', 'confirmed' or 'host'. Plain chat text and any
    command outside the guest allowlist need a confirmed session;
    dangerous commands are blocked for everyone; the host name can only
    be claimed with the host code.
    """
    msg = str(message or "")
    if not msg.strip():
        return False, "message vide"
    room, _, rest = msg.partition("|")
    if "\n" in rest:
        # Server-side, each line of TEXT is a separate message to the
        # room: every line must pass, so a second line cannot smuggle
        # a blocked command past the filter.
        for line in rest.split("\n"):
            if line.strip():
                allowed, reason = classify_message(
                    f"{room}|{line}", role, host_name)
                if not allowed:
                    return False, reason
        return True, ""
    if rest.startswith(">>"):
        return False, "console développeur interdite"
    if not rest.startswith(("/", "!")):
        if role == "guest":
            return False, "invité en lecture seule: code d'invitation requis pour parler/combattre"
        return True, ""
    body = rest[1:]
    command = re.split(r"[\s,]", body, maxsplit=1)[0].lower()
    if command in BLOCKED_COMMANDS:
        return False, f"commande interdite sur un serveur temporaire: /{command}"
    if command in ("trn", "nick", "name"):
        claimed = to_id(body[len(command):].split(",")[0])
        if host_name and claimed == to_id(host_name) and role != "host":
            return False, "ce nom est réservé à l'hôte"
        if role == "guest":
            return False, "choisir un nom demande le code d'invitation de l'hôte"
        return True, ""
    if role == "guest" and command not in GUEST_COMMANDS:
        return False, "invité en lecture seule: code d'invitation requis pour parler/combattre"
    return True, ""


class RateLimiter:
    def __init__(self, limit, window_s=60.0):
        self.limit, self.window_s = limit, window_s
        self._hits = {}
        self._lock = threading.Lock()

    def allow(self, key, now=None):
        now = time.monotonic() if now is None else now
        with self._lock:
            hits = self._hits.setdefault(key, deque())
            while hits and hits[0] <= now - self.window_s:
                hits.popleft()
            if len(hits) >= self.limit:
                return False
            hits.append(now)
            return True


# --------------------------------------------------------------------------
# Original minimal connection page (no AGPL client code or assets)
# --------------------------------------------------------------------------

def connection_page_html():
    return """<!DOCTYPE html>
<html lang="fr">
<head><meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>Mon serveur temporaire — Pokemon Showdown Forge</title>
<style>
body{font-family:system-ui,sans-serif;background:#101623;color:#eef3fa;
margin:0;padding:1rem;max-width:56rem;margin-inline:auto}
h1{font-size:1.3rem} .note{color:#a7b6cc;font-size:.9rem}
label{display:block;margin:.6rem 0 .2rem} input{padding:.5rem;width:100%;
box-sizing:border-box;background:#0b0f18;color:#eef3fa;border:1px solid #3a4a66}
.row{display:flex;gap:.5rem;flex-wrap:wrap;margin:.8rem 0}
button{padding:.55rem 1rem;background:#2e6db4;color:#fff;border:0;cursor:pointer}
button:disabled{background:#28354d;color:#a7b6cc}
#log{background:#0b0f18;border:1px solid #3a4a66;padding:.6rem;height:22rem;
overflow:auto;white-space:pre-wrap;word-break:break-word;font-size:.85rem}
</style></head>
<body>
<h1>Mon serveur temporaire</h1>
<p class="note">Page de connexion minimale et originale, servie par la machine
de l'hôte (Pokemon Showdown Forge, outil non officiel, sans affiliation avec
Nintendo, Game Freak, Smogon ou Pokémon Showdown). Ce n'est pas le client
officiel : connexion, salon, discussion et commandes de combat en texte.
Sans code d'invitation, vous êtes invité en lecture seule.</p>
<label for="name">Pseudo</label>
<input id="name" maxlength="24" autocomplete="off">
<label for="code">Code d'invitation de l'hôte (pour parler et combattre)</label>
<input id="code" type="password" autocomplete="off">
<div class="row">
<button id="connect">Se connecter</button>
<button id="disconnect" disabled>Se déconnecter</button>
</div>
<label for="room">Salon</label>
<input id="room" value="lobby" maxlength="64">
<label for="message">Message ou commande (ex. /challenge Pseudo, gen9randombattle ; /choose move 1)</label>
<input id="message" maxlength="2000">
<div class="row"><button id="send" disabled>Envoyer</button></div>
<div id="log" aria-live="polite"></div>
<script>
"use strict";
let ws = null;
const logEl = document.getElementById("log");
function show(text){ logEl.textContent += text + "\\n"; logEl.scrollTop = logEl.scrollHeight; }
function sendRaw(msg){ if(ws && ws.readyState === 1) ws.send(msg); }
async function confirmCode(){
  const code = document.getElementById("code").value.trim();
  if(!code) return "guest";
  const r = await fetch("/confirm", {method:"POST",
    headers:{"Content-Type":"application/json"},
    body: JSON.stringify({code: code})});
  if(!r.ok){ show("Code refusé : connexion en invité lecture seule."); return "guest"; }
  const data = await r.json(); return data.role || "confirmed";
}
document.getElementById("connect").onclick = async () => {
  const role = await confirmCode();
  const proto = location.protocol === "https:" ? "wss:" : "ws:";
  ws = new WebSocket(proto + "//" + location.host + "/showdown/websocket");
  ws.onopen = () => {
    show("Connecté (" + role + ").");
    document.getElementById("send").disabled = false;
    document.getElementById("disconnect").disabled = false;
    sendRaw("|/join lobby");
    const name = document.getElementById("name").value.trim();
    if(name && role !== "guest") sendRaw("|/trn " + name);
  };
  ws.onmessage = (ev) => {
    const data = String(ev.data);
    if(data === "o" || data === "h") return;
    if(data.startsWith("a[")){
      try{ for(const line of JSON.parse(data.slice(1))) show(line); }
      catch(e){ show(data); }
    } else show(data);
  };
  ws.onclose = () => { show("Déconnecté.");
    document.getElementById("send").disabled = true;
    document.getElementById("disconnect").disabled = true; };
};
document.getElementById("disconnect").onclick = () => { if(ws) ws.close(); };
function sendMessage(){
  const room = document.getElementById("room").value.trim() || "lobby";
  const text = document.getElementById("message").value;
  if(!text) return;
  sendRaw(room + "|" + text);
  document.getElementById("message").value = "";
}
document.getElementById("send").onclick = sendMessage;
document.getElementById("message").addEventListener("keydown", (e) => {
  if(e.key === "Enter") sendMessage();
});
</script>
</body></html>
"""


# --------------------------------------------------------------------------
# Websocket framing + gateway
# --------------------------------------------------------------------------

def _read_exact(sock, n):
    buf = b""
    while len(buf) < n:
        chunk = sock.recv(n - len(buf))
        if not chunk:
            raise ConnectionError("socket closed")
        buf += chunk
    return buf


def read_frame(sock):
    head = _read_exact(sock, 2)
    opcode = head[0] & 0x0F
    masked = bool(head[1] & 0x80)
    length = head[1] & 0x7F
    if length == 126:
        length = struct.unpack(">H", _read_exact(sock, 2))[0]
    elif length == 127:
        length = struct.unpack(">Q", _read_exact(sock, 8))[0]
    if length > MAX_FRAME_BYTES:
        raise ConnectionError("frame too large")
    mask = _read_exact(sock, 4) if masked else None
    payload = _read_exact(sock, length) if length else b""
    if mask:
        payload = bytes(b ^ mask[i % 4] for i, b in enumerate(payload))
    return opcode, payload


def send_frame(sock, opcode, payload, mask=False):
    if isinstance(payload, str):
        payload = payload.encode("utf-8")
    head = bytearray([0x80 | opcode])
    mask_bit = 0x80 if mask else 0
    if len(payload) < 126:
        head.append(mask_bit | len(payload))
    elif len(payload) < 65536:
        head.append(mask_bit | 126)
        head += struct.pack(">H", len(payload))
    else:
        head.append(mask_bit | 127)
        head += struct.pack(">Q", len(payload))
    if mask:
        key = secrets.token_bytes(4)
        head += key
        payload = bytes(b ^ key[i % 4] for i, b in enumerate(payload))
    sock.sendall(bytes(head) + payload)


def _ws_accept(key):
    digest = hashlib.sha1(
        (key + "258EAFA5-E914-47DA-95CA-C5AB0DC85B11").encode()).digest()
    return base64.b64encode(digest).decode()


class _BufferedSocket:
    """Socket wrapper replaying bytes already read past the handshake."""

    def __init__(self, sock, buffered):
        self._sock, self._buffered = sock, buffered

    def recv(self, n):
        if self._buffered:
            chunk, self._buffered = self._buffered[:n], self._buffered[n:]
            return chunk
        return self._sock.recv(n)

    def __getattr__(self, name):
        return getattr(self._sock, name)


class Gateway:
    """Local HTTP+websocket gateway: the only surface a tunnel exposes."""

    def __init__(self, upstream_port, invite_code, host_code, host_name="",
                 max_sessions=32):
        self.upstream_port = upstream_port
        self.invite_code = invite_code
        self.host_code = host_code
        self.host_name = host_name
        self.max_sessions = max_sessions
        self.sessions = {}
        self.banned_ips = set()
        self.tokens = {}  # cookie token -> role
        self._lock = threading.Lock()
        self._conn_limiter = RateLimiter(20, 60)
        self._confirm_limiter = RateLimiter(10, 60)
        self._httpd = None
        self.port = None

    def start(self):
        gateway = self

        class Handler(BaseHTTPRequestHandler):
            protocol_version = "HTTP/1.1"

            def log_message(self, *args):
                pass

            def _send(self, code, body, ctype="application/json",
                      extra=None):
                if isinstance(body, str):
                    body = body.encode("utf-8")
                self.send_response(code)
                self.send_header("Content-Type", ctype)
                self.send_header("Content-Length", str(len(body)))
                self.send_header("X-Content-Type-Options", "nosniff")
                self.send_header("Referrer-Policy", "no-referrer")
                for k, v in (extra or {}).items():
                    self.send_header(k, v)
                self.end_headers()
                self.wfile.write(body)

            def do_GET(self):
                path = self.path.split("?", 1)[0]
                if path in ("/", "/index.html"):
                    self._send(200, connection_page_html(),
                               "text/html; charset=utf-8")
                elif path == "/health":
                    self._send(200, json.dumps(
                        {"ok": True, "sessions": len(gateway.sessions)}))
                elif path in ("/showdown/websocket", "/websocket"):
                    gateway.handle_websocket(self)
                else:
                    self._send(404, json.dumps({"error": "not found"}))

            def do_POST(self):
                path = self.path.split("?", 1)[0]
                if path != "/confirm":
                    self._send(404, json.dumps({"error": "not found"}))
                    return
                ip = self.client_address[0]
                if ip in gateway.banned_ips or \
                        not gateway._confirm_limiter.allow(ip):
                    self._send(429, json.dumps({"error": "trop d'essais"}))
                    return
                try:
                    length = min(int(self.headers.get("Content-Length", 0)),
                                 4096)
                    payload = json.loads(self.rfile.read(length) or b"{}")
                except (ValueError, OSError):
                    payload = {}
                code = str(payload.get("code", ""))
                role = None
                if gateway.host_code and hmac.compare_digest(
                        code, gateway.host_code):
                    role = "host"
                elif gateway.invite_code and hmac.compare_digest(
                        code, gateway.invite_code):
                    role = "confirmed"
                if not role:
                    self._send(403, json.dumps({"error": "code refusé"}))
                    return
                token = secrets.token_urlsafe(24)
                with gateway._lock:
                    gateway.tokens[token] = role
                self._send(200, json.dumps({"role": role}), extra={
                    "Set-Cookie": f"forge_session={token}; HttpOnly; "
                                  "SameSite=Strict; Path=/"})
        try:
            self._httpd = ThreadingHTTPServer(("127.0.0.1", 0), Handler)
        except OSError as e:
            raise RuntimeError(
                "Impossible d'ouvrir le socket local 127.0.0.1 "
                f"({e}). Sur Windows, WinError 10106 signifie que le "
                "fournisseur socket du système est cassé : redémarrez "
                "Windows ou réparez la pile réseau (netsh winsock reset), "
                "puis réessayez.") from e
        self._httpd.daemon_threads = True
        self.port = self._httpd.server_address[1]
        threading.Thread(target=self._httpd.serve_forever, daemon=True,
                         name="forge-gateway").start()
        return self.port

    def stop(self):
        with self._lock:
            sessions = list(self.sessions.values())
            self.sessions.clear()
            self.tokens.clear()
        for session in sessions:
            for sock in (session.get("client"), session.get("upstream")):
                try:
                    if sock:
                        sock.shutdown(socket.SHUT_RDWR)
                except OSError:
                    pass
                try:
                    if sock:
                        sock.close()
                except OSError:
                    pass
        if self._httpd:
            self._httpd.shutdown()
            self._httpd.server_close()
            self._httpd = None

    # -- host moderation ---------------------------------------------------
    def list_sessions(self):
        with self._lock:
            return [{"id": s["id"], "role": s["role"],
                     "connected_at": s["connected_at"],
                     "messages": s["messages"]}
                    for s in self.sessions.values()]

    def disconnect_session(self, session_id):
        with self._lock:
            session = self.sessions.get(session_id)
        if not session:
            return False
        for sock in (session.get("client"), session.get("upstream")):
            try:
                if sock:
                    sock.shutdown(socket.SHUT_RDWR)
            except OSError:
                pass
        return True

    def ban_session_ip(self, session_id):
        with self._lock:
            session = self.sessions.get(session_id)
            if session:
                self.banned_ips.add(session["ip"])
        return self.disconnect_session(session_id) if session else False

    # -- websocket proxy ----------------------------------------------------
    def _role_for(self, handler):
        cookie = handler.headers.get("Cookie", "")
        m = re.search(r"forge_session=([A-Za-z0-9_\-]+)", cookie)
        if m:
            with self._lock:
                return self.tokens.get(m.group(1), "guest")
        return "guest"

    def handle_websocket(self, handler):
        ip = handler.client_address[0]
        origin = handler.headers.get("Origin", "")
        host = handler.headers.get("Host", "")
        if origin and host and \
                re.sub(r"^https?://", "", origin).split("/")[0] != host:
            handler._send(403, json.dumps({"error": "origin refusée"}))
            return
        if ip in self.banned_ips or not self._conn_limiter.allow(ip):
            handler._send(429, json.dumps({"error": "trop de connexions"}))
            return
        with self._lock:
            if len(self.sessions) >= self.max_sessions:
                handler._send(503, json.dumps({"error": "serveur plein"}))
                return
        key = handler.headers.get("Sec-WebSocket-Key", "")
        if not key:
            handler._send(400, json.dumps({"error": "websocket requis"}))
            return
        role = self._role_for(handler)
        try:
            upstream = socket.create_connection(
                ("127.0.0.1", self.upstream_port), timeout=10)
        except OSError:
            handler._send(502, json.dumps({"error": "serveur indisponible"}))
            return
        upstream_key = base64.b64encode(secrets.token_bytes(16)).decode()
        upstream.sendall((
            "GET /showdown/websocket HTTP/1.1\r\n"
            f"Host: 127.0.0.1:{self.upstream_port}\r\n"
            "Upgrade: websocket\r\nConnection: Upgrade\r\n"
            f"Sec-WebSocket-Key: {upstream_key}\r\n"
            "Sec-WebSocket-Version: 13\r\n\r\n").encode())
        response = b""
        upstream.settimeout(10)
        while b"\r\n\r\n" not in response:
            chunk = upstream.recv(4096)
            if not chunk:
                break
            response += chunk
            if len(response) > 16384:
                break
        if not response.startswith(b"HTTP/1.1 101"):
            upstream.close()
            handler._send(502, json.dumps({"error": "handshake refusé"}))
            return
        leftover = response.split(b"\r\n\r\n", 1)[1] \
            if b"\r\n\r\n" in response else b""
        if leftover:
            upstream = _BufferedSocket(upstream, leftover)
        client = handler.connection
        handler.close_connection = True
        client.sendall((
            "HTTP/1.1 101 Switching Protocols\r\n"
            "Upgrade: websocket\r\nConnection: Upgrade\r\n"
            f"Sec-WebSocket-Accept: {_ws_accept(key)}\r\n\r\n").encode())
        session = {"id": secrets.token_hex(4), "ip": ip, "role": role,
                   "connected_at": time.strftime("%H:%M:%S"),
                   "messages": 0, "client": client, "upstream": upstream}
        with self._lock:
            self.sessions[session["id"]] = session
        upstream.settimeout(1800)
        client.settimeout(1800)
        pump = threading.Thread(target=self._pump_upstream,
                                args=(session,), daemon=True)
        pump.start()
        try:
            self._pump_client(session)
        finally:
            with self._lock:
                self.sessions.pop(session["id"], None)
            for sock in (client, upstream):
                try:
                    sock.shutdown(socket.SHUT_RDWR)
                except OSError:
                    pass
                try:
                    sock.close()
                except OSError:
                    pass

    def _pump_upstream(self, session):
        try:
            while True:
                opcode, payload = read_frame(session["upstream"])
                if opcode == 8:
                    send_frame(session["client"], 8, payload)
                    return
                if opcode == 9:
                    send_frame(session["upstream"], 10, payload, mask=True)
                    continue
                send_frame(session["client"], opcode, payload)
        except (ConnectionError, OSError):
            pass

    def _pump_client(self, session):
        limiter = RateLimiter(180, 60)
        try:
            while True:
                opcode, payload = read_frame(session["client"])
                if opcode == 8:
                    send_frame(session["upstream"], 8, payload, mask=True)
                    return
                if opcode == 9:
                    send_frame(session["client"], 10, payload)
                    continue
                if opcode not in (1, 2):
                    continue
                text = payload.decode("utf-8", "replace")
                messages = None
                if text.startswith("["):
                    try:
                        parsed = json.loads(text)
                        if isinstance(parsed, list):
                            messages = [str(m) for m in parsed]
                    except ValueError:
                        messages = None
                if messages is None:
                    messages = [text]
                allowed_msgs = []
                for message in messages:
                    session["messages"] += 1
                    if not limiter.allow(session["id"]):
                        self._popup(session, "Limite de rythme atteinte, "
                                             "ralentissez.")
                        continue
                    allowed, reason = classify_message(
                        message, session["role"], self.host_name)
                    if allowed:
                        allowed_msgs.append(message)
                    else:
                        self._popup(session, reason)
                # Direct websocket transport is raw ROOMID|TEXT frames,
                # not SockJS JSON wrapping (proven against the real
                # server); forward one raw frame per allowed message.
                for allowed_msg in allowed_msgs:
                    send_frame(session["upstream"], 1, allowed_msg,
                               mask=True)
        except (ConnectionError, OSError):
            pass

    @staticmethod
    def _popup(session, text):
        clean = str(text).replace("\n", " ")[:300]
        try:
            send_frame(session["client"], 1, f"|popup|{clean}")
        except OSError:
            pass


# --------------------------------------------------------------------------
# Outbound tunnel (host-chosen, none by default, no central relay)
# --------------------------------------------------------------------------

TUNNEL_KINDS = ("none", "cloudflare-quick", "ngrok", "tailscale-funnel",
                "custom")


def tunnel_command(kind, gateway_port, custom_command="",
                   acknowledge_test_dev=False):
    """Build the tunnel argv. Never a shell string; never enabled by
    default. Cloudflare Quick Tunnels are test/dev only per Cloudflare's
    terms, so they need an explicit acknowledgement. ngrok/Tailscale use
    the host's own account/configuration; the toolkit never asks for or
    stores their credentials."""
    port = int(gateway_port)
    if kind == "none":
        return None
    if kind == "cloudflare-quick":
        if not acknowledge_test_dev:
            raise ValueError(
                "Cloudflare Quick Tunnels: test/développement seulement "
                "(conditions Cloudflare). Cochez la confirmation ou "
                "choisissez un tunnel de votre propre compte.")
        return ["cloudflared", "tunnel", "--no-autoupdate",
                "--url", f"http://127.0.0.1:{port}"]
    if kind == "ngrok":
        return ["ngrok", "http", f"127.0.0.1:{port}", "--log", "stdout"]
    if kind == "tailscale-funnel":
        return ["tailscale", "funnel", str(port)]
    if kind == "custom":
        if "{port}" not in (custom_command or ""):
            raise ValueError(
                "commande tunnel personnalisée: inclure {port}, ex. "
                "mon-tunnel --local 127.0.0.1:{port}")
        return shlex.split(custom_command.format(port=port))
    raise ValueError(f"type de tunnel inconnu: {kind}")


_URL_RE = re.compile(r"https://[A-Za-z0-9.\-]+\.[A-Za-z]{2,}(?::\d+)?"
                     r"(?:/[^\s\"']*)?")


class Tunnel:
    def __init__(self, kind, gateway_port, custom_command="",
                 acknowledge_test_dev=False, wait_s=30):
        self.kind = kind
        self.argv = tunnel_command(kind, gateway_port, custom_command,
                                   acknowledge_test_dev)
        self.public_url = None
        self.proc = None
        self._output = deque(maxlen=50)
        self._wait_s = wait_s

    def start(self):
        if self.argv is None:
            return None
        binary = shutil.which(self.argv[0])
        if not binary and not Path(self.argv[0]).exists():
            raise RuntimeError(
                f"tunnel '{self.argv[0]}' introuvable sur cette machine. "
                "Installez-le vous-même (votre compte, vos conditions) ou "
                "restez en local seulement. Aucun tunnel n'est téléchargé "
                "ni activé par défaut.")
        env = _env_enfant()
        kwargs = {}
        if os.name == "posix":
            kwargs["start_new_session"] = True
        self.proc = subprocess.Popen(
            self.argv, stdout=subprocess.PIPE, stderr=subprocess.STDOUT,
            text=True, env=env, **kwargs)
        found = threading.Event()

        def reader():
            try:
                for line in self.proc.stdout:
                    self._output.append(line.rstrip())
                    if not self.public_url:
                        m = _URL_RE.search(line)
                        if m and "127.0.0.1" not in m.group(0):
                            self.public_url = m.group(0).rstrip("/")
                            found.set()
            except (OSError, ValueError):
                pass
            found.set()
        threading.Thread(target=reader, daemon=True).start()
        found.wait(self._wait_s)
        if self.proc.poll() is not None and not self.public_url:
            tail = " | ".join(list(self._output)[-3:])[:400]
            raise RuntimeError(
                f"le tunnel {self.kind} s'est arrêté: {tail}")
        return self.public_url

    def stop(self):
        if self.proc and self.proc.poll() is None:
            _terminate_group(self.proc)
        self.proc = None


def _terminate_group(proc, grace_s=8):
    if proc.poll() is not None:
        return
    try:
        if os.name == "posix":
            os.killpg(os.getpgid(proc.pid), signal.SIGTERM)
        else:
            proc.terminate()
    except (OSError, ProcessLookupError):
        proc.terminate()
    try:
        proc.wait(timeout=grace_s)
        return
    except subprocess.TimeoutExpired:
        pass
    try:
        if os.name == "posix":
            os.killpg(os.getpgid(proc.pid), signal.SIGKILL)
        else:
            proc.kill()
    except (OSError, ProcessLookupError):
        proc.kill()
    try:
        proc.wait(timeout=5)
    except subprocess.TimeoutExpired:
        pass


def _free_port():
    with socket.socket() as sock:
        sock.bind(("127.0.0.1", 0))
        return sock.getsockname()[1]


# --------------------------------------------------------------------------
# Temporary server manager
# --------------------------------------------------------------------------

class TemporaryServer:
    """One temporary server session: download (consented) -> disposable
    sandboxed process -> local gateway -> optional host tunnel -> clean
    stop with no orphan process and no leftover runtime folder."""

    def __init__(self, base_dir=None, node="node", host_name="Hôte",
                 invite_code=None, host_code=None,
                 duration_s=DEFAULT_DURATION_S, tunnel_kind="none",
                 tunnel_command_text="", acknowledge_test_dev=False,
                 max_sessions=32, server_command=None):
        self.base_dir = Path(base_dir) if base_dir else default_base_dir()
        self.node = node
        self.host_name = host_name
        self.invite_code = invite_code or generate_code()
        self.host_code = host_code or generate_code()
        self.duration_s = max(1, min(int(duration_s), MAX_DURATION_S))
        self.tunnel_kind = tunnel_kind
        self.tunnel_command_text = tunnel_command_text
        self.acknowledge_test_dev = acknowledge_test_dev
        self.max_sessions = max_sessions
        # Test seam: a fake upstream command with {port}; production uses
        # the downloaded MIT server. Never set from the GUI.
        self.server_command = server_command
        self.proc = None
        self.gateway = None
        self.tunnel = None
        self.runtime_dir = None
        self.server_port = None
        self.started_at = None
        self.expires_at = None
        self.warnings = []
        self._timer = None
        self._lock = threading.Lock()
        self._stopped = True

    # -- lifecycle ----------------------------------------------------------
    def start(self, consent_download=False):
        with self._lock:
            if not self._stopped:
                raise RuntimeError("serveur déjà démarré")
            self._stopped = False
        try:
            return self._start(consent_download)
        except Exception:
            self.stop()
            raise

    def _start(self, consent_download):
        self.server_port = _free_port()
        if self.server_command:
            argv = [part.format(port=self.server_port)
                    for part in self.server_command]
            cwd = self.base_dir
            cwd.mkdir(parents=True, exist_ok=True)
            self.runtime_dir = cwd / f"runtime-{secrets.token_hex(4)}"
            self.runtime_dir.mkdir(parents=True, exist_ok=True)
        else:
            status = ensure_server_downloaded(
                self.base_dir, consent=consent_download, node=self.node)
            server_dir = Path(status["server_dir"])
            self.runtime_dir = (self.base_dir /
                                f"runtime-{secrets.token_hex(4)}")
            prepare_runtime(server_dir, self.runtime_dir, self.server_port)
            argv = [self.node, "--max-old-space-size=512",
                    "pokemon-showdown", "start", "--skip-build",
                    str(self.server_port)]
            cwd = self.runtime_dir
        env = _env_enfant({
            "HOME": str(self.runtime_dir),
            "TMPDIR": str(self.runtime_dir / "tmp"),
            "TEMP": str(self.runtime_dir / "tmp"),
            "TMP": str(self.runtime_dir / "tmp"),
            "NODE_ENV": "production"})
        (self.runtime_dir / "tmp").mkdir(parents=True, exist_ok=True)
        kwargs = {}
        if os.name == "posix":
            kwargs["start_new_session"] = True
            kwargs["preexec_fn"] = self._rlimits
        log_path = self.runtime_dir / "server.log"
        log_file = open(log_path, "ab")
        try:
            self.proc = subprocess.Popen(
                argv, cwd=cwd, env=env, stdout=log_file,
                stderr=subprocess.STDOUT, stdin=subprocess.DEVNULL,
                **kwargs)
        finally:
            log_file.close()
        self._wait_ready(log_path)
        self.gateway = Gateway(self.server_port, self.invite_code,
                               self.host_code, self.host_name,
                               self.max_sessions)
        self.gateway.start()
        self.started_at = time.time()
        self.expires_at = self.started_at + self.duration_s
        self._timer = threading.Timer(self.duration_s, self.stop)
        self._timer.daemon = True
        self._timer.start()
        if self.tunnel_kind != "none":
            self.tunnel = Tunnel(self.tunnel_kind, self.gateway.port,
                                 self.tunnel_command_text,
                                 self.acknowledge_test_dev)
            try:
                self.tunnel.start()
            except Exception:
                self.stop()
                raise
            if not self.tunnel.public_url:
                self.warnings.append(
                    "tunnel démarré mais aucune URL publique détectée dans "
                    "sa sortie; vérifiez l'outil de tunnel de l'hôte")
        return self.status()

    def _rlimits(self):
        try:
            import resource
            resource.setrlimit(resource.RLIMIT_CORE, (0, 0))
            resource.setrlimit(resource.RLIMIT_NOFILE, (1024, 1024))
            resource.setrlimit(resource.RLIMIT_FSIZE,
                               (64 * 1024 * 1024, 64 * 1024 * 1024))
            cpu = self.duration_s + 300
            resource.setrlimit(resource.RLIMIT_CPU, (cpu, cpu + 60))
        except Exception:
            pass

    def _wait_ready(self, log_path, timeout_s=90):
        deadline = time.time() + timeout_s
        while time.time() < deadline:
            if self.proc.poll() is not None:
                tail = ""
                try:
                    tail = log_path.read_text(
                        encoding="utf-8", errors="replace")[-800:]
                except OSError:
                    pass
                raise RuntimeError(
                    f"le serveur temporaire s'est arrêté au démarrage: {tail}")
            try:
                with socket.create_connection(
                        ("127.0.0.1", self.server_port), timeout=2):
                    return
            except OSError:
                time.sleep(0.25)
        raise RuntimeError("le serveur temporaire ne répond pas (délai)")

    def stop(self):
        with self._lock:
            if self._stopped and self.proc is None and self.gateway is None:
                return {"stopped": True, "already": True}
            self._stopped = True
        if self._timer:
            self._timer.cancel()
            self._timer = None
        if self.tunnel:
            self.tunnel.stop()
            self.tunnel = None
        if self.gateway:
            self.gateway.stop()
            self.gateway = None
        orphan = False
        if self.proc:
            _terminate_group(self.proc)
            orphan = self.proc.poll() is None
            self.proc = None
        runtime_removed = True
        if self.runtime_dir and Path(self.runtime_dir).exists():
            shutil.rmtree(self.runtime_dir, ignore_errors=True)
            runtime_removed = not Path(self.runtime_dir).exists()
        return {"stopped": True, "orphan_process": orphan,
                "runtime_removed": runtime_removed}

    def __enter__(self):
        return self

    def __exit__(self, *exc):
        self.stop()

    # -- reporting / moderation ---------------------------------------------
    def status(self):
        running = bool(self.proc and self.proc.poll() is None)
        local_url = (f"http://127.0.0.1:{self.gateway.port}/"
                     if self.gateway else None)
        return {
            "running": running,
            "local_url": local_url,
            "public_url": self.tunnel.public_url if self.tunnel else None,
            "tunnel": self.tunnel_kind,
            "invite_code": self.invite_code,
            "host_code": self.host_code,
            "host_name": self.host_name,
            "expires_at": (time.strftime(
                "%Y-%m-%dT%H:%M:%S", time.localtime(self.expires_at))
                if self.expires_at else None),
            "sessions": self.gateway.list_sessions() if self.gateway else [],
            "attribution": f"Serveur: {UPSTREAM_REPO} ({UPSTREAM_LICENCE}), "
                           "téléchargé localement, non inclus dans Forge. "
                           "Page de connexion originale Forge (pas le "
                           "client AGPL officiel).",
            "warnings": list(self.warnings),
            "note": "Sans tunnel, accessible seulement sur cette machine. "
                    "Avec tunnel, servi depuis cette machine via le tunnel "
                    "de l'hôte; aucun hébergement central, aucun port "
                    "ouvert sur le routeur, aucune IP maison exposée aux "
                    "invités (le fournisseur du tunnel voit le trafic).",
        }

    def disconnect_session(self, session_id):
        return bool(self.gateway and
                    self.gateway.disconnect_session(session_id))

    def ban_session(self, session_id):
        return bool(self.gateway and
                    self.gateway.ban_session_ip(session_id))


def main(argv=None):
    import argparse
    parser = argparse.ArgumentParser(
        description="Temporary self-hosted Showdown server (Forge)")
    parser.add_argument("--duration-min", type=int, default=120)
    parser.add_argument("--tunnel", default="none", choices=TUNNEL_KINDS)
    parser.add_argument("--tunnel-command", default="")
    parser.add_argument("--acknowledge-test-dev", action="store_true")
    parser.add_argument("--host-name", default="Hôte")
    parser.add_argument("--consent-download", action="store_true",
                        help="explicit consent to download the MIT server "
                             "on first run")
    args = parser.parse_args(argv)
    server = TemporaryServer(
        duration_s=args.duration_min * 60, tunnel_kind=args.tunnel,
        tunnel_command_text=args.tunnel_command,
        acknowledge_test_dev=args.acknowledge_test_dev,
        host_name=args.host_name)
    print(json.dumps(server.start(consent_download=args.consent_download),
                     ensure_ascii=False, indent=1), flush=True)
    try:
        while server.proc and server.proc.poll() is None:
            time.sleep(1)
    except KeyboardInterrupt:
        pass
    print(json.dumps(server.stop(), ensure_ascii=False))


if __name__ == "__main__":
    main()
