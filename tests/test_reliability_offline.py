"""Reliability phase, fully offline: resumable replay downloads (simulated
cut, then resume without re-downloading) and the read-only update check."""
import argparse
import json
import sys
import tempfile
import unittest
import urllib.error
import zipfile
from pathlib import Path
from unittest import mock

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "src"))
import ps_replay_downloader as dl  # noqa: E402
import update_check as uc  # noqa: E402

ROWS = {
    "aliceexample": ["gen9ou-111", "gen9ou-222"],
    "bobexample": ["gen9ou-222", "gen9ou-333"],          # 222 = same battle
    "carolexample": ["gen9ou-444", "gen9ou-555"],        # 555 = same content as 111
}
BODIES = {
    "gen9ou-111": b"|turn|1\n|win|aliceexample\n",
    "gen9ou-222": b"|turn|2\n|win|bobexample\n",
    "gen9ou-333": b"|turn|3\n|win|bobexample\n",
    "gen9ou-444": b"|turn|4\n|win|carolexample\n",
    "gen9ou-555": b"|turn|1\n|win|aliceexample\n",       # duplicate content
}


def fake_fetch_factory(calls, cut_on=None):
    def fake_fetch(url, timeout=20):
        calls.append(url)
        if "search.json" in url:
            user = url.split("user=")[1].split("&")[0]
            rows = [{"id": rid, "format": "gen9ou",
                     "players": [user, "opponentexample"], "rating": 1000}
                    for rid in ROWS[user]]
            return 200, json.dumps(rows).encode()
        rid = url.rsplit("/", 1)[1].removesuffix(".log")
        if rid == cut_on:  # simulated cut: server says stop, right now
            raise urllib.error.HTTPError(url, 429, "too many", {}, None)
        return 200, BODIES[rid]
    return fake_fetch


class ResumeAfterCut(unittest.TestCase):
    def run_job(self, tmp, calls, cut_on=None, users=None):
        events = []
        with mock.patch.object(dl, "fetch", fake_fetch_factory(calls, cut_on)):
            manifest = dl.verify_all_zip(
                users or list(ROWS), Path(tmp) / "out.zip", Path(tmp) / "replays",
                workers=1, rate=10.0, progress=lambda **kw: events.append(kw))
        return manifest, events

    def test_cut_then_resume_never_redownloads(self):
        with tempfile.TemporaryDirectory() as tmp:
            calls1 = []
            m1, _ = self.run_job(tmp, calls1, cut_on="gen9ou-333")
            self.assertEqual(m1["stopped"], "HTTP 429")  # immediate stop kept
            ckpt = Path(tmp) / "replays" / "download-resume-state.json"
            self.assertTrue(ckpt.exists())               # visible checkpoint
            state = json.loads(ckpt.read_text(encoding="utf-8"))
            self.assertEqual(state["status"], "stopped")
            self.assertEqual(sorted(state["checked_users"]), sorted(ROWS))
            self.assertEqual(sorted(state["seen"]), sorted(BODIES))
            self.assertTrue((Path(tmp) / "replays" / "gen9ou-111.log").exists())
            self.assertFalse((Path(tmp) / "replays" / "gen9ou-333.log").exists())
            # A half-written leftover must never count as complete.
            (Path(tmp) / "replays" / "gen9ou-444.log.part").write_bytes(b"half")

            calls2 = []
            m2, events2 = self.run_job(tmp, calls2)
            reprise = [e for e in events2 if e.get("phase") == "reprise"]
            self.assertEqual(len(reprise), 1)
            self.assertEqual(reprise[0]["users_already_checked"], 3)
            self.assertEqual(reprise[0]["files_already_present"], 2)
            # No re-search of checked users, no re-download of files on disk.
            self.assertFalse(any("search.json" in u for u in calls2), calls2)
            self.assertFalse(any("gen9ou-111" in u or "gen9ou-222" in u
                                 for u in calls2), calls2)
            self.assertTrue(any("gen9ou-333" in u for u in calls2))
            self.assertTrue(any("gen9ou-444" in u for u in calls2))
            self.assertIsNone(m2["stopped"])
            self.assertTrue(m2["reprise"]["resumed"])
            # Dedup preserved across the cut: 555 has 111's content.
            with zipfile.ZipFile(Path(tmp) / "out.zip") as z:
                names = z.namelist()
            self.assertIn("replays/gen9ou-111.log", names)
            self.assertIn("replays/gen9ou-444.log", names)
            self.assertNotIn("replays/gen9ou-555.log", names)
            self.assertNotIn("download-resume-state.json", names)
            state2 = json.loads(ckpt.read_text(encoding="utf-8"))
            self.assertEqual(state2["status"], "complete")

            # A completed job re-run starts fresh (new replays can appear)
            # but still reuses every file already on disk.
            calls3 = []
            m3, events3 = self.run_job(tmp, calls3)
            self.assertFalse(m3["reprise"]["resumed"])
            self.assertTrue(any("search.json" in u for u in calls3))
            self.assertFalse(any(u.endswith(".log") for u in calls3), calls3)

    def test_different_job_does_not_resume(self):
        with tempfile.TemporaryDirectory() as tmp:
            self.run_job(tmp, [], cut_on="gen9ou-333")
            calls = []
            m, _ = self.run_job(tmp, calls, users=["aliceexample"])
            self.assertFalse(m["reprise"]["resumed"])
            self.assertTrue(any("search.json" in u for u in calls))

    def test_batch_state_survives_cut(self):
        with tempfile.TemporaryDirectory() as tmp:
            users_file = Path(tmp) / "users.txt"
            users_file.write_text("aliceexample\nbobexample\n", encoding="utf-8")
            args = argparse.Namespace(
                users_file=str(users_file), state=str(Path(tmp) / "state.json"),
                out=str(Path(tmp) / "replays"), per_user=5, global_cap=0,
                max_users=0, pause=0, dry_run=False, analyse_dir=None)
            fetched = []

            def search_cut(user, cap):
                if user == "bobexample":
                    raise urllib.error.HTTPError("x", 403, "blocked", {}, None)
                return [{"id": "gen9ou-111"}]

            def fetch_ok(url, timeout=20):
                fetched.append(url)
                return 200, BODIES["gen9ou-111"]

            with mock.patch.object(dl, "search", search_cut), \
                    mock.patch.object(dl, "fetch", fetch_ok):
                dl.batch(args)
            state = json.loads((Path(tmp) / "state.json").read_text(encoding="utf-8"))
            self.assertEqual(state["resume"]["status"], "stopped")
            self.assertEqual(state["seen_ids"], ["gen9ou-111"])

            fetched.clear()
            with mock.patch.object(
                    dl, "search",
                    lambda user, cap: [{"id": "gen9ou-111"}]), \
                    mock.patch.object(dl, "fetch", fetch_ok):
                dl.batch(args)
            self.assertEqual(fetched, [])  # already-seen replay not re-fetched


class UpdateCheck(unittest.TestCase):
    def fetch_returning(self, payload, status=200):
        return lambda url, timeout: (status, json.dumps(payload).encode())

    def test_version_parsing_and_comparison(self):
        self.assertEqual(uc.compare_versions("1.0.0", "v1.0.1"), -1)
        self.assertEqual(uc.compare_versions("1.0", "1.0.0"), 0)
        self.assertEqual(uc.compare_versions("2.0.0", "1.9.9"), 1)
        self.assertEqual(uc.compare_versions("1.0.0-beta.1", "1.0.0"), -1)
        self.assertIsNone(uc.compare_versions("banana", "1.0.0"))

    def test_update_available_is_read_only(self):
        res = uc.check_for_update(current="1.0.0", fetch=self.fetch_returning(
            {"tag_name": "v1.1.0", "name": "1.1.0",
             "html_url": "https://github.com/LunarstrikeQC/"
                         "showdown-registry-toolkit/releases/tag/v1.1.0",
             "published_at": "2027-01-01T00:00:00Z"}))
        self.assertEqual(res["status"], "update_available")
        self.assertTrue(res["update_available"])
        self.assertFalse(res["auto_download"])
        self.assertIn("/releases/tag/v1.1.0", res["release_url"])
        self.assertIn("Nothing was downloaded", uc.describe(res))

    def test_up_to_date_and_ahead(self):
        same = uc.check_for_update(current="1.0.0", fetch=self.fetch_returning(
            {"tag_name": "v1.0.0", "html_url": "https://example.org/r"}))
        self.assertEqual(same["status"], "up_to_date")
        ahead = uc.check_for_update(current="1.2.0", fetch=self.fetch_returning(
            {"tag_name": "v1.0.0", "html_url": "https://example.org/r"}))
        self.assertEqual(ahead["status"], "ahead")

    def test_network_failure_is_silent_and_honest(self):
        def offline(url, timeout):
            raise urllib.error.URLError("no route")
        res = uc.check_for_update(current="1.0.0", fetch=offline)
        self.assertEqual(res["status"], "unknown")
        self.assertFalse(res["update_available"])
        self.assertIn("Could not check", uc.describe(res))

    def test_http_error_and_garbage_are_unknown(self):
        res = uc.check_for_update(current="1.0.0",
                                  fetch=self.fetch_returning({}, status=403))
        self.assertEqual(res["status"], "unknown")
        self.assertIn("403", res["reason"])
        res = uc.check_for_update(current="1.0.0", fetch=self.fetch_returning(
            {"tag_name": "not-a-version"}))
        self.assertEqual(res["status"], "unknown")

    def test_current_version_matches_package(self):
        pkg = json.loads((Path(__file__).resolve().parent.parent
                          / "package.json").read_text(encoding="utf-8"))
        self.assertEqual(uc.current_version(), pkg["version"])


class InstallerMetadata(unittest.TestCase):
    def test_deb_control_version_is_interpolated(self):
        # Regression guard: the rename shipped a literal "Version: {VERSION}"
        # in the .deb control file (missing f-string prefix), caught by a
        # local dpkg-deb smoke build.
        src = (Path(__file__).resolve().parent.parent
               / "installers" / "build_native_installers.py").read_text(encoding="utf-8")
        self.assertNotIn('"Conflicts:', src.replace('f"Conflicts:', ""))
        self.assertIn('f"Conflicts: showdown-toolkit', src)


if __name__ == "__main__":
    unittest.main()
