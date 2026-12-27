"""Calc complet + analyse d'équipe expliquée (défauts signalés le
26 déc. 2026 : talent Guts/Cran absent du calculateur, analyse d'équipe
qui ne faisait que retourner l'équipe).

Valeurs chiffrées = référence @smogon/calc 0.12.0 calculée directement
avec l'API du paquet (calculate/Pokemon/Move/Field), pas recopiées de
notre pont. Sans la dépendance installée, les tests se sautent proprement
(CI sans npm install pour les tests Python)."""
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "src"))
import showdown_registry_core as core  # noqa: E402

CALC_INSTALLE = (ROOT / "node_modules" / "@smogon" / "calc").exists()

CONKELDURR = {"ability": "Guts", "status": "brn", "item": "Flame Orb",
              "nature": "Adamant", "evs": {"atk": 252}}
TOXAPEX = {"ability": "Regenerator", "nature": "Bold",
           "evs": {"hp": 252, "def": 252}}


@unittest.skipUnless(CALC_INSTALLE, "@smogon/calc not installed")
class CalcCompletTest(unittest.TestCase):
    def calc(self, atk, dfn, move, options=None, gen=9):
        res = core.damage_calc(atk, dfn, move, gen=gen, options=options)
        self.assertNotIn("obstacle", res, res)
        return res

    def test_guts_brule_applique(self):
        # Le cas signalé : Guts + brûlure = pas de baisse d'Attaque, +50 %.
        res = self.calc("Conkeldurr", "Toxapex", "Drain Punch",
                        {"attacker": CONKELDURR, "defender": TOXAPEX})
        self.assertEqual(res["range"], [57, 67])
        self.assertIn("Guts", res["desc"])
        self.assertEqual(res["attaquant"]["talent"], "Guts")

    def test_sans_guts_brule_beaucoup_moins(self):
        atk = dict(CONKELDURR, ability="Iron Fist")
        res = self.calc("Conkeldurr", "Toxapex", "Drain Punch",
                        {"attacker": atk, "defender": TOXAPEX})
        self.assertEqual(res["range"], [22, 27])

    def test_guts_sans_statut_pas_de_boost(self):
        atk = dict(CONKELDURR, status="")
        res = self.calc("Conkeldurr", "Toxapex", "Drain Punch",
                        {"attacker": atk, "defender": TOXAPEX})
        self.assertEqual(res["range"], [38, 45])

    def test_objet_choice_band(self):
        atk = dict(CONKELDURR, item="Choice Band")
        res = self.calc("Conkeldurr", "Toxapex", "Drain Punch",
                        {"attacker": atk, "defender": TOXAPEX})
        self.assertEqual(res["range"], [85, 101])

    def test_ecran_reflect_et_critique_lignore(self):
        base = {"attacker": CONKELDURR, "defender": TOXAPEX,
                "field": {"defenderSide": {"isReflect": True}}}
        self.assertEqual(self.calc("Conkeldurr", "Toxapex", "Drain Punch",
                                   base)["range"], [28, 33])
        crit = dict(base, crit=True)
        self.assertEqual(self.calc("Conkeldurr", "Toxapex", "Drain Punch",
                                   crit)["range"], [85, 101])

    def test_meteo_soleil_et_pluie(self):
        atk = {"nature": "Timid", "evs": {"spa": 252}}
        sun = self.calc("Charizard", "Venusaur", "Flamethrower",
                        {"attacker": atk, "field": {"weather": "Sun"}})
        rain = self.calc("Charizard", "Venusaur", "Flamethrower",
                         {"attacker": atk, "field": {"weather": "Rain"}})
        self.assertEqual(sun["range"], [390, 462])
        self.assertEqual(rain["range"], [128, 152])

    def test_terrain_electrique_et_tera(self):
        atk = {"item": "Light Ball", "evs": {"spa": 252}}
        terrain = self.calc("Pikachu", "Charizard", "Thunderbolt",
                            {"attacker": atk,
                             "field": {"terrain": "Electric"}})
        self.assertEqual(terrain["range"], [486, 572])
        tera = self.calc("Pikachu", "Charizard", "Thunderbolt",
                         {"attacker": dict(atk, teraType="Electric")})
        self.assertEqual(tera["range"], [500, 592])
        # Tera défensif Sol : immunité Électrik, proprement étiquetée.
        immune = self.calc("Pikachu", "Charizard", "Thunderbolt",
                           {"attacker": atk,
                            "defender": {"teraType": "Ground"}})
        self.assertEqual(immune["range"], [0, 0])
        self.assertTrue(immune["immunite"])

    def test_doubles_multi_cibles_reduit_spread(self):
        atk = {"nature": "Jolly", "evs": {"atk": 252}}
        singles = self.calc("Garchomp", "Toxapex", "Earthquake",
                            {"attacker": atk, "defender": TOXAPEX})
        doubles = self.calc("Garchomp", "Toxapex", "Earthquake",
                            {"attacker": atk, "defender": TOXAPEX,
                             "field": {"gameType": "Doubles"}})
        self.assertEqual(singles["range"], [176, 210])
        self.assertEqual(doubles["range"], [132, 156])

    def test_talent_defensif_multiscale_et_pv_actuels(self):
        atk = {"nature": "Adamant", "evs": {"atk": 252}}
        plein = self.calc("Dragonite", "Dragonite", "Dragon Claw",
                          {"attacker": atk,
                           "defender": {"ability": "Multiscale"}})
        entame = self.calc("Dragonite", "Dragonite", "Dragon Claw",
                           {"attacker": atk,
                            "defender": {"ability": "Multiscale",
                                         "curHPPercent": 31}})
        self.assertEqual(plein["range"], [153, 181])
        self.assertEqual(entame["range"], [306, 362])

    def test_boosts_et_niveau(self):
        boost = self.calc("Garchomp", "Toxapex", "Earthquake",
                          {"attacker": {"evs": {"atk": 252},
                                        "boosts": {"atk": 2}},
                           "defender": TOXAPEX})
        self.assertEqual(boost["range"], [350, 414])
        niv50 = self.calc("Pikachu", "Charizard", "Thunderbolt",
                          {"attacker": {"level": 50},
                           "defender": {"level": 50}})
        self.assertEqual(niv50["range"], [68, 84])

    def test_immunite_talent_levitate(self):
        res = self.calc("Garchomp", "Rotom-Wash", "Earthquake",
                        {"defender": {"ability": "Levitate"}})
        self.assertEqual(res["range"], [0, 0])
        self.assertTrue(res["immunite"])

    def test_erreurs_claires_jamais_silencieuses(self):
        for atk, dfn, move, options, fragment in [
                ("Conkeldurr", "Toxapex", "Drain Punch",
                 {"attacker": {"ability": "PasUnTalent"}}, "Talent"),
                ("Conkeldurr", "Toxapex", "Drain Punch",
                 {"attacker": {"item": "PasUnObjet"}}, "Objet"),
                ("Conkeldurr", "Toxapex", "Drain Punch",
                 {"attacker": {"status": "???"}}, "Statut"),
                ("Conkeldurr", "Toxapex", "Drain Punch",
                 {"field": {"weather": "Tempête"}}, "Météo"),
                ("Conkeldurr", "Toxapex", "Drain Punch",
                 {"attacker": {"evs": {"atk": 999}}}, "EVs"),
                ("PasUnPokemon", "Toxapex", "Drain Punch", None, "inconnu")]:
            res = core.damage_calc(atk, dfn, move, options=options)
            self.assertIn(fragment, res.get("obstacle", ""), res)
            self.assertNotIn("node_modules", res["obstacle"])


EQUIPE_TROUEE = """Charizard @ Heavy-Duty Boots
Ability: Blaze
EVs: 252 SpA / 4 SpD / 252 Spe
Timid Nature
- Flamethrower
- Air Slash
- Focus Blast
- Roost

Volcarona @ Heavy-Duty Boots
Ability: Flame Body
EVs: 252 SpA / 252 Spe
Timid Nature
- Quiver Dance
- Fiery Dance
- Bug Buzz
- Giga Drain

Talonflame @ Heavy-Duty Boots
Ability: Gale Wings
EVs: 252 Atk / 252 Spe
Jolly Nature
- Brave Bird
- Flare Blitz
- U-turn
- Roost

Moltres @ Heavy-Duty Boots
Ability: Flame Body
EVs: 248 HP / 252 Def
Bold Nature
- Flamethrower
- Hurricane
- Roost
- U-turn

Arcanine @ Leftovers
Ability: Intimidate
EVs: 252 HP / 252 Def
Impish Nature
- Flare Blitz
- Extreme Speed
- Morning Sun
- Will-O-Wisp

Cinderace @ Heavy-Duty Boots
Ability: Libero
EVs: 252 Atk / 252 Spe
Jolly Nature
- Pyro Ball
- U-turn
- Sucker Punch
- Court Change"""

EQUIPE_SOLIDE = """Great Tusk @ Leftovers
Ability: Protosynthesis
Tera Type: Steel
EVs: 252 HP / 252 Def / 4 SpD
Impish Nature
- Stealth Rock
- Rapid Spin
- Earthquake
- Knock Off

Gholdengo @ Choice Scarf
Ability: Good as Gold
EVs: 252 SpA / 4 SpD / 252 Spe
Timid Nature
- Make It Rain
- Shadow Ball
- Focus Blast
- Trick

Kingambit @ Leftovers
Ability: Supreme Overlord
EVs: 252 HP / 252 Atk / 4 SpD
Adamant Nature
- Swords Dance
- Kowtow Cleave
- Sucker Punch
- Iron Head

Dragapult @ Choice Band
Ability: Infiltrator
EVs: 252 Atk / 4 SpD / 252 Spe
Jolly Nature
- Dragon Darts
- Phantom Force
- U-turn
- Sucker Punch

Toxapex @ Black Sludge
Ability: Regenerator
EVs: 252 HP / 252 Def / 4 SpD
Bold Nature
- Toxic
- Recover
- Haze
- Surf

Corviknight @ Leftovers
Ability: Pressure
EVs: 248 HP / 252 Def / 8 SpD
Impish Nature
- Defog
- Roost
- U-turn
- Brave Bird"""

EQUIPE_LENTE = """Snorlax @ Leftovers
Ability: Thick Fat
EVs: 252 HP / 252 Def
Impish Nature
- Body Slam
- Rest
- Sleep Talk
- Curse

Slowbro @ Heavy-Duty Boots
Ability: Regenerator
EVs: 252 HP / 252 Def
Bold Nature
- Scald
- Slack Off
- Teleport
- Future Sight

Clodsire @ Leftovers
Ability: Unaware
EVs: 252 HP / 252 Def
Impish Nature
- Earthquake
- Toxic
- Recover
- Stealth Rock

Blissey @ Heavy-Duty Boots
Ability: Natural Cure
EVs: 252 HP / 252 Def
Bold Nature
- Soft-Boiled
- Seismic Toss
- Toxic
- Heal Bell

Ferrothorn @ Leftovers
Ability: Iron Barbs
EVs: 252 HP / 252 Def
Relaxed Nature
- Spikes
- Leech Seed
- Power Whip
- Gyro Ball

Toxapex @ Black Sludge
Ability: Regenerator
EVs: 252 HP / 252 Def
Bold Nature
- Toxic
- Recover
- Haze
- Surf"""


@unittest.skipUnless(CALC_INSTALLE, "@smogon/calc not installed")
class AnalyseEquipeTest(unittest.TestCase):
    def test_equipe_trouee_diagnostiquee(self):
        res = core.analyser_paste(EQUIPE_TROUEE)
        resume = res["resume"]
        # Pas un simple réaffichage : verdict + sections expliquées.
        for section in ("VERDICT", "CE QUI MARCHE", "CE QUI MARCHE MOINS",
                        "FAILLES", "SUGGESTIONS"):
            self.assertIn(section, resume)
        self.assertIn("Trou Eau", resume)
        self.assertIn("Trou Roche", resume)
        self.assertIn("6 Pokémon de type Feu", resume)
        self.assertEqual(res["pokemon"], 6)
        self.assertEqual(len(res["defense"]["Water"]["faibles"]), 6)
        self.assertEqual(res["defense"]["Water"]["resistent"], [])

    def test_equipe_solide_reconnue(self):
        res = core.analyser_paste(EQUIPE_SOLIDE)
        self.assertIn("Hazards des deux côtés", res["resume"])
        self.assertIn("Momentum", res["resume"])
        self.assertIn("Dragapult (421)", res["resume"])
        # Le trou Sol réel (3 faibles, 1 immunité) est signalé, pas inventé.
        self.assertIn("Trou Sol", res["resume"])

    def test_equipe_lente_sans_filet(self):
        res = core.analyser_paste(EQUIPE_LENTE)
        self.assertIn("Équipe lente sans filet", res["resume"])
        self.assertIn("Aucun retrait de hazards", res["resume"])
        self.assertIn("revenge killer", res["resume"])

    def test_parse_complet_evs_nature_tera(self):
        res = core.analyser_paste(
            "Tank (Great Tusk) (M) @ Leftovers\nAbility: Protosynthesis\n"
            "Tera Type: Steel\nEVs: 252 HP / 252 Def\nImpish Nature\n"
            "-Stealth Rock\n- Rapid Spin")
        s = res["sets"][0]
        self.assertEqual(s["espece"], "Great Tusk")
        self.assertEqual(s["tera"], "Steel")
        self.assertEqual(s["nature"], "Impish")
        self.assertIn("Stealth Rock", s["moves"])  # "-Move" sans espace

    def test_espece_inconnue_signalee(self):
        res = core.analyser_paste("PasUnPokemon @ Leftovers\n- Tackle")
        self.assertIn("inconnue", res["resume"])


if __name__ == "__main__":
    unittest.main()
