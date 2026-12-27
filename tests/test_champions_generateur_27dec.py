"""Analyseur Champions + générateur de teams (chantier du 27 déc. 2026).

Défauts corrigés : SP Champions lus comme des EV (vitesses fausses),
Méga-Golisopod analysé sous sa forme de base, Grosses Bottes suggérées
alors qu'elles n'existent pas dans Champions, Pouvoir Antique classé
« setup ». Détection automatique du format + forçage manuel dans les
deux sens. Générateur : légalité par format/critères, toutes surfaces.
Sans @smogon/calc installé, les tests moteur se sautent proprement.
"""
import json
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "src"))
import showdown_registry_core as core  # noqa: E402

CALC_INSTALLE = (ROOT / "node_modules" / "@smogon" / "calc").exists()

# Équipe Champions BSS Reg M-D (le cas réel du 27 déc. 2026).
TEAM_CHAMPIONS = """Garchomp @ Focus Sash
Ability: Rough Skin
Level: 50
EVs: 2 HP / 32 Atk / 32 Spe
Adamant Nature
- Stealth Rock
- Earthquake
- Outrage
- Rock Tomb

Primarina @ Assault Vest
Ability: Torrent
Level: 50
EVs: 32 HP / 20 Def / 14 SpA
Modest Nature
- Moonblast
- Sparkling Aria
- Aqua Jet
- Flip Turn

Latios @ Choice Scarf
Ability: Levitate
Level: 50
EVs: 2 HP / 32 SpA / 32 Spe
Modest Nature
- Luster Purge
- Draco Meteor
- Aura Sphere
- Trick

Golisopod @ Golisopite
Ability: Emergency Exit
Level: 50
EVs: 32 HP / 32 Atk / 2 SpD
Adamant Nature
- Swords Dance
- Leech Life
- Iron Head
- Sucker Punch

Regieleki @ Choice Specs
Ability: Transistor
Level: 50
EVs: 20 HP / 32 SpA / 14 Spe
Modest Nature
- Thunderbolt
- Volt Switch
- Electroweb
- Ancient Power

Rotom-Heat @ Leftovers
Ability: Levitate
Level: 50
EVs: 32 HP / 32 Def / 2 SpD
Bold Nature
- Overheat
- Volt Switch
- Will-O-Wisp
- Pain Split
"""

TEAM_GEN9 = """Great Tusk @ Heavy-Duty Boots
Ability: Protosynthesis
Tera Type: Steel
EVs: 252 HP / 252 Def / 4 SpD
Impish Nature
- Stealth Rock
- Rapid Spin
- Earthquake
- Knock Off

Kingambit @ Black Glasses
Ability: Supreme Overlord
Tera Type: Dark
EVs: 252 HP / 252 Atk / 4 SpD
Adamant Nature
- Swords Dance
- Kowtow Cleave
- Sucker Punch
- Iron Head
"""


def par_espece(res):
    return {s["espece"]: s for s in res["sets"]}


@unittest.skipUnless(CALC_INSTALLE, "@smogon/calc not installed")
class AnalyseurChampionsTest(unittest.TestCase):
    def test_detection_auto_champions_et_vitesses_sp(self):
        res = core.analyser_paste(TEAM_CHAMPIONS)
        self.assertIn("Pokémon Champions BSS Reg M-D", res["resume"])
        self.assertIn("détecté automatiquement", res["resume"])
        sets = par_espece(res)
        # SP niveau 50 : Regieleki Modest 14 SP = 234 (pas 222 en EV),
        # Latios Modest 32 SP = 162, Garchomp Adamant 32 SP = 154.
        self.assertEqual(sets["Regieleki"]["vitesse_finale"], 234)
        self.assertEqual(sets["Latios"]["vitesse_finale"], 162)
        self.assertEqual(sets["Garchomp"]["vitesse_finale"], 154)

    def test_mega_golisopod_forme_reelle(self):
        res = core.analyser_paste(TEAM_CHAMPIONS)
        g = par_espece(res)["Golisopod"]
        self.assertEqual(g["formeMega"], "Golisopod-Mega")
        self.assertEqual(g["types"], ["Bug", "Steel"])
        self.assertIn("Golisopod-Mega", res["resume"])
        self.assertIn("Tough Claws", res["resume"])

    def test_pas_de_bottes_ni_setup_aleatoire(self):
        res = core.analyser_paste(TEAM_CHAMPIONS)
        suggestions = res["resume"].split("SUGGESTIONS")[-1]
        # Les Bottes ne sont jamais suggérées comme objet : seule mention
        # permise, dire qu'elles n'existent pas dans Champions.
        self.assertNotIn("Heavy-Duty Boots", suggestions)
        if "Grosses Bottes" in suggestions:
            self.assertIn("n'existent pas dans Champions", suggestions)
        self.assertIn("pas un plan de setup", res["resume"])

    def test_detection_auto_classique(self):
        res = core.analyser_paste(TEAM_GEN9)
        self.assertIn("détecté automatiquement", res["resume"])
        self.assertNotIn("FORMAT ANALYSÉ — Pokémon Champions",
                         res["resume"])

    def test_forcage_classique_sur_paste_champions(self):
        res = core.analyser_paste(TEAM_CHAMPIONS, format="classique")
        self.assertIn("choisi manuellement", res["resume"])
        # Lecture EV : Regieleki retombe sous sa vraie vitesse SP.
        self.assertLess(par_espece(res)["Regieleki"]["vitesse_finale"], 234)

    def test_forcage_champions_sur_paste_gen9(self):
        res = core.analyser_paste(TEAM_GEN9, format="champions")
        self.assertIn("Pokémon Champions BSS Reg M-D", res["resume"])
        self.assertIn("choisi manuellement", res["resume"])
        # EV 252, niveau absent/100, Tera, Bottes : avertissements attendus.
        self.assertIn("Heavy-Duty Boots", res["resume"])
        self.assertTrue(res["avertissements"])


@unittest.skipUnless(CALC_INSTALLE, "@smogon/calc not installed")
class GenerateurTest(unittest.TestCase):
    def assert_legale(self, res, champions):
        self.assertEqual(len(res["especes"]), 6)
        self.assertEqual(len(set(res["especes"])), 6)
        items = [l.split("@", 1)[1].strip()
                 for l in res["paste"].splitlines() if " @ " in l]
        self.assertEqual(len(items), 6)
        self.assertEqual(len(set(items)), 6, items)
        self.assertNotIn("NON", " ".join(res["controles"]))
        if champions:
            self.assertNotIn("Heavy-Duty Boots", items)
            self.assertIn("Level: 50", res["paste"])

    def test_champions_aleatoire_et_archetypes(self):
        for arch in ("aleatoire", "balance", "offense", "stall",
                     "pluie", "soleil", "sable"):
            res = core.generer_team(format="champions", archetype=arch,
                                    seed=42)
            self.assert_legale(res, champions=True)

    def test_gen9ou(self):
        res = core.generer_team(format="gen9ou", archetype="offense",
                                exclure_types=["Fairy"], seed=9)
        self.assert_legale(res, champions=False)

    def test_criteres_inclure_mega(self):
        res = core.generer_team(format="champions", archetype="balance",
                                inclure=["Golisopod"], mega="requise",
                                seed=3)
        self.assertIn("Golisopod", res["especes"])
        self.assertIn("Golisopite", res["paste"])
        self.assert_legale(res, champions=True)

    def test_mega_interdite(self):
        res = core.generer_team(format="champions", archetype="stall",
                                mega="interdite", seed=11)
        self.assertIn("Méga-pierres : 0", " ".join(res["controles"]))
        self.assert_legale(res, champions=True)

    def test_seed_reproductible_et_verdict(self):
        a = core.generer_team(seed=7)
        b = core.generer_team(seed=7)
        self.assertEqual(a["paste"], b["paste"])
        self.assertIn("FORMAT ANALYSÉ", a["resume"])


class SurfacesTest(unittest.TestCase):
    """Même fonction partout : app, PWA (docs+mobile), extension propre."""

    def test_pwa_bouton_generateur_et_selecteur(self):
        for dossier in ("docs", "mobile"):
            html = (ROOT / dossier / "index.html").read_text("utf-8")
            self.assertIn('id="generateTeam"', html)
            self.assertIn("Générer une team", html)
            self.assertIn('id="teamFormat"', html)
            self.assertTrue((ROOT / dossier / "team-forge.js").exists())
            js = (ROOT / dossier / "app.js").read_text("utf-8")
            self.assertIn("genererTeam", js)
            self.assertIn("FORMATS_GENERATEUR", js)
            self.assertIn("analyserReplay", js)
            self.assertIn("analyserEquipe", js)

    def test_app_bouton_generateur_et_selecteur(self):
        app = (ROOT / "src" / "showdown_registry_app.py").read_text("utf-8")
        self.assertIn("Générer une team", app)
        self.assertIn("Pokémon Champions BSS Reg M-D", app)
        self.assertIn("core.generer_team", app)

    def test_extension_sans_domaine_personnel(self):
        for navigateur in ("chrome", "firefox"):
            brut = (ROOT / "extension" / navigateur /
                    "manifest.json").read_text("utf-8")
            json.loads(brut)  # JSON valide
            self.assertNotIn(".ts.net", brut)
            self.assertNotIn("tailnet", brut)


if __name__ == "__main__":
    unittest.main()
