"""Tests for the core of shiplist.py: results, scoring, verdicts, the scorecard table."""
import pathlib
import re
import sys
import unittest

ROOT = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
import shiplist  # noqa: E402

R = shiplist.Result


def make(**colours):
    """25 results: everything N/A except the numbers given, e.g. make(**{"1": "green"})."""
    return [R(n, "t%d" % n, colours.get(str(n), "na"), "x") for n in range(1, 26)]


class Scoring(unittest.TestCase):
    def test_score_matches_the_published_scorecard(self):
        text = (ROOT / "SCORECARD.md").read_text(encoding="utf-8")
        rows = shiplist.read_report(text)
        results = [R(n, name, status, "") for n, (name, status) in rows.items()]
        self.assertEqual(shiplist.score(results), 97)

    def test_na_human_and_untested_are_left_out_of_the_score(self):
        base = shiplist.score(make(**{"1": "green"}))
        more = shiplist.score(make(**{"1": "green", "3": "human", "4": "untested", "5": "na"}))
        self.assertEqual(base, 100)
        self.assertEqual(more, 100)

    def test_orange_counts_half_and_critical_weighs_more(self):
        # critical 6 green + lesser 2 orange -> (6 + 1) / 8
        self.assertEqual(shiplist.score(make(**{"1": "green", "21": "orange"})), 88)

    def test_nothing_scored_gives_none(self):
        self.assertIsNone(shiplist.score(make()))

    def test_verdict_wording_for_each_case(self):
        v = shiplist.verdict
        self.assertEqual(v(make(**{"1": "black", "2": "red"})), "Do not launch")
        self.assertEqual(v(make(**{"1": "red", "2": "orange"})), "Fix before launch")
        self.assertEqual(v(make(**{"1": "orange"})), "Confirm the orange items first")
        self.assertEqual(v(make(**{"1": "green"})), "Ready on these 25")

    def test_exit_codes(self):
        e = shiplist.exit_code
        self.assertEqual(e(make(**{"1": "red"})), 1)
        self.assertEqual(e(make(**{"1": "black"})), 1)
        self.assertEqual(e(make(**{"1": "green"})), 0)
        self.assertEqual(e([R(n, "t", "untested", "") for n in range(1, 26)]), 2)


class Runner(unittest.TestCase):
    def test_there_is_a_result_for_every_touch_point_in_order(self):
        results = shiplist.run_checks({"project": str(ROOT)})
        self.assertEqual([r.number for r in results], list(range(1, 26)))

    def test_a_check_missing_its_input_is_untested_and_names_the_flag(self):
        results = shiplist.run_checks({"project": str(ROOT)})
        nine = [r for r in results if r.number == 9][0]
        self.assertEqual(nine.status, "untested")
        self.assertIn("--url", nine.detail)

    def test_a_check_that_raises_is_untested_not_green(self):
        @shiplist.check(99, "boom")
        def boom(ctx):
            raise ValueError("secret-looking-text")
        try:
            out = shiplist.run_one(shiplist.CHECKS[99], {"project": "."})
        finally:
            del shiplist.CHECKS[99]
        self.assertEqual(out.status, "untested")
        self.assertNotIn("secret-looking-text", out.detail)


class Table(unittest.TestCase):
    def test_render_has_one_row_per_touch_point_and_the_verdict(self):
        text = shiplist.render(make(**{"1": "green", "2": "red"}))
        rows = re.findall(r"(?m)^\| (\d+) \|", text)
        self.assertEqual(len(rows), 25)
        self.assertIn("Fix before launch", text)
        self.assertIn("🔴 Red", text)

    def test_a_pipe_in_a_finding_cannot_break_the_table(self):
        r = make(**{"1": "red"})
        r[0] = R(1, "t1", "red", "a | b")
        self.assertNotIn("a | b", shiplist.render(r))

    def test_the_rendered_table_can_be_read_back(self):
        results = make(**{"1": "green", "2": "red", "21": "orange"})
        back = shiplist.read_report(shiplist.render(results))
        self.assertEqual(back[1][1], "green")
        self.assertEqual(back[2][1], "red")
        self.assertEqual(back[21][1], "orange")
        self.assertEqual(back[3][1], "na")


if __name__ == "__main__":
    unittest.main()
