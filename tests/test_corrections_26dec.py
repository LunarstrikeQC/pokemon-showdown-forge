"""Regression tests for the 26 Dec 2026 comparative-test corrections."""
import json
import os
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path
from unittest import mock

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "src"))
import showdown_registry_core as core  # noqa: E402
import meta_tools  # noqa: E402


class RegistreTest(unittest.TestCase):
    def test_chercher_et_banque_lisent_la_liste(self):
        with tempfile.TemporaryDirectory() as tmp:
            liste = Path(tmp) / "usernames.txt"
            with mock.patch.object(core, "LISTE_PSEUDOS", liste):
                core.ajouter_pseudos("Alice, Bob")
                self.assertEqual(core.chercher_pseudo("ali"), ["Alice"])
                statut = core.banque()
                self.assertEqual(statut["pseudos"], 2)
                self.assertNotIn(None, statut.values())

    def test_coffre_suit_data_dir(self):
        with tempfile.TemporaryDirectory() as tmp:
            vault = Path(tmp) / "team-vault"
            with mock.patch.object(core, "TEAM_VAULT", vault):
                res = core.coffre_equipes("save", "Mon Équipe",
                                          "Pikachu @ Light Ball\n- Thunderbolt")
                self.assertTrue(str(vault) in res["saved"])
                self.assertEqual(core.coffre_equipes()["count"], 1)

    def test_cli_commande_inconnue_exit_2(self):
        out = subprocess.run(
            [sys.executable, str(ROOT / "src" / "showdown_registry_core.py"),
             "commande-inexistante"],
            capture_output=True, text=True, timeout=30)
        self.assertEqual(out.returncode, 2)
        self.assertIn("Commande inconnue", out.stderr)


class CalcTest(unittest.TestCase):
    def test_immunite_propre(self):
        if not (ROOT / "node_modules" / "@smogon" / "calc").exists():
            self.skipTest("@smogon/calc not installed")
        res = core.damage_calc("Pikachu", "Garchomp", "Thunderbolt")
        self.assertEqual(res["range"], [0, 0])
        self.assertTrue(res["immunite"])

    def test_move_invalide_erreur_claire(self):
        if not (ROOT / "node_modules" / "@smogon" / "calc").exists():
            self.skipTest("@smogon/calc not installed")
        res = core.damage_calc("Pikachu", "Charizard", "NotAMove")
        self.assertIn("Attaque inconnue", res["obstacle"])
        self.assertNotIn("node_modules", res["obstacle"])


class MetaTest(unittest.TestCase):
    def test_leads_jamais_zero_silencieux(self):
        cur = {"Great Tusk": {"usage": 0.27}, "Kingambit": {"usage": 0.20}}
        leads = meta_tools._leads_top(cur)
        self.assertGreater(leads[0]["poids"], 0)
        self.assertIn("estimation", leads[0]["source"])

    def test_archetypes_normalises(self):
        chaos = {"data": {
            "A": {"usage": 0.5, "Teammates": {"B": 1000}},
            "B": {"usage": 0.4, "Teammates": {"A": 900}}}}
        with mock.patch.object(meta_tools, "_chaos", return_value=chaos):
            out = meta_tools.meta_explorer("2026-11")
        total = sum(a["poids"] for a in out["archetypes_paires"])
        self.assertLessEqual(total, 1.0001)

    def test_vitesse_honnete_hors_top(self):
        tiers = {"plus_rapides": [["Regieleki", 200], ["Pikachu", 90]]}
        with mock.patch.object(core, "speed_tiers", return_value=tiers):
            out = meta_tools.speed_benchmarks("Snorlax")
            self.assertEqual(out["plus_rapides_que_lui"], [])
            self.assertIn("note_vitesse", out)
            out2 = meta_tools.speed_benchmarks("Pikachu")
            self.assertEqual(out2["vitesse_base"], 90)
            self.assertEqual(out2["plus_rapides_que_lui"],
                             [["Regieleki", 200]])


class MobilePrivacyTest(unittest.TestCase):
    def test_replay_prive_jamais_relais_ni_cache(self):
        app = (ROOT / "mobile" / "app.js").read_text(encoding="utf-8")
        self.assertNotIn("catch{text=await fetchPublicText", app)
        self.assertIn("looksPrivateReplayUrl", app)
        self.assertIn("never a relay or cache", app)
        # docs/ Pages copy must stay in sync with mobile/
        self.assertEqual(app, (ROOT / "docs" / "app.js").read_text(encoding="utf-8"))

    def test_serveur_choisi_honore(self):
        app = (ROOT / "mobile" / "app.js").read_text(encoding="utf-8")
        self.assertIn("replayHost()", app)


class ExtensionTest(unittest.TestCase):
    def test_manifests_sans_domaine_personnel(self):
        # 27 déc. 2026 : le domaine personnel Protocole X est retiré des
        # manifests publics (vie privée) ; les serveurs personnalisés
        # passent par la permission optionnelle générique.
        for browser in ("chrome", "firefox"):
            brut = (ROOT / "extension" / browser /
                    "manifest.json").read_text(encoding="utf-8")
            manifest = json.loads(brut)
            self.assertNotIn(".ts.net", brut, browser)
            self.assertIn("*://*/*",
                          manifest.get("optional_host_permissions", []),
                          browser)


if __name__ == "__main__":
    unittest.main()
