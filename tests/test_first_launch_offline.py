import sys, tempfile, unittest
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "src"))
import first_launch
import translations as i18n


class FirstLaunchOffline(unittest.TestCase):
    def test_missing_or_corrupt_settings_show_wizard(self):
        with tempfile.TemporaryDirectory() as d:
            p = Path(d) / "settings.json"
            self.assertEqual(first_launch.load_settings(p), {})
            self.assertTrue(first_launch.needs_wizard({}))
            p.write_text("{not json", encoding="utf-8")
            self.assertEqual(first_launch.load_settings(p), {})

    def test_done_once_and_choices_persist(self):
        with tempfile.TemporaryDirectory() as d:
            p = Path(d) / "data" / "settings.json"
            done = first_launch.mark_done({}, language="fr", server="main")
            first_launch.save_settings(done, p)
            loaded = first_launch.load_settings(p)
            self.assertFalse(first_launch.needs_wizard(loaded))
            self.assertEqual((loaded["language"], loaded["server"]),
                             ("fr", "main"))

    def test_mark_done_keeps_existing_settings(self):
        s = first_launch.mark_done({"language": "ja", "other": 1})
        self.assertEqual(s["language"], "ja")
        self.assertEqual(s["other"], 1)
        self.assertTrue(s["first_launch_done"])

    def test_steps_and_replays_tab(self):
        self.assertEqual(first_launch.STEPS,
                         ("language", "server", "myserver", "username", "download"))
        self.assertEqual(first_launch.REPLAYS_TAB_INDEX, 3)
        self.assertEqual(first_launch.SERVER_TAB_INDEX, 9)

    def test_wizard_strings_in_all_8_languages(self):
        keys = [k for k in i18n.STRINGS if k.startswith("wizard_")]
        self.assertEqual(len(keys), 17)
        for key in keys:
            self.assertEqual(set(i18n.STRINGS[key]), set(i18n.LANGS), key)
            for lang in i18n.LANGS:
                self.assertTrue(i18n.t(key, lang).strip(), (key, lang))

    def test_env_override_path(self):
        import os
        old = os.environ.get("SHOWDOWN_SETTINGS_FILE")
        cible = Path(tempfile.gettempdir()) / "example-settings.json"
        os.environ["SHOWDOWN_SETTINGS_FILE"] = str(cible)
        try:
            # Compare Path objects: str() separators differ on Windows.
            self.assertEqual(first_launch.settings_path(), cible)
        finally:
            if old is None:
                del os.environ["SHOWDOWN_SETTINGS_FILE"]
            else:
                os.environ["SHOWDOWN_SETTINGS_FILE"] = old


if __name__ == "__main__":
    unittest.main(verbosity=2)
