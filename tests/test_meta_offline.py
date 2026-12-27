import sys, tempfile, unittest
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "src"))
sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "tools"))
import meta_tools
import privacy_audit

CHAOS = {"data": {
    "Great Tusk": {"usage": 0.30, "Leads": {"": 0.10},
                   "Teammates": {"Kingambit": 0.5},
                   "Items": {"Leftovers": 0.6}, "Abilities": {"Protosynthesis": 1.0},
                   "Moves": {"Stealth Rock": 0.9, "Rapid Spin": 0.8,
                             "Headlong Rush": 0.7, "Ice Spinner": 0.6},
                   "Checks and Counters": {"Corviknight": {"n": 2000, "p": 0.4}}},
    "Kingambit": {"usage": 0.25, "Leads": {"": 0.05},
                  "Teammates": {"Great Tusk": 0.5},
                  "Items": {}, "Abilities": {}, "Moves": {"Kowtow Cleave": 0.9}},
    "Corviknight": {"usage": 0.10, "Teammates": {}, "Items": {"Rocky Helmet": 0.5},
                    "Abilities": {"Pressure": 0.9}, "Moves": {"Roost": 0.8}},
    "Gholdengo": {"usage": 0.08, "Teammates": {}, "Items": {"Air Balloon": 0.4},
                  "Abilities": {"Good as Gold": 1.0}, "Moves": {"Make It Rain": 0.9}},
    "Dragapult": {"usage": 0.07, "Teammates": {}, "Items": {"Choice Specs": 0.5},
                  "Abilities": {"Infiltrator": 0.6}, "Moves": {"Draco Meteor": 0.9}},
    "Iron Valiant": {"usage": 0.06, "Teammates": {}, "Items": {"Booster Energy": 0.5},
                     "Abilities": {"Quark Drive": 1.0}, "Moves": {"Moonblast": 0.9}},
}}

class MetaOffline(unittest.TestCase):
    def setUp(self):
        self._chaos = meta_tools._chaos
        meta_tools._chaos = lambda mois, fmt, cutoff=0: CHAOS
    def tearDown(self):
        meta_tools._chaos = self._chaos

    def test_top_and_num(self):
        self.assertEqual(meta_tools._num({"n": 5, "p": 0.4}), 0.4)
        self.assertEqual(meta_tools._top({"a": 1, "b": 3}, 1), [("b", 3)])

    def test_meta_explorer_offline(self):
        r = meta_tools.meta_explorer("2026-11", "gen9ou", mois_avant="2026-10")
        self.assertEqual(r["top"][0], {"pokemon": "Great Tusk", "usage_pct": 30.0})
        self.assertEqual(r["leads_top"][0]["pokemon"], "Great Tusk")
        self.assertEqual(r["leads_top"][0]["poids"], 0.10)
        self.assertIn("Corviknight", r["checks_counters_top"]["Great Tusk"])

    def test_generate_team_usage_paste_is_clean(self):
        r = meta_tools.generate_team_usage("2026-11", "gen9ou", seed=42)
        self.assertEqual(len(r["team"]), 6)
        self.assertNotIn(" @ \n", r["paste"])       # no empty-item header
        self.assertNotIn("Ability: \n", r["paste"])  # no empty ability line
        self.assertEqual(len({s["pokemon"] for s in r["team"]}), 6)

    def test_probabilites_counts(self):
        log = "|move|p1a: A|Tackle|p2a: B\n|-crit|p2a: B\n|move|p2a: B|Growl|p1a: A\n|-miss|p2a: B\n|cant|p1a: A|par\n"
        r = meta_tools.probabilites(texte=log)
        self.assertEqual(r["compteurs"]["crits"], 1)
        self.assertEqual(r["compteurs"]["misses"], 1)
        self.assertEqual(r["compteurs"]["cant_move"], 1)
        self.assertEqual(r["taux_crit_pct"], 50.0)

    def test_unrevealed_dedupes_pool(self):
        r = meta_tools.unrevealed_probabilities(
            ["Great Tusk"], ["Great Tusk", "Kingambit", "kingambit", "Corviknight"])
        self.assertEqual(r["pool_size"], 2)
        self.assertEqual(r["probabilite_par_espece_pct"], 50.0)

    def test_team_share_html_escapes(self):
        with tempfile.TemporaryDirectory() as d:
            old = meta_tools.DATA
            meta_tools.DATA = Path(d)
            try:
                r = meta_tools.team_share_html(
                    "Great Tusk @ Leftovers\nAbility: Protosynthesis\n- Stealth Rock",
                    title="<script>alert(1)</script>")
            finally:
                meta_tools.DATA = old
            page = Path(r["file"]).read_text(encoding="utf-8")
            self.assertNotIn("<script>alert(1)</script>", page)
            self.assertIn("&lt;script&gt;", page)

    def test_multicalc_ko_guard(self):
        old = meta_tools.core.damage_calc
        meta_tools.core.damage_calc = lambda a, d, m, gen=9: {
            "range": [90, 110], "desc": "does 90% - 110% (no parens here)"}
        try:
            r = meta_tools.multicalc("A", "Move", ["B"])
        finally:
            meta_tools.core.damage_calc = old
        self.assertEqual(r["ko_probable"], [])

class PrivacyAudit(unittest.TestCase):
    def _tree(self, d, files):
        for rel, content in files.items():
            p = Path(d, rel); p.parent.mkdir(parents=True, exist_ok=True)
            p.write_text(content, encoding="utf-8")

    def test_clean_tree(self):
        with tempfile.TemporaryDirectory() as d:
            self._tree(d, {"README.md": "contact: dev@example.com\n",
                           "data/usernames.txt": "",
                           "mobile/app.js": "x", "docs/app.js": "x"})
            self.assertTrue(privacy_audit.audit(d)["clean"])

    def test_flags_email_ip_token_and_list(self):
        with tempfile.TemporaryDirectory() as d:
            fake_token = "gh" + "p_" + "A" * 24
            fake_mail = "a@" + "b-real.org"
            fake_ip = "100." + "101.2.3"
            self._tree(d, {"src/x.py": f"mail {fake_mail} ip {fake_ip} {fake_token}\n",
                           "data/usernames.txt": "SomeUser\n"})
            r = privacy_audit.audit(d)
            kinds = {f["kind"] for f in r["findings"]}
            self.assertEqual(kinds, {"email", "private_ip", "token",
                                     "nonempty_username_list"})
            r2 = privacy_audit.audit(d, allow_local_list=True)
            self.assertEqual(len(r2["warnings"]), 1)

    def test_flags_mobile_docs_drift(self):
        with tempfile.TemporaryDirectory() as d:
            self._tree(d, {"mobile/app.js": "new", "docs/app.js": "old"})
            r = privacy_audit.audit(d)
            self.assertEqual([f["kind"] for f in r["findings"]],
                             ["mobile_docs_drift"])

if __name__ == "__main__":
    unittest.main(verbosity=2)
