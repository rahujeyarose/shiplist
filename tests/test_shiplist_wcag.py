"""WCAG 2.2 rows (W), optional, run in a real Chrome against a faulty page and a clean one."""
import http.server
import pathlib
import re
import subprocess
import sys
import threading
import unittest

ROOT = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
import shiplist  # noqa: E402

HEAD = """<!doctype html><html lang="en"><meta charset="utf-8"><title>Page</title>
<meta name="viewport" content="width=device-width, initial-scale=1">"""

BAD = HEAD + """
<style>
body{font:16px sans-serif;margin:0;padding:12px}
.bar{position:fixed;left:0;right:0;bottom:0;height:60px;background:#ddd}
.tiny{display:inline-block;width:14px;height:14px;padding:0;border:1px solid #000;margin:0}
.box{width:200px;height:20px;overflow:hidden}
</style>
<input type="text" name="email" placeholder="Email">
<h1>Bad</h1><h4>Skipped a level</h4>
<a href="#a">Click here</a>
<button aria-label="Go">Send message</button>
<input type="password" aria-label="Password" autocomplete="off">
<button class="tiny" aria-label="a"></button><button class="tiny" aria-label="b"></button>
<div class="box">Short text fits here</div>
<video autoplay muted loop></video>
<div role="region" aria-labelledby="nothere">Region</div>
<div style="height:1500px"></div>
<button>Last</button>
<div class="bar">Cookie bar</div>
"""

GOOD = HEAD + """
<style>
html{scroll-padding-bottom:80px}
body{font:16px sans-serif;margin:0;padding:12px 12px 80px}
a,button{display:inline-block;min-width:44px;min-height:44px;padding:12px;margin:4px;box-sizing:border-box}
input{min-height:44px;box-sizing:border-box}
.bar{position:fixed;left:0;right:0;bottom:0;height:60px;background:#ddd}
</style>
<a href="#main">Skip to content</a>
<main id="main">
<h1 id="top">Good</h1><h2>Sub</h2>
<label for="e">Email</label><input id="e" type="email" autocomplete="email">
<label for="pw">Password</label><input id="pw" type="password" autocomplete="current-password">
<a href="#main">Read the pricing details</a>
<button aria-label="Send message now">Send message</button>
<p>Normal text.</p>
<video controls><track kind="captions" src="data:text/vtt," srclang="en"></video>
<div role="region" aria-labelledby="top">Region</div>
<div style="height:1500px"></div>
<button>Last</button>
</main>
<div class="bar">Cookie bar</div>
"""

PAGES = {"/bad": BAD, "/good": GOOD}
NAMES = ["W%d" % i for i in range(1, 17)]


class Handler(http.server.BaseHTTPRequestHandler):
    def do_GET(self):
        body = PAGES.get(self.path.split("?")[0])
        self.send_response(200 if body else 404)
        self.send_header("Content-Type", "text/html; charset=utf-8")
        self.end_headers()
        self.wfile.write((body or "").encode())

    def log_message(self, *a):
        pass


@unittest.skipUnless(shiplist.find_chrome(), "Chrome is not installed")
class Wcag(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.server = http.server.ThreadingHTTPServer(("127.0.0.1", 0), Handler)
        threading.Thread(target=cls.server.serve_forever, daemon=True).start()
        cls.base = "http://127.0.0.1:%d" % cls.server.server_port
        browser = shiplist.Browser()
        browser.start()
        try:
            cls.rows = {n: {r[0]: r for r in shiplist.wcag_rows(browser, cls.base + n)} for n in PAGES}
        finally:
            browser.close()

    @classmethod
    def tearDownClass(cls):
        cls.server.shutdown()
        cls.server.server_close()

    def test_the_faulty_page_is_caught_on_every_automatic_row(self):
        expected = {"W1": "red", "W2": "orange", "W3": "orange", "W4": "orange", "W5": "orange", "W6": "red",
                    "W7": "orange", "W8": "orange", "W9": "red", "W10": "orange", "W11": "orange",
                    "W12": "orange", "W13": "red"}
        got = {k: v[2] for k, v in self.rows["/bad"].items() if k in expected}
        self.assertEqual(got, expected, self.rows["/bad"])

    def test_the_clean_page_passes_every_automatic_row(self):
        got = {k: v[2] for k, v in self.rows["/good"].items() if v[2] != "human"}
        self.assertEqual(len(got), 13, self.rows["/good"])
        self.assertEqual(set(got.values()), {"green"}, self.rows["/good"])

    def test_the_new_2_2_rules_that_need_a_person_are_never_green(self):
        for page in self.rows.values():
            for key in ("W14", "W15", "W16"):
                self.assertEqual(page[key][2], "human")

    def test_evidence_names_the_thing_at_fault(self):
        bad = self.rows["/bad"]
        self.assertIn("input", bad["W1"][3])
        self.assertIn("Click here", bad["W4"][3])
        self.assertIn("button", bad["W6"][3])

    def test_every_row_says_which_success_criterion_it_tests(self):
        for page in self.rows.values():
            for key, (_, name, _, _) in page.items():
                self.assertRegex(name, r"\(\d\.\d\.\d+\)$", key)


class Command(unittest.TestCase):
    def test_wcag_is_off_unless_asked_for(self):
        args = shiplist.build_parser().parse_args(["ui", "http://x"])
        self.assertFalse(args.wcag)
        self.assertTrue(shiplist.build_parser().parse_args(["ui", "http://x", "--wcag"]).wcag)

    def test_run_wcag_without_an_address_says_what_is_missing(self):
        done = subprocess.run([sys.executable, str(ROOT / "shiplist.py"), "run", str(ROOT / "tests"), "--wcag",
                               "--no-osv"], capture_output=True, text=True, timeout=120)
        self.assertIn("--wcag needs --url", done.stdout + done.stderr)

    @unittest.skipUnless(shiplist.find_chrome(), "Chrome is not installed")
    def test_ui_wcag_prints_its_own_table_and_fails_on_a_red(self):
        server = http.server.ThreadingHTTPServer(("127.0.0.1", 0), Handler)
        threading.Thread(target=server.serve_forever, daemon=True).start()
        try:
            done = subprocess.run([sys.executable, str(ROOT / "shiplist.py"), "ui",
                                   "http://127.0.0.1:%d/bad" % server.server_port, "--wcag"],
                                  capture_output=True, text=True, timeout=300)
        finally:
            server.shutdown()
            server.server_close()
        self.assertIn("## WCAG 2.2", done.stdout)
        self.assertEqual(len(re.findall(r"(?m)^\| W\d+ \|", done.stdout)), 16, done.stdout)
        self.assertEqual(done.returncode, 1)


class Written(unittest.TestCase):
    def test_the_ui_page_lists_every_wcag_row_by_the_name_the_tool_uses(self):
        tool = (ROOT / "shiplist.py").read_text(encoding="utf-8")
        listed = (ROOT / "UI.md").read_text(encoding="utf-8")
        names = dict(re.findall(r'"(W\d+)", "([^"]+)"', tool))
        self.assertEqual(sorted(names, key=lambda k: int(k[1:])), NAMES)
        for key, name in names.items():
            self.assertRegex(listed, r"(?m)^\| %s \| %s \|" % (key, re.escape(name)))


if __name__ == "__main__":
    unittest.main()
