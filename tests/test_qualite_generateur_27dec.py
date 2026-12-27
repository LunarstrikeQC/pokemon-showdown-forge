"""Qualité du générateur (27 déc. 2026) : cohérence de tier, sets
de qualité, anti-synergies, Tera renseigné, tiers affichés.

Régression : la team collée par Eric-Carl (Mareanie LC offensif +
Roaring Moon/Volcarona Uber + Oricorio Defog sur ses propres écrans
+ Mimikyu défensif sans Swords Dance) ne doit plus pouvoir sortir
d'un format tieré.
"""
import json
import pathlib
import subprocess
import unittest

ROOT = pathlib.Path(__file__).resolve().parent.parent
# Même convention que les autres tests moteur : sans @smogon/calc
# installé (clone frais sans npm install), on saute proprement au
# lieu d'échouer en ERR_MODULE_NOT_FOUND (CI rouge du 27 déc. 2026).
CALC_INSTALLE = (ROOT / "node_modules" / "@smogon" / "calc").exists()


def generer(format_id, seed=42, **kw):
    payload = {"format": format_id, "seed": seed, **kw}
    r = subprocess.run(
        ["node", "src/team-generator.mjs"], cwd=ROOT,
        input=json.dumps(payload), capture_output=True, text=True,
        timeout=120)
    assert r.returncode == 0, r.stderr
    return json.loads(r.stdout)


def especes(format_id, seeds=range(1, 9)):
    out = []
    for seed in seeds:
        out += generer(format_id, seed)["especes"]
    return out


@unittest.skipUnless(CALC_INSTALLE, "@smogon/calc not installed")
class QualiteGenerateurTest(unittest.TestCase):
    def test_pas_de_lc_nfe_en_ubers_ou_ou(self):
        for fmt in ("gen9ubers", "gen9ou"):
            noms = especes(fmt)
            for interdit in ("Mareanie", "Ducklett", "Vigoroth",
                             "Drilbur", "Gabite"):
                self.assertNotIn(interdit, noms, (fmt, interdit))

    def test_tiers_affiches_et_date(self):
        r = generer("gen9ubers")
        controles = "\n".join(r["controles"])
        self.assertIn("Tiers (données amont du", controles)
        self.assertTrue("Uber" in controles or "OU" in controles)

    def test_tera_toujours_renseigne_gen9(self):
        r = generer("gen9ou")
        self.assertEqual(r["paste"].count("Tera Type:"), 6)

    def test_pas_defog_sur_ecrans(self):
        for seed in range(1, 13):
            paste = generer("gen9ou", seed)["paste"]
            if "Defog" in paste or "Court Change" in paste:
                self.assertNotIn("Reflect", paste)
                self.assertNotIn("Light Screen", paste)
                self.assertNotIn("Aurora Veil", paste)

    def test_quatre_moves_toujours(self):
        for fmt in ("gen9ou", "gen9uu", "gen9championsbssregmd"):
            paste = generer(fmt)["paste"]
            self.assertEqual(paste.count("\n- "), 24)

    def test_impose_honore_meme_hors_tier(self):
        r = generer("gen9ubers", inclure=["Mareanie"])
        self.assertIn("Mareanie", r["especes"])


if __name__ == "__main__":
    unittest.main()
