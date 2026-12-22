"""The browser extension: which rows it judges, and that its probes are generated from shiplist.py."""
import pathlib
import re
import subprocess
import sys
import tempfile
import unittest

ROOT = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
import shiplist  # noqa: E402

SOURCE = (ROOT / "shiplist.py").read_text(encoding="utf-8")
CLASSES = {"page", "desktop", "human", "folder"}


class Classified(unittest.TestCase):
    def test_every_row_the_tool_can_emit_is_classified(self):
        emitted = set(re.findall(r'"([URPWLMS]\d{1,2})"', SOURCE))
        self.assertEqual(emitted, set(shiplist.EXTENSION_ROWS))

    def test_classes_are_known(self):
        self.assertTrue(set(shiplist.EXTENSION_ROWS.values()) <= CLASSES)

    def test_every_desktop_row_says_why(self):
        for key, why in shiplist.EXTENSION_WHY.items():
            self.assertEqual(shiplist.EXTENSION_ROWS[key], "desktop", key)
            self.assertTrue(why.strip(), key)
        for key, kind in shiplist.EXTENSION_ROWS.items():
            if kind == "desktop":
                self.assertIn(key, shiplist.EXTENSION_WHY)

    def test_human_and_folder_rows_match_the_tools_own_lists(self):
        human = {k for k, _, _ in shiplist.HUMAN_2_2 + shiplist.LANG_HUMAN + shiplist.MOBILE_HUMAN}
        self.assertEqual({k for k, v in shiplist.EXTENSION_ROWS.items() if v == "human"}, human)
        self.assertEqual({k for k, v in shiplist.EXTENSION_ROWS.items() if v == "folder"},
                         {"M%d" % n for n in range(1, 10)})

    def test_names_are_the_ones_the_tool_prints(self):
        for key, name in shiplist.EXTENSION_NAMES.items():
            self.assertIn('"%s", "%s"' % (key, name), SOURCE, key)
        wanted = {k for k, v in shiplist.EXTENSION_ROWS.items() if v in ("page", "desktop")}
        self.assertEqual(set(shiplist.EXTENSION_NAMES), wanted)

    def test_manifest_that_is_not_an_object_is_a_finding_not_a_crash(self):
        probe = dict(shiplist.PAGE_ROW_INPUTS[4][1], link=True, manifest=["not", "an", "object"], icons=[])
        row = [r for r in shiplist.mobile_page_rows(probe) if r[0] == "M10"][0]
        self.assertEqual(row[2], "red")
        self.assertIn("no name", row[3])

    def test_page_rows_come_from_pure_functions_over_probe_data(self):
        """Each page row is decided by a function of probe output alone, so JavaScript can decide it the same way."""
        made = {}
        for fn, data in shiplist.PAGE_ROW_INPUTS:
            made.update({row[0]: row for row in shiplist.PAGE_ROW_FUNCS[fn](data)})
        self.assertEqual(set(made), {k for k, v in shiplist.EXTENSION_ROWS.items() if v == "page"})
        for row in made.values():
            self.assertEqual(len(row), 4)
            self.assertIn(row[2], {"green", "orange", "red", "na"})


class Generated(unittest.TestCase):
    def test_probes_file_is_generated_from_the_python_strings(self):
        text = shiplist.extension_probes()
        for name in shiplist.EXTENSION_PROBES:
            self.assertIn(getattr(shiplist, name).strip(), text, name)
        committed = ROOT / "extension" / "probes.js"
        self.assertTrue(committed.exists(), "run: python3 shiplist.py extension --out extension")
        self.assertEqual(committed.read_text(encoding="utf-8"), text)

    def test_probes_leave_one_removable_global(self):
        text = shiplist.extension_probes()
        self.assertEqual(re.findall(r"^(?:var|let|const) ", text, re.M), [])  # these cannot be deleted from the page
        self.assertEqual(len(re.findall(r"^globalThis\.__shiplistProbes = ", text, re.M)), 1)
        self.assertIn("__shiplistProbes", text)

    def test_extension_command_writes_probes_js(self):
        with tempfile.TemporaryDirectory() as out:
            done = subprocess.run([sys.executable, str(ROOT / "shiplist.py"), "extension", "--out", out],
                                  stdout=subprocess.PIPE, stderr=subprocess.PIPE, universal_newlines=True)
            self.assertEqual(done.returncode, 0, done.stderr)
            self.assertEqual((pathlib.Path(out) / "probes.js").read_text(encoding="utf-8"), shiplist.extension_probes())

    def test_extension_command_needs_out(self):
        done = subprocess.run([sys.executable, str(ROOT / "shiplist.py"), "extension"],
                              stdout=subprocess.PIPE, stderr=subprocess.PIPE, universal_newlines=True)
        self.assertNotEqual(done.returncode, 0)


class SiteLink(unittest.TestCase):
    """The site offers the extension as one button beside GitHub, and nowhere else."""
    STORE = "https://chromewebstore.google.com/detail/shiplist/phafflnjcjjhnnhfalpaaikhokfhjjkb"

    def test_one_button_to_the_store(self):
        page = (ROOT / "site" / "index.html").read_text(encoding="utf-8")
        self.assertEqual(page.count(self.STORE), 1)
        self.assertNotIn("extension.md", page.lower())
        button = page[page.index('<a class="sample" href="' + self.STORE + '"'):]
        button = button[:button.index("</a>") + 4]
        self.assertIn("<b>Add to Chrome</b>", button)
        self.assertIn('rel="noopener"', button)
        self.assertIn("opens in a new tab", button)
        github = page.index('class="go" href="https://github.com/rahujeyarose/shiplist"')
        scorecard = page.index('<a class="sample" href="#scorecard">')
        self.assertLess(github, page.index(button))
        self.assertLess(page.index(button), scorecard)


if __name__ == "__main__":
    unittest.main()
