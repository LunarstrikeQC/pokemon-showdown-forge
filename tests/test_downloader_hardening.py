import gzip
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "src"))
import ps_replay_downloader as dl  # noqa: E402


class DownloaderHardening(unittest.TestCase):
    def test_safe_replay_id_accepts_showdown_ids(self):
        self.assertEqual(dl.safe_replay_id("gen9ou-1234567890"), "gen9ou-1234567890")
        self.assertEqual(
            dl.safe_replay_id("smogtours-gen9ou-848004"), "smogtours-gen9ou-848004")

    def test_safe_replay_id_rejects_path_traversal(self):
        for bad in ("../etc/passwd", "a/b", "a\\b", "..", "", None,
                    "gen9ou-1.log", "-leading", "trailing-", "UPPER-1"):
            self.assertIsNone(dl.safe_replay_id(bad), bad)

    def test_gunzip_roundtrip(self):
        data = gzip.compress(b"|turn|1\n")
        out = dl._maybe_gunzip({"Content-Encoding": "gzip"}, data)
        self.assertEqual(out, b"|turn|1\n")

    def test_gunzip_passthrough_plain(self):
        self.assertEqual(dl._maybe_gunzip({}, b"plain"), b"plain")
        self.assertEqual(
            dl._maybe_gunzip({"Content-Encoding": "gzip"}, b"not gzip"),
            b"not gzip")

    def test_rate_ceiling_is_responsible(self):
        self.assertLessEqual(dl.MAX_RATE, 10.0)


if __name__ == "__main__":
    unittest.main()
