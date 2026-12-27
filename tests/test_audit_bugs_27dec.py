#!/usr/bin/env python3
"""Audit-bug fixes of 27 Dec 2026: each test proves one correction."""
import json
import os
import pathlib
import sys
import tempfile
import unittest

ROOT = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "src"))

import showdown_registry_core as core  # noqa: E402
import meta_tools  # noqa: E402
import translations  # noqa: E402
import version as forge_version  # noqa: E402

APP_SRC = (ROOT / "src" / "showdown_registry_app.py").read_text(encoding="utf-8")


class TestDashboardDoctrine(unittest.TestCase):
    def test_no_password_field_anywhere(self):
        self.assertNotIn("dashboard_password", APP_SRC)
        self.assertFalse(hasattr(core, "tableau_de_bord_compte"))
        self.assertFalse((ROOT / "src" / "account_dashboard.mjs").exists())
        for key in ("account_password", "connect_account", "account_hint"):
            self.assertNotIn(key, translations.STRINGS)

    def test_quick_connect_urls(self):
        self.assertEqual(core.url_serveur("main"),
                         "https://play.pokemonshowdown.com/")
        self.assertEqual(core.url_serveur("showdown"),
                         "https://play.pokemonshowdown.com/")
        self.assertEqual(core.url_serveur("example-side"),
                         "https://example-side.psim.us/")
        self.assertEqual(core.url_serveur("https://host.example:8443/"),
                         "https://host.example:8443/")
        self.assertIn("quick_connect_button", APP_SRC)


class TestVersionUnique(unittest.TestCase):
    def test_package_json_in_sync(self):
        pkg = json.loads((ROOT / "package.json").read_text(encoding="utf-8"))
        self.assertEqual(pkg["version"], forge_version.VERSION)

    def test_no_stale_user_agents(self):
        for f in (ROOT / "src").glob("*.*"):
            if f.suffix not in (".py", ".mjs") or f.name == "version.py":
                continue
            txt = f.read_text(encoding="utf-8", errors="replace")
            self.assertNotIn("PokemonShowdownForge/1.0", txt, f.name)
            self.assertNotIn("PokemonShowdownForge/1.2", txt, f.name)
        self.assertIn(forge_version.VERSION, core.UA)

    def test_downloader_date_not_hardcoded(self):
        txt = (ROOT / "src" / "ps_replay_downloader.py").read_text(encoding="utf-8")
        self.assertNotIn('"25-12-2026"', txt)


LOG_DEUX_CAMPS = """|player|p1|Alice|
|player|p2|Bob|
|tier|[Gen 9] OU
|poke|p1|Garchomp, M|
|poke|p2|Toxapex, F|
|switch|p1a: Garchomp|Garchomp, M|100/100
|switch|p2a: Toxapex|Toxapex, F|100/100
|move|p1a: Garchomp|Earthquake|p2a: Toxapex
|move|p2a: Toxapex|Recover|p2a: Toxapex
|-item|p1a: Garchomp|Choice Band
|-item|p2a: Toxapex|Black Sludge
|-ability|p1a: Garchomp|Rough Skin
|-ability|p2a: Toxapex|Regenerator
|win|Alice
"""


class TestScoutParCamp(unittest.TestCase):
    def test_parse_attribue_par_camp(self):
        parsed = core._parse_replay_log(LOG_DEUX_CAMPS)
        p1, p2 = parsed["par_camp"]["p1"], parsed["par_camp"]["p2"]
        self.assertEqual(dict(p1["moves"]), {"Earthquake": 1})
        self.assertEqual(dict(p2["moves"]), {"Recover": 1})
        self.assertEqual(p1["items"], ["Choice Band"])
        self.assertEqual(p2["items"], ["Black Sludge"])
        self.assertEqual(p1["abilities"], ["Rough Skin"])
        self.assertEqual(p2["abilities"], ["Regenerator"])

    def test_scout_ne_contamine_pas(self):
        rows = [{"id": "gen9ou-1", "format": "gen9ou",
                 "players": ["Alice", "Bob"], "private": False}]
        old_rows, old_fetch = core._replay_rows, core._fetch_replay_log
        core._replay_rows = lambda **kw: rows
        core._fetch_replay_log = lambda rid: LOG_DEUX_CAMPS
        try:
            res = core.scout_joueur("Alice")
        finally:
            core._replay_rows, core._fetch_replay_log = old_rows, old_fetch
        self.assertEqual(dict(res["moves"]), {"Earthquake": 1})
        self.assertEqual(dict(res["items_reveles"]), {"Choice Band": 1})
        self.assertEqual(dict(res["abilities_revelees"]), {"Rough Skin": 1})


class TestDataDirEtPlafonds(unittest.TestCase):
    def test_data_dir_jamais_relatif_cwd(self):
        self.assertTrue(core.DATA_DIR.is_absolute())
        self.assertEqual(core.BASE, core.DATA_DIR)
        self.assertNotEqual(str(core.DATA_DIR), "./data")

    def test_plafond_visible_analyse_locale(self):
        with tempfile.TemporaryDirectory() as td:
            root = pathlib.Path(td)
            for i in range(5):
                (root / f"r{i}.log").write_text(
                    "|player|p1|A|\n|player|p2|B|\n|win|A\n", encoding="utf-8")
            res = core.analyser_replays_locaux(root, maximum=2)
            self.assertEqual(res["fichiers_total"], 5)
            self.assertEqual(res["replays_analyses"], 2)
            self.assertTrue(res["tronque"])
            self.assertIn("plafond", res["note_plafond"])
            res2 = core.analyser_replays_locaux(root, maximum=50)
            self.assertFalse(res2["tronque"])

    def test_profonde_recursive_et_plafond_visible(self):
        with tempfile.TemporaryDirectory() as td:
            root = pathlib.Path(td)
            sub = root / "sous-dossier"
            sub.mkdir()
            for i in range(3):
                (sub / f"r{i}.log").write_text(LOG_DEUX_CAMPS, encoding="utf-8")
            res = meta_tools.analyse_replays_locaux_profonde(root, "Alice",
                                                             maximum=2)
            self.assertEqual(res["fichiers_total"], 3)  # récursif
            self.assertEqual(res["fichiers_lus"], 2)
            self.assertTrue(res["tronque"])
            self.assertIn("note_plafond", res)


class TestCoffre(unittest.TestCase):
    def test_pas_ecrasement_silencieux(self):
        with tempfile.TemporaryDirectory() as td:
            old = core.TEAM_VAULT
            core.TEAM_VAULT = pathlib.Path(td)
            try:
                r1 = core.coffre_equipes("save", "Mon équipe!", "Pikachu\n- Thunderbolt")
                self.assertTrue(r1["saved"])
                # Collision de nom sanitisé : même fichier, contenu différent.
                r2 = core.coffre_equipes("save", "Mon équipe?", "Charizard\n- Flamethrower")
                self.assertTrue(r2["conflit"])
                self.assertIsNone(r2["saved"])
                contenu = pathlib.Path(r1["saved"]).read_text(encoding="utf-8")
                self.assertIn("Pikachu", contenu)  # rien écrasé
                r3 = core.coffre_equipes("save", "Mon équipe?",
                                         "Charizard\n- Flamethrower",
                                         confirmer=True)
                self.assertTrue(r3["saved"])
                self.assertTrue(pathlib.Path(r3["sauvegarde_ancienne"]).exists())
                self.assertIn("Pikachu", pathlib.Path(
                    r3["sauvegarde_ancienne"]).read_text(encoding="utf-8"))
                r4 = core.coffre_equipes("save", "Mon équipe?",
                                         "Charizard\n- Flamethrower")
                self.assertTrue(r4["inchange"])
            finally:
                core.TEAM_VAULT = old


class TestInterface(unittest.TestCase):
    def test_outils_garde_plateforme(self):
        self.assertIn("def ouvrir_chemin", APP_SRC)
        self.assertIn("os.startfile", APP_SRC)      # Windows
        self.assertIn('"open"', APP_SRC)            # macOS
        self.assertIn('"xdg-open"', APP_SRC)        # Linux
        # xdg-open seulement dans la garde plateforme, jamais dans un bouton.
        self.assertEqual(APP_SRC.count('Popen(["xdg-open"'), 1)

    def test_calc_libelles_i18n(self):
        for key in ("calc_species", "calc_ability", "calc_item", "calc_level",
                    "calc_status", "calc_tera", "calc_curhp", "calc_move",
                    "calc_battle", "calc_weather", "calc_terrain",
                    "calc_crit", "calc_hits", "calc_example",
                    "quick_connect_button", "quick_connect_hint",
                    "quick_connect_opened"):
            for lang in translations.LANGS:
                self.assertNotEqual(translations.t(key, lang), key,
                                    f"{key}/{lang}")
        self.assertNotIn('text="Météo :"', APP_SRC)
        self.assertNotIn('("Espèce", "species"', APP_SRC)

    def test_doublons_meta_retires(self):
        self.assertNotIn("Probabilités / hax (ID de replay ci-dessus)", APP_SRC)
        self.assertNotIn("Page visuelle de partage", APP_SRC)
        self.assertEqual(APP_SRC.count("Analyse profonde des replays locaux"), 1)
        self.assertEqual(APP_SRC.count("Page de partage d'équipe (HTML)"), 1)

    def test_serveur_choisi_live_tournoi(self):
        self.assertIn('"--server", self.serveur_choisi()', APP_SRC)
        for name in ("live_battle.mjs", "tournament_live.mjs",
                     "collect_usernames.mjs"):
            txt = (ROOT / "src" / name).read_text(encoding="utf-8")
            self.assertIn("server_resolve.mjs", txt, name)
            self.assertNotIn("new WebSocket('wss://sim3.psim.us", txt, name)


if __name__ == "__main__":
    unittest.main()
