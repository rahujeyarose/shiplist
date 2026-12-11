"""Tests for compare.py.  Run:  python3 -m unittest discover -s tests"""
import contextlib
import io
import pathlib
import sys
import tempfile
import unittest

ROOT = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
import compare  # noqa: E402

SAMPLE = (ROOT / "SAMPLE-REPORT.md").read_text(encoding="utf-8")
MARK = {"green": "🟢 Green", "orange": "🟠 Orange", "red": "🔴 Red", "black": "⚫ Black",
        "na": "⚪ N/A", "untested": "⚪ Not tested"}


def table(**rows):
    return "| # | Touch-point | Status | What |\n|---|---|---|---|\n" + "".join(
        "| %s | Item %s | %s | x |\n" % (n[1:], n[1:], MARK[s]) for n, s in rows.items())


class Reading(unittest.TestCase):
    def test_the_sample_report_is_read_and_its_score_matches(self):
        rows = compare.read_report(SAMPLE)
        self.assertEqual(len(rows), 25)
        self.assertEqual(rows[5], ("Own data only", "black"))
        self.assertEqual(rows[4][1], "na")
        self.assertEqual(compare.score(rows), 77)

    def test_scan_tables_and_loosely_written_cells_are_read(self):
        rows = compare.read_report(table(n9="black", n15="untested") + "| **21** | Security headers | **Green** | x |\n")
        self.assertEqual([rows[n][1] for n in (9, 15, 21)], ["black", "untested", "green"])

    def test_part_of_a_report_has_no_score(self):
        self.assertIsNone(compare.score(compare.read_report(table(n9="green"))))


class Comparing(unittest.TestCase):
    def run_main(self, old, new):
        with tempfile.TemporaryDirectory() as tmp:
            paths = []
            for name, text in (("old.md", old), ("new.md", new)):
                p = pathlib.Path(tmp) / name
                p.write_text(text, encoding="utf-8")
                paths.append(str(p))
            out = io.StringIO()
            with contextlib.redirect_stdout(out), contextlib.redirect_stderr(out):
                code = compare.main(paths)
        return code, out.getvalue()

    def section(self, out, title):
        return out.split("## " + title)[1].split("\n## ")[0] if "## " + title in out else ""

    def test_improved_slipped_still_open_and_not_comparable(self):
        code, out = self.run_main(table(n1="black", n2="green", n3="red", n4="green", n5="orange"),
                                  table(n1="green", n2="red", n3="red", n4="untested", n5="orange", n6="green"))
        self.assertEqual(code, 1)  # something slipped
        self.assertIn("| 1 |", self.section(out, "Improved"))
        self.assertIn("| 2 |", self.section(out, "Slipped"))
        self.assertIn("| 3 |", self.section(out, "Still Red or Black"))
        other = self.section(out, "Can't compare")
        self.assertIn("| 4 |", other)  # a Green that is no longer tested is not an improvement
        self.assertIn("| 6 |", other)

    def test_a_better_report_shows_both_scores(self):
        better = SAMPLE.replace("⚫ Black | 0/6", "🟢 Green | 6/6")
        code, out = self.run_main(SAMPLE, better)
        self.assertEqual(code, 0)
        self.assertIn("77 → 84", out)

    def test_a_file_without_a_report_is_an_error(self):
        code, out = self.run_main("hello", SAMPLE)
        self.assertEqual(code, 2)
        self.assertIn("old.md", out)


class Wording(unittest.TestCase):
    def test_the_skill_and_the_tool_say_scorecard(self):
        skill = (ROOT / "SKILL.md").read_text(encoding="utf-8").replace("REPORT.md", "")
        self.assertNotRegex(skill, r"(?i)\breport\b")
        self.assertIn("shiplist-scorecard-DATE.md", skill)
        tool = (ROOT / "compare.py").read_text(encoding="utf-8")
        for text in ("two scorecards", "OLDER_SCORECARD.md NEWER_SCORECARD.md", 'help="the earlier scorecard"',
                     'help="the later scorecard"', "No scorecard table found in %s", "saved scorecards"):
            self.assertIn(text, tool)


class Skill(unittest.TestCase):
    def test_the_skill_names_only_files_that_exist(self):
        text = (ROOT / "SKILL.md").read_text(encoding="utf-8")
        self.assertTrue(text.startswith("---\nname: shiplist\ndescription: "))
        for name in ("REPORT.md", "scan.py", "compare.py"):
            self.assertIn(name, text)
            self.assertTrue((ROOT / name).is_file())


if __name__ == "__main__":
    unittest.main()
