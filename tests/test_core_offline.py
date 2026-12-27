import sys, tempfile, unittest
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "src"))
import showdown_registry_core as core
import team_tools

LOG = """|tier|[Gen 9] OU
|player|p1|Alice|
|player|p2|Bob|
|poke|p1|Great Tusk, M|
|poke|p2|Kingambit, F|
|switch|p1a: Great Tusk|Great Tusk, M|100/100
|switch|p2a: Kingambit|Kingambit, F|100/100
|move|p1a: Great Tusk|Stealth Rock|p2a: Kingambit
|win|Alice
"""

class CoreOffline(unittest.TestCase):
    def test_to_id(self):
        self.assertEqual(core.to_id("Some User-42!"), "someuser42")
    def test_username_parsing_dedupes_by_id(self):
        r = core.analyser_saisie_pseudos("Some User, someuser; SOME-USER\nOther\t!!!")
        self.assertEqual(r["pseudos"], ["Some User", "Other"])
        self.assertEqual(r["invalides"], ["!!!"])
    def test_add_usernames_atomic_and_deduped(self):
        with tempfile.TemporaryDirectory() as d:
            p = Path(d) / "usernames.txt"; p.write_text("Alice\n", encoding="utf-8")
            r = core.ajouter_pseudos("alice, Bob, bob", p)
            self.assertEqual((r["nombre_ajoutes"], r["total"]), (1, 2))
            self.assertEqual(p.read_text(encoding="utf-8"), "Alice\nBob\n")
    def test_paste_nickname_and_gender(self):
        r = core.analyser_paste("Tank (Great Tusk) (M) @ Leftovers\nAbility: Protosynthesis\n- Stealth Rock\n- Rapid Spin")
        self.assertEqual(r["sets"][0]["espece"], "Great Tusk")
        self.assertEqual(r["sets"][0]["moves"], ["Stealth Rock", "Rapid Spin"])
    def test_local_replay_analysis_counts_both_leads(self):
        with tempfile.TemporaryDirectory() as d:
            Path(d, "a.log").write_text(LOG, encoding="utf-8")
            r = core.analyser_replays_locaux(Path(d))
            self.assertEqual(r["replays_analyses"], 1)
            self.assertEqual(dict(r["leads_top"]), {"Great Tusk": 1, "Kingambit": 1})
            self.assertEqual(r["vainqueurs_top"], [("Alice", 1)])
    def test_manual_purge_only_logs(self):
        with tempfile.TemporaryDirectory() as d:
            Path(d, "a.log").write_text("x", encoding="utf-8"); Path(d, "keep.txt").write_text("y", encoding="utf-8")
            r = core.purger_tous_replays(Path(d))
            self.assertEqual(r["replays_supprimes"], 1)
            self.assertTrue(Path(d, "keep.txt").exists())
    def test_team_parse_pack_roundtrip_shape(self):
        paste = "Great Tusk @ Leftovers\nAbility: Protosynthesis\nEVs: 252 HP / 4 Def / 252 Spe\nJolly Nature\n- Stealth Rock\n- Rapid Spin\n- Headlong Rush\n- Ice Spinner"
        parsed = team_tools.parse_paste(paste)
        self.assertEqual(parsed[0]["species"], "Great Tusk")
        self.assertIn("Great Tusk", team_tools.pack_team(paste))

if __name__ == "__main__":
    unittest.main(verbosity=2)
