"""Offline tests: temporary self-hosted server (gateway, filtering,
download consent, tunnel rules, clean stop) + deep-analysis GUI helper.

A tiny fake upstream speaks just enough websocket/SockJS framing over a
real socket, so the gateway is proven end to end without the network.
The real MIT server proof is a manual/local run (see TEMP_SERVER.md),
not a unit test, because it needs the consented first-click download.
"""
import base64
import io
import json
import os
import secrets
import socket
import sys
import tempfile
import threading
import time
import unittest
import urllib.request
import zipfile
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "src"))
import temp_server as ts  # noqa: E402
import meta_tools  # noqa: E402


FAKE_UPSTREAM = r'''
import base64, hashlib, json, socket, struct, sys
port = int(sys.argv[1])
srv = socket.socket(); srv.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
srv.bind(("127.0.0.1", port)); srv.listen(8)
def read_exact(c, n):
    buf = b""
    while len(buf) < n:
        chunk = c.recv(n - len(buf))
        if not chunk: raise ConnectionError
        buf += chunk
    return buf
def read_frame(c):
    head = read_exact(c, 2); opcode = head[0] & 15
    masked = head[1] & 128; length = head[1] & 127
    if length == 126: length = struct.unpack(">H", read_exact(c, 2))[0]
    elif length == 127: length = struct.unpack(">Q", read_exact(c, 8))[0]
    mask = read_exact(c, 4) if masked else None
    payload = read_exact(c, length) if length else b""
    if mask: payload = bytes(b ^ mask[i % 4] for i, b in enumerate(payload))
    return opcode, payload
def send_frame(c, opcode, payload):
    if isinstance(payload, str): payload = payload.encode()
    head = bytearray([128 | opcode])
    if len(payload) < 126: head.append(len(payload))
    elif len(payload) < 65536:
        head.append(126); head += struct.pack(">H", len(payload))
    else:
        head.append(127); head += struct.pack(">Q", len(payload))
    c.sendall(bytes(head) + payload)
def handle(c):
    try:
        data = b""
        while b"\r\n\r\n" not in data: data += c.recv(4096)
        key = [l.split(":", 1)[1].strip() for l in data.decode().splitlines()
               if l.lower().startswith("sec-websocket-key")][0]
        accept = base64.b64encode(hashlib.sha1(
            (key + "258EAFA5-E914-47DA-95CA-C5AB0DC85B11").encode()).digest()).decode()
        c.sendall(("HTTP/1.1 101 Switching Protocols\r\nUpgrade: websocket\r\n"
                   "Connection: Upgrade\r\nSec-WebSocket-Accept: " + accept +
                   "\r\n\r\n").encode())
        send_frame(c, 1, "|challstr|4|fake")
        while True:
            opcode, payload = read_frame(c)
            if opcode == 8: return
            if opcode == 9:
                send_frame(c, 10, payload); continue
            send_frame(c, 1, "echo|" + payload.decode())
    except Exception:
        pass
    finally:
        c.close()
while True:
    conn, _ = srv.accept()
    threading.Thread(target=handle, args=(conn,), daemon=True).start()
'''.replace("threading", "threading")  # noqa: B018
FAKE_UPSTREAM = "import threading\n" + FAKE_UPSTREAM


class WsClient:
    def __init__(self, port, cookie=None, origin=None):
        self.sock = socket.create_connection(("127.0.0.1", port), timeout=5)
        key = base64.b64encode(secrets.token_bytes(16)).decode()
        lines = ["GET /showdown/websocket HTTP/1.1", f"Host: 127.0.0.1:{port}",
                 "Upgrade: websocket", "Connection: Upgrade",
                 f"Sec-WebSocket-Key: {key}", "Sec-WebSocket-Version: 13"]
        if cookie:
            lines.append(f"Cookie: {cookie}")
        if origin:
            lines.append(f"Origin: {origin}")
        self.sock.sendall(("\r\n".join(lines) + "\r\n\r\n").encode())
        data = b""
        while b"\r\n\r\n" not in data:
            chunk = self.sock.recv(4096)
            if not chunk:
                break
            data += chunk
        self.handshake = data.decode("utf-8", "replace")
        self.leftover = data.split(b"\r\n\r\n", 1)[1] if b"\r\n\r\n" in data else b""
        if self.leftover:
            self.sock = ts._BufferedSocket(self.sock, self.leftover)

    def send(self, message):
        ts.send_frame(self.sock, 1, message, mask=True)

    def recv_until(self, needle, timeout=5):
        self.sock.settimeout(timeout)
        seen = []
        deadline = time.time() + timeout
        while time.time() < deadline:
            opcode, payload = ts.read_frame(self.sock)
            text = payload.decode("utf-8", "replace")
            seen.append(text)
            if needle in text:
                return text, seen
        raise AssertionError(f"{needle!r} not received; saw {seen}")

    def close(self):
        try:
            ts.send_frame(self.sock, 8, b"", mask=True)
        except OSError:
            pass
        self.sock.close()


def http(port, path, payload=None, headers=None):
    url = f"http://127.0.0.1:{port}{path}"
    data = json.dumps(payload).encode() if payload is not None else None
    req = urllib.request.Request(url, data=data, headers={
        "Content-Type": "application/json", **(headers or {})})
    try:
        with urllib.request.urlopen(req, timeout=5) as resp:
            return resp.status, resp.read().decode(), resp.headers
    except urllib.error.HTTPError as e:
        return e.code, e.read().decode(), e.headers


class LockedConfig(unittest.TestCase):
    def test_security_settings_pinned(self):
        cfg = ts.locked_config_overrides(18099)
        for needle in ("exports.backdoor = false", "exports.consoleips = []",
                       "exports.repl = false", "exports.watchconfig = false",
                       "exports.bindaddress = '127.0.0.1'",
                       "exports.noguestsecurity = true",
                       "http://127.0.0.1:9/", "exports.port = 18099"):
            self.assertIn(needle, cfg)

    def test_prepare_runtime_strips_custom_plugins_and_locks_config(self):
        with tempfile.TemporaryDirectory() as d:
            base = Path(d)
            server = base / "server"
            (server / "config" / "chat-plugins").mkdir(parents=True)
            (server / "config" / "config-example.js").write_text(
                "exports.port = 8000;\n", encoding="utf-8")
            (server / "config" / "chat-plugins" / "evil.js").write_text("x", encoding="utf-8")
            (server / "config" / "chat-plugins" / "README.md").write_text("r", encoding="utf-8")
            (server / "logs").mkdir()
            (server / "logs" / "old.log").write_text("secret", encoding="utf-8")
            runtime = ts.prepare_runtime(server, base / "runtime", 18098)
            self.assertFalse(
                (runtime / "config" / "chat-plugins" / "evil.js").exists())
            self.assertFalse((runtime / "logs" / "old.log").exists())
            config = (runtime / "config" / "config.js").read_text(encoding="utf-8")
            self.assertIn("exports.backdoor = false", config)
            self.assertEqual(
                (runtime / "config" / "usergroups.csv").read_text(encoding="utf-8"), "")


class ClassifyMessage(unittest.TestCase):
    def test_guest_read_only(self):
        self.assertTrue(ts.classify_message("lobby|/join lobby", "guest")[0])
        self.assertFalse(ts.classify_message("lobby|bonjour", "guest")[0])
        self.assertFalse(
            ts.classify_message("|/challenge Bob, gen9ou", "guest")[0])
        self.assertFalse(ts.classify_message("|/trn Alice", "guest")[0])
        self.assertFalse(ts.classify_message("lobby|/search gen9ou",
                                             "guest")[0])

    def test_confirmed_can_chat_and_battle(self):
        self.assertTrue(ts.classify_message("lobby|bonjour", "confirmed")[0])
        self.assertTrue(ts.classify_message(
            "|/challenge Bob, gen9randombattle", "confirmed")[0])
        self.assertTrue(ts.classify_message(
            "battle-x|/choose move 1", "confirmed")[0])
        self.assertTrue(ts.classify_message("|/trn Alice", "confirmed")[0])

    def test_dangerous_blocked_for_everyone(self):
        for role in ("guest", "confirmed", "host"):
            self.assertFalse(ts.classify_message("|/eval 1+1", role)[0])
            self.assertFalse(ts.classify_message("lobby|>> process", role)[0])
            self.assertFalse(ts.classify_message("|/hotpatch chat", role)[0])

    def test_multiline_cannot_smuggle_blocked_command(self):
        self.assertFalse(ts.classify_message(
            "lobby|/join lobby\n/eval 1+1", "confirmed")[0])
        self.assertFalse(ts.classify_message(
            "lobby|/join lobby\nbonjour", "guest")[0])
        self.assertTrue(ts.classify_message(
            "lobby|/join lobby\n/roomlist", "guest")[0])

    def test_host_name_reserved(self):
        self.assertFalse(ts.classify_message(
            "|/trn Hôte", "confirmed", host_name="Hôte")[0])
        self.assertTrue(ts.classify_message(
            "|/trn Hôte", "host", host_name="Hôte")[0])


class DownloadConsent(unittest.TestCase):
    def _zip_bytes(self):
        buf = io.BytesIO()
        with zipfile.ZipFile(buf, "w") as zf:
            zf.writestr("pokemon-showdown-master/LICENSE",
                        "The MIT License (MIT)\nCopyright ...")
            zf.writestr("pokemon-showdown-master/package.json",
                        json.dumps({"name": "pokemon-showdown"}))
            zf.writestr("pokemon-showdown-master/config/config-example.js",
                        "exports.port = 8000;\n")
        return buf.getvalue()

    def test_no_download_without_consent(self):
        with tempfile.TemporaryDirectory() as d:
            with self.assertRaises(PermissionError):
                ts.ensure_server_downloaded(Path(d), consent=False)
            self.assertFalse((Path(d) / "server").exists())

    def test_consented_download_keeps_attribution(self):
        with tempfile.TemporaryDirectory() as d:
            calls = []

            def fake_fetch(url, timeout=120, cap=ts.MAX_ZIP_BYTES):
                calls.append(url)
                if "api.github.com" in url:
                    return json.dumps({"sha": "abc123"}).encode()
                return self._zip_bytes()
            status = ts.ensure_server_downloaded(
                Path(d), consent=True, _fetch=fake_fetch, _install=False)
            self.assertEqual(status["commit"], "abc123")
            self.assertIn("MIT", status["attribution"])
            self.assertTrue((Path(d) / "server" / "LICENSE").exists())
            self.assertTrue(any("abc123" in u for u in calls))

    def test_safe_extract_rejects_zip_slip(self):
        buf = io.BytesIO()
        with zipfile.ZipFile(buf, "w") as zf:
            zf.writestr("top/../evil.txt", "x")
        with tempfile.TemporaryDirectory() as d:
            with self.assertRaises(ValueError):
                ts.safe_extract_zip(buf.getvalue(), Path(d) / "out")


class TunnelRules(unittest.TestCase):
    def test_none_by_default(self):
        self.assertIsNone(ts.tunnel_command("none", 1234))

    def test_cloudflare_needs_test_dev_acknowledgement(self):
        with self.assertRaises(ValueError):
            ts.tunnel_command("cloudflare-quick", 1234)
        argv = ts.tunnel_command("cloudflare-quick", 1234,
                                 acknowledge_test_dev=True)
        self.assertIn("http://127.0.0.1:1234", argv)

    def test_host_account_tunnels_target_localhost_only(self):
        self.assertIn("127.0.0.1:1234", ts.tunnel_command("ngrok", 1234))
        self.assertEqual(ts.tunnel_command("tailscale-funnel", 1234),
                         ["tailscale", "funnel", "1234"])

    def test_custom_needs_port_placeholder_and_no_shell(self):
        with self.assertRaises(ValueError):
            ts.tunnel_command("custom", 1234, "mon-tunnel --local")
        argv = ts.tunnel_command("custom", 1234,
                                 "mon-tunnel --local 127.0.0.1:{port}")
        self.assertEqual(argv[-1], "127.0.0.1:1234")


def _socket_disponible():
    """WinError 10106 (WSAEPROVIDERFAILEDINIT) on some Windows runners:
    the socket provider itself fails to initialize before any bind, so
    no code under test can run. That is environmental, proven by this
    probe failing at socket creation; everywhere else tests run."""
    try:
        with socket.socket() as probe:
            probe.bind(("127.0.0.1", 0))
            probe.listen(1)
            port = probe.getsockname()[1]
            with socket.create_connection(("127.0.0.1", port), timeout=5):
                conn, _ = probe.accept()
                conn.close()
        # The fake upstream is a subprocess: prove sockets work there too.
        import subprocess
        out = subprocess.run(
            [sys.executable, "-c",
             "import socket; s=socket.socket(); s.bind(('127.0.0.1',0)); print('ok')"],
            capture_output=True, text=True, timeout=15)
        if out.returncode != 0 or "ok" not in out.stdout:
            return False, ("socket provider unavailable in subprocess: "
                           + (out.stderr or out.stdout).strip()[-200:])
        return True, ""
    except OSError as e:
        return False, f"socket provider unavailable in this environment: {e}"


_SOCKET_OK, _SOCKET_WHY = _socket_disponible()


@unittest.skipUnless(_SOCKET_OK, _SOCKET_WHY)
class GatewayEndToEnd(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        base = Path(self.tmp.name)
        fake = base / "fake_upstream.py"
        fake.write_text(FAKE_UPSTREAM, encoding="utf-8")
        self.server = ts.TemporaryServer(
            base_dir=base, host_name="Hôte", invite_code="invite-test",
            host_code="host-test", duration_s=600,
            server_command=[sys.executable, str(fake), "{port}"])
        self.status = self.server.start()
        self.port = self.server.gateway.port

    def tearDown(self):
        self.server.stop()
        self.tmp.cleanup()

    def test_page_and_health_served_locally(self):
        code, body, _ = http(self.port, "/")
        self.assertEqual(code, 200)
        self.assertIn("Mon serveur temporaire", body)
        self.assertIn("lecture seule", body)
        self.assertNotIn("http://", body.replace("http://127.0.0.1", ""))
        self.assertNotIn("https://", body)
        code, body, _ = http(self.port, "/health")
        self.assertEqual(json.loads(body)["ok"], True)
        self.assertTrue(self.status["local_url"].startswith(
            "http://127.0.0.1:"))
        self.assertIsNone(self.status["public_url"])

    def test_guest_blocked_confirmed_allowed_eval_blocked(self):
        guest = WsClient(self.port)
        self.assertIn("101", guest.handshake.splitlines()[0])
        guest.recv_until("challstr")
        guest.send("lobby|/join lobby")
        guest.recv_until("echo|lobby|/join lobby")
        guest.send("lobby|bonjour tout le monde")
        text, _ = guest.recv_until("popup")
        self.assertIn("lecture seule", text)
        guest.close()

        code, _, _ = http(self.port, "/confirm", {"code": "mauvais"})
        self.assertEqual(code, 403)
        code, body, headers = http(self.port, "/confirm",
                                   {"code": "invite-test"})
        self.assertEqual(code, 200)
        self.assertEqual(json.loads(body)["role"], "confirmed")
        cookie = headers.get("Set-Cookie").split(";")[0]
        player = WsClient(self.port, cookie=cookie)
        player.recv_until("challstr")
        player.send("|/trn Alice")
        player.recv_until("echo||/trn Alice")
        player.send("|/challenge Bob, gen9randombattle")
        player.recv_until("echo||/challenge Bob")
        player.send("|/trn Hôte")  # reserved to host code
        text, _ = player.recv_until("popup")
        self.assertIn("réservé", text)
        player.send("|/eval process.exit()")
        text, _ = player.recv_until("popup")
        self.assertIn("interdite", text)
        player.close()

    def test_cross_origin_websocket_refused(self):
        client = WsClient(self.port, origin="https://evil.example")
        self.assertIn("403", client.handshake.splitlines()[0])
        client.close()

    def test_host_moderation_disconnect(self):
        guest = WsClient(self.port)
        guest.recv_until("challstr")
        sessions = self.server.status()["sessions"]
        self.assertEqual(len(sessions), 1)
        self.assertTrue(self.server.disconnect_session(sessions[0]["id"]))
        guest.sock.settimeout(5)
        with self.assertRaises((ConnectionError, OSError)):
            while True:
                ts.read_frame(guest.sock)
        guest.close()

    def test_clean_stop_no_orphan_runtime_removed(self):
        proc = self.server.proc
        runtime = Path(self.server.runtime_dir)
        result = self.server.stop()
        self.assertTrue(result["stopped"])
        self.assertFalse(result["orphan_process"])
        self.assertIsNotNone(proc.poll())
        self.assertFalse(runtime.exists())
        # idempotent
        self.assertTrue(self.server.stop()["stopped"])


@unittest.skipUnless(_SOCKET_OK, _SOCKET_WHY)
class AutoStop(unittest.TestCase):
    def test_auto_stop_after_duration(self):
        with tempfile.TemporaryDirectory() as d:
            base = Path(d)
            fake = base / "fake_upstream.py"
            fake.write_text(FAKE_UPSTREAM, encoding="utf-8")
            server = ts.TemporaryServer(
                base_dir=base, duration_s=1,
                server_command=[sys.executable, str(fake), "{port}"])
            server.start()
            proc = server.proc
            deadline = time.time() + 10
            while time.time() < deadline and proc.poll() is None:
                time.sleep(0.2)
            self.assertIsNotNone(proc.poll(), "auto-stop did not kill server")
            server.stop()


class DeepAnalysisHelper(unittest.TestCase):
    LOG = ("|player|p1|Alice|\n|player|p2|Bob|\n|tier|[Gen 9] OU\n"
           "|switch|p1a: Pikachu|Pikachu, L100|100/100\n"
           "|switch|p2a: Charizard|Charizard, L100|100/100\n"
           "|turn|1\n|move|p1a: Pikachu|Thunderbolt|p2a: Charizard\n"
           "|faint|p2a: Charizard\n|win|Alice\n")

    def test_empty_pseudo_is_clear_error(self):
        result = meta_tools.analyse_profonde_interface("  ")
        self.assertIn("erreur", result)

    def test_missing_folder_is_clear_error(self):
        with tempfile.TemporaryDirectory() as d:
            result = meta_tools.analyse_profonde_interface(
                "Alice", Path(d) / "absent")
            self.assertIn("erreur", result)

    def test_real_folder_analysis(self):
        with tempfile.TemporaryDirectory() as d:
            (Path(d) / "replay1.log").write_text(self.LOG, encoding="utf-8")
            result = meta_tools.analyse_profonde_interface("Alice", d)
            self.assertEqual(result["parties_analysees"], 1)
            self.assertEqual(result["victoires"], 1)


class GuiWiring(unittest.TestCase):
    def test_buttons_present_in_app_source(self):
        app = (Path(__file__).resolve().parent.parent / "src" /
               "showdown_registry_app.py").read_text(encoding="utf-8")
        self.assertIn("Ouvrir mon serveur", app)
        self.assertIn("Analyse profonde des replays locaux", app)
        self.assertIn("onglet_serveur", app)


if __name__ == "__main__":
    unittest.main()
