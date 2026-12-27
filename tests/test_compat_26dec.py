import json, sys, unittest
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "src"))
import team_tools

PASTE = """Bibi (Great Tusk) (M) @ Heavy-Duty Boots
Ability: Protosynthesis
Level: 50
Shiny: Yes
Tera Type: Water
EVs: 252 HP / 252 Def / 4 SpD
Impish Nature
- Earthquake
- Rapid Spin

Charizard @ Charizardite Y
Ability: Drought
Dynamax Level: 10
Gigantamax: Yes
EVs: 252 SpA / 4 SpD / 252 Spe
Timid Nature
IVs: 0 Atk
- Fire Blast
"""

class Compat(unittest.TestCase):
    def test_paste_round_trip_through_packed(self):
        packed = team_tools.pack_team(PASTE)
        back = team_tools.packed_to_paste(packed)
        sets = team_tools.parse_paste(back)
        self.assertEqual([s["species"] for s in sets], ["Great Tusk", "Charizard"])
        self.assertEqual(sets[0]["tera"], "Water")
        self.assertEqual(sets[0]["evs"]["spd"], "4")
        self.assertEqual(sets[1]["dynamax"], "10")
        self.assertTrue(sets[1]["gigantamax"])
        self.assertIn("252 SpA", back)

    def test_import_any_detects_three_formats(self):
        self.assertEqual(team_tools.import_any_team(PASTE)["format"], "paste")
        packed = team_tools.pack_team(PASTE)
        got = team_tools.import_any_team(packed)
        self.assertEqual(got["format"], "packed")
        self.assertEqual(got["teams"][0]["pokemon"], ["Great Tusk", "Charizard"])
        backup = team_tools.export_backup_json(PASTE, "Mon équipe", "gen9ou")
        got = team_tools.import_any_team(backup)
        self.assertEqual(got["format"], "backup-json")
        self.assertEqual(got["teams"][0]["name"], "Mon équipe")
        self.assertEqual(got["teams"][0]["format"], "gen9ou")
        json.loads(backup)  # valid JSON for the Showdown teambuilder

    def test_old_packed_tera_slot_still_read(self):
        old = "Great Tusk||heavydutyboots|protosynthesis|earthquake|Impish|252,,252,,4|||||,,,,Water"
        self.assertEqual(team_tools.unpack_team(old)[0]["tera"], "Water")

    def test_replay_html_json_and_log(self):
        log = "|player|p1|ExamplePlayer|\n|tier|[Gen 9] OU\n|move|p1a: Pikachu|Thunderbolt|p2a: Charizard\n"
        html_doc = f'<html><script type="text/plain" class="battle-log-data">{log}</script></html>'
        self.assertEqual(team_tools.extract_replay_log(html_doc), log)
        self.assertEqual(team_tools.extract_replay_log(json.dumps({"log": log})), log)
        self.assertEqual(team_tools.extract_replay_log(log), log)
        with self.assertRaises(ValueError):
            team_tools.extract_replay_log("not a replay")

    def test_unrecognized_team_is_a_clear_error(self):
        with self.assertRaises(ValueError):
            team_tools.import_any_team("bonjour tout le monde")

if __name__ == "__main__":
    unittest.main(verbosity=2)
