"""Offline tests: Bo3 series grouping + deep replay analysis.

Synthetic logs only, no network, no real usernames.
"""
import sys, tempfile, unittest
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "src"))
import meta_tools


def row(rid, opp, ts, fmt="gen9ou", winner=None, private=False):
    r = {"id": rid, "players": ["Alice", opp], "format": fmt,
         "uploadtime": ts, "private": private}
    if winner:
        r["winner"] = winner
    return r


class SeriesGrouping(unittest.TestCase):
    def test_interleaved_opponents_keep_their_series(self):
        rows = [row("1", "Bob", 100, winner="Alice"),
                row("2", "Carol", 200, winner="Carol"),
                row("3", "Bob", 300, winner="Bob"),
                row("4", "Bob", 400, winner="Alice")]
        sets = meta_tools.regrouper_series(rows, "alice")
        self.assertEqual(len(sets), 2)
        bob = next(s for s in sets if s["opponent"] == "Bob")
        self.assertEqual(bob["replay_ids"], ["1", "3", "4"])
        self.assertEqual(bob["score"], "2-1")
        self.assertTrue(bob["decidee"])
        self.assertEqual(bob["confiance"], "haute")

    def test_decided_series_splits_next_game(self):
        rows = [row("1", "Bob", 100, winner="Alice"),
                row("2", "Bob", 200, winner="Alice"),
                row("3", "Bob", 300, winner="Bob")]
        sets = meta_tools.regrouper_series(rows, "Alice")
        self.assertEqual([s["replay_ids"] for s in sets], [["1", "2"], ["3"]])
        self.assertEqual(sets[1]["confiance"], "faible (partie unique)")

    def test_window_format_dedupe_and_private(self):
        rows = [row("1", "Bob", 0, winner="Alice"),
                row("1", "Bob", 10, winner="Alice"),          # duplicate id
                row("2", "Bob", 100, fmt="gen9uu", winner="Bob"),  # format
                row("3", "Bob", 100 + 7201, winner="Bob"),    # window expired
                row("4", "Bob", 200, private=True),           # private
                {"id": "5", "players": ["Bob", "Carol"], "format": "gen9ou",
                 "uploadtime": 300}]                          # user absent
        sets = meta_tools.regrouper_series(rows, "Alice")
        self.assertEqual([s["replay_ids"] for s in sets],
                         [["1"], ["2"], ["3"]])

    def test_unknown_winners_fall_back_to_window(self):
        rows = [row("2", "Bob", 200), row("1", "Bob", 100)]
        sets = meta_tools.regrouper_series(rows, "Alice")
        self.assertEqual(len(sets), 1)
        self.assertEqual(sets[0]["replay_ids"], ["1", "2"])  # chronological
        self.assertEqual(sets[0]["score"], "0-0")
        self.assertEqual(sets[0]["confiance"], "moyenne")

    def test_journal_bo3_uses_grouping_and_winners(self):
        rows = [row("1", "Bob", 100), row("2", "Bob", 200), row("3", "Bob", 300)]
        logs = {"1": LOG_WIN, "2": LOG_WIN, "3": LOG_LOSS}
        old_rows, old_fetch, old_sleep = (meta_tools.core._replay_rows,
                                          meta_tools.core._fetch_replay_log,
                                          meta_tools.time.sleep)
        meta_tools.core._replay_rows = lambda user=None, maximum=60: [dict(r) for r in rows]
        meta_tools.core._fetch_replay_log = lambda rid: logs[rid]
        meta_tools.time.sleep = lambda *_: None
        try:
            r = meta_tools.journal_bo3("Alice")
        finally:
            meta_tools.core._replay_rows = old_rows
            meta_tools.core._fetch_replay_log = old_fetch
            meta_tools.time.sleep = old_sleep
        self.assertEqual(r["sets_count"], 2)  # 2-0 decided, then new series
        self.assertEqual(r["sets"][0]["score"], "2-0")
        self.assertEqual((r["victoires"], r["defaites"]), (2, 1))


def make_log(winner, opp_species="Kingambit", fmt="[Gen 9] OU", extra=""):
    return f"""|tier|{fmt}
|player|p1|Alice|
|player|p2|Bob|
|poke|p1|Great Tusk, M|
|poke|p2|{opp_species}, F|
|switch|p1a: Great Tusk|Great Tusk, M|100/100
|switch|p2a: {opp_species}|{opp_species}, F|100/100
|turn|1
|move|p1a: Great Tusk|Stealth Rock|p2a: {opp_species}
{extra}|turn|10
|win|{winner}
"""


LOG_WIN = make_log("Alice")
LOG_LOSS = make_log("Bob")
HAZARD_AND_MISS = ("|-damage|p1a: Great Tusk|88/100|[from] Stealth Rock\n"
                   "|-damage|p1a: Great Tusk|76/100|[from] Stealth Rock\n"
                   "|move|p1a: Great Tusk|Headlong Rush|p2a: Kingambit\n"
                   "|-miss|p1a: Great Tusk\n"
                   "|faint|p1a: Great Tusk\n")


class DeepReplayAnalysis(unittest.TestCase):
    def test_losing_matchup_and_format_trends(self):
        entrees = [
            {"id": "a", "format": "gen9ou", "uploadtime": 100,
             "log": make_log("Bob", extra=HAZARD_AND_MISS)},
            {"id": "b", "format": "gen9ou", "uploadtime": 200,
             "log": make_log("Bob", extra=HAZARD_AND_MISS)},
            {"id": "c", "format": "gen9ou", "uploadtime": 300,
             "log": make_log("Alice", opp_species="Corviknight")},
            {"id": "d", "format": "gen9uu", "uploadtime": 400,
             "log": make_log("Alice", opp_species="Corviknight",
                             fmt="[Gen 9] UU")},
        ]
        r = meta_tools.analyse_replays_profonde(entrees, "alice")
        self.assertEqual(r["parties_analysees"], 4)
        self.assertEqual((r["victoires"], r["defaites"]), (2, 2))
        self.assertEqual(r["matchups_perdants"][0]["pokemon"], "Kingambit")
        self.assertEqual(r["matchups_perdants"][0]["winrate_pct"], 0.0)
        self.assertEqual(r["matchups_favorables"][0]["pokemon"], "Corviknight")
        ou = next(f for f in r["tendances_par_format"] if f["format"] == "gen9ou")
        self.assertEqual((ou["parties"], ou["winrate_pct"]), (3, 33.3))
        codes = {e["code"] for e in r["erreurs_recurrentes"]}
        self.assertIn("degats_hazards", codes)      # 4 events / 4 games
        self.assertIn("faints_precoces", codes)     # faint at turn 1
        self.assertIn("faints_superieurs_kos", codes)
        self.assertEqual(r["tendance_temporelle"]["premiere_moitie_winrate_pct"], 0.0)
        self.assertEqual(r["tendance_temporelle"]["seconde_moitie_winrate_pct"], 100.0)
        lead = next(x for x in r["lead_pairs"] if x["lead_adverse"] == "Kingambit")
        self.assertEqual(lead["parties"], 2)

    def test_skips_games_without_user_and_min_sample(self):
        other = make_log("Bob").replace("Alice", "Carol")
        r = meta_tools.analyse_replays_profonde(
            [other, make_log("Bob")], "Alice")
        self.assertEqual((r["parties_analysees"], r["ignorees"]), (1, 1))
        self.assertEqual(r["matchups_perdants"], [])  # below min_matchup=2
        self.assertIsNone(r["tendance_temporelle"])

    def test_local_folder_logs_and_html(self):
        with tempfile.TemporaryDirectory() as d:
            Path(d, "g1.log").write_text(make_log("Bob"))
            Path(d, "g2.html").write_text(
                '<html><script class="log">' + make_log("Bob") + "</script></html>")
            Path(d, "ignore.md").write_text(make_log("Bob"))
            r = meta_tools.analyse_replays_locaux_profonde(d, "Alice")
        self.assertEqual(r["fichiers_lus"], 2)
        self.assertEqual(r["parties_analysees"], 2)
        self.assertEqual(r["matchups_perdants"][0]["pokemon"], "Kingambit")


if __name__ == "__main__":
    unittest.main(verbosity=2)
