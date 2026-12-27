"""Générateur tous formats + extraction replay (27 déc. 2026).

Cas d'Eric-Carl : la team Gen 9 OU générée avait été rejetée
(Alakazam absent Gen 9, Volcarona Uber, Scald transféré). Ces tests
verrouillent la légalité par construction et l'honnêteté
connu/inféré de l'extraction de replay.
"""
import json
import pathlib
import subprocess
import unittest

ROOT = pathlib.Path(__file__).resolve().parent.parent
SRC = ROOT / "src"


def node_bridge(script, payload):
    out = subprocess.run(
        ["node", str(SRC / script)],
        input=json.dumps(payload), capture_output=True, text=True,
        timeout=60)
    return out


@unittest.skipUnless((ROOT / "node_modules" / "@smogon" / "calc").exists(),
                     "@smogon/calc absent")
class GenerateurTousFormatsTest(unittest.TestCase):
    def generer(self, **kw):
        out = node_bridge("team-generator.mjs", kw)
        self.assertEqual(out.returncode, 0, out.stderr)
        return json.loads(out.stdout)

    def test_liste_formats_complete(self):
        out = node_bridge("team-generator.mjs", {"listeFormats": True})
        self.assertEqual(out.returncode, 0, out.stderr)
        formats = json.loads(out.stdout)["formats"]
        self.assertGreaterEqual(len(formats), 340)
        types = {f["type"] for f in formats}
        self.assertEqual(types, {"team", "random", "exclu"})
        for f in formats:
            self.assertTrue(f["section"], f)
            if f["type"] != "team":
                self.assertTrue(f["raison"], f)

    def test_cas_eric_carl_gen9ou(self):
        for seed in (1, 42, 777):
            r = self.generer(format="gen9ou", seed=seed,
                             archetype="offense")
            self.assertNotIn("Alakazam", r["especes"])
            self.assertNotIn("Volcarona", r["especes"])
            self.assertNotIn("- Scald", r["paste"].split("Toxapex")[1]
                             .split("\n\n")[0] if "Toxapex" in r["paste"]
                             else "")
            self.assertEqual(len(r["especes"]), 6)
            self.assertEqual(len(set(r["especes"])), 6)

    def test_alias_retrocompat(self):
        r = self.generer(format="champions", seed=42)
        self.assertEqual(r["format"], "gen9championsbssregmd")
        self.assertEqual(r["formatAnalyse"], "champions")
        self.assertIn("Level: 50", r["paste"])
        r = self.generer(format="gen9ou", seed=42)
        self.assertEqual(r["formatAnalyse"], "classique")

    def test_familles_de_formats(self):
        cas = {
            "gen1ou": 6, "gen9lc": 6, "gen9monotype": 6,
            "gen9doublesou": 6, "gen9championsvgc2026regmd": 6,
            "gen9nationaldex": 6, "gen91v1": 3, "gen92v2doubles": 4,
            "gen9uu": 6, "gen8ou": 6, "gen7ou": 6, "gen9cap": 6,
            "gen9anythinggoes": 6, "gen9metronomebattle": 2,
        }
        for fmt, taille in cas.items():
            r = self.generer(format=fmt, seed=42)
            self.assertEqual(len(r["especes"]), taille, fmt)
            self.assertTrue(r["controles"], fmt)

    def test_monotype_type_commun(self):
        r = self.generer(format="gen9monotype", seed=3)
        self.assertTrue(any("Type commun" in c for c in r["controles"]))

    def test_refus_random_et_exclu(self):
        out = node_bridge("team-generator.mjs",
                          {"format": "gen9randombattle"})
        self.assertNotEqual(out.returncode, 0)
        self.assertIn("aléatoires", out.stderr)
        out = node_bridge("team-generator.mjs",
                          {"format": "gen9inheritance"})
        self.assertNotEqual(out.returncode, 0)
        self.assertIn("non couverte", out.stderr)

    def test_impose_illegal_refuse(self):
        out = node_bridge("team-generator.mjs",
                          {"format": "gen9ou", "inclure": ["Alakazam"]})
        self.assertNotEqual(out.returncode, 0)
        self.assertIn("illégal", out.stderr)

    def test_quatre_moves_obligatoires(self):
        # Règle Eric-Carl (27 déc. 2026) : chaque Pokémon généré a
        # exactement 4 moves. Seule exception : Metronome Battle,
        # 1 move imposé par le validateur du format.
        cas = ["gen9ou", "champions", "gen9championsvgc2026regmd",
               "gen9lc", "gen9monotype", "gen9doublesou", "gen91v1",
               "gen9nationaldex", "gen9uu", "gen8ou", "gen7ou",
               "gen1ou", "gen9cap", "gen9anythinggoes",
               "gen9customgame"]
        for fmt in cas:
            for seed in (42, 7):
                r = self.generer(format=fmt, seed=seed)
                for bloc in r["paste"].split("\n\n"):
                    moves = [l for l in bloc.splitlines()
                             if l.startswith("- ")]
                    self.assertEqual(len(moves), 4, (fmt, bloc))
                self.assertTrue(any("4 capacités" in c
                                    for c in r["controles"]), fmt)
        r = self.generer(format="gen9metronomebattle", seed=42)
        for bloc in r["paste"].split("\n\n"):
            moves = [l for l in bloc.splitlines()
                     if l.startswith("- ")]
            self.assertEqual(moves, ["- Metronome"], bloc)

    def test_criteres(self):
        r = self.generer(format="gen9ou", seed=9, inclure=["Garchomp"],
                         exclureTypes=["Fairy"], mega="interdite")
        self.assertIn("Garchomp", r["especes"])


LOG_SYNTHETIQUE = """|gametype|singles
|player|p1|Alice|1
|player|p2|Bob|2
|tier|[Gen 9] OU
|poke|p1|Garchomp, M|
|poke|p1|Toxapex, F|
|poke|p1|Kingambit, M|
|poke|p1|Dragapult, M|
|poke|p1|Corviknight, M|
|poke|p1|Primarina, F|
|poke|p2|Great Tusk, M|
|poke|p2|Gholdengo|
|poke|p2|Iron Valiant|
|poke|p2|Zamazenta|
|poke|p2|Rillaboom, M|
|poke|p2|Heatran, M|
|teampreview
|turn|1
|switch|p1a: Garchomp|Garchomp, M|100/100
|switch|p2a: Great Tusk|Great Tusk, M|100/100
|move|p1a: Garchomp|Stealth Rock|p2a: Great Tusk
|-ability|p1a: Garchomp|Rough Skin
|move|p2a: Great Tusk|Earthquake|p1a: Garchomp
|turn|2
|switch|p1a: Toxapex|Toxapex, F|100/100
|-item|p1a: Toxapex|Black Sludge
|move|p1a: Toxapex|Recover|p1a: Toxapex
|chat|Alice|gg wp
|win|Alice
"""

HTML_REPLAY = ('<html><head><title>Replay</title></head><body>'
               '<script type="text/plain" class="battle-log-data">'
               + LOG_SYNTHETIQUE + '</script></body></html>')

LOG_OTS = """|gametype|doubles
|player|p1|Alice|1
|player|p2|Bob|2
|tier|[Gen 9 Champions] VGC 2026 Reg M-D
|showteam|p1|Garchomp||Focus Sash|Rough Skin|Stealth Rock,Earthquake,Outrage,Rock Tomb|Jolly|2,32,0,0,0,32|M||||50|,,Fighting
|showteam|p2|Incineroar||Sitrus Berry|Intimidate|Fake Out,Flare Blitz,Knock Off,Parting Shot|Careful|32,0,20,0,14,0|M||||50|
|win|Bob
"""


@unittest.skipUnless((ROOT / "node_modules" / "@smogon" / "calc").exists(),
                     "@smogon/calc absent")
class ExtractionReplayTest(unittest.TestCase):
    def extraire(self, contenu, camp="p1", choix=None):
        out = node_bridge("replay-teams.mjs",
                          {"contenu": contenu, "camp": camp,
                           "choixParMon": choix or {}})
        self.assertEqual(out.returncode, 0, out.stderr)
        return json.loads(out.stdout)

    def test_extraction_html_connu_vs_infere(self):
        r = self.extraire(HTML_REPLAY, "both")
        analyse = r["analyse"]
        self.assertEqual(analyse["formatId"], "gen9ou")
        self.assertFalse(analyse["openTeamSheet"])
        self.assertTrue(analyse["joueurs"]["p1"]["gagne"])
        p1 = r["equipes"]["p1"]
        self.assertIn("Garchomp", p1["paste"])
        self.assertIn("Stealth Rock", p1["paste"])
        # Le chat ne fuit jamais dans l'export.
        self.assertNotIn("gg wp", p1["txt"])
        # Connu prouvé vs inféré marqué.
        garchomp = p1["resultats"][0]
        self.assertTrue(any("Stealth Rock" in c
                            for c in garchomp["connus"]))
        self.assertTrue(any("Rough Skin" in c
                            for c in garchomp["connus"]))
        self.assertTrue(garchomp["inferes"])
        toxapex = p1["resultats"][1]
        self.assertTrue(any("Black Sludge" in c
                            for c in toxapex["connus"]))

    def test_completion_quatre_moves(self):
        # Complétion d'extraction : 4 moves par Pokémon complété.
        r = self.extraire(HTML_REPLAY, "both")
        for camp in ("p1", "p2"):
            for bloc in r["equipes"][camp]["paste"].split("\n\n"):
                moves = [l for l in bloc.splitlines()
                         if l.startswith("- ")]
                self.assertEqual(len(moves), 4, (camp, bloc))

    def test_completion_par_role(self):
        r = self.extraire(LOG_SYNTHETIQUE, "p1",
                          {"0": {"role": "hazard", "style": "offensif"}})
        self.assertTrue(r["equipes"]["p1"]["paste"])

    def test_team_sheet_ouverte_sets_complets(self):
        r = self.extraire(LOG_OTS, "p1")
        self.assertTrue(r["analyse"]["openTeamSheet"])
        paste = r["equipes"]["p1"]["paste"]
        self.assertIn("Focus Sash", paste)
        self.assertIn("Stealth Rock", paste)
        self.assertTrue(any("team sheet" in c for c in
                            r["equipes"]["p1"]["resultats"][0]["connus"]))


if __name__ == "__main__":
    unittest.main()
