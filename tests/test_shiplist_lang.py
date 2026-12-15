"""Language rows (L): declared language, encoding, alternates, right-to-left and longer translations."""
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

ARABIC = "مرحبا بكم في موقعنا الإلكتروني نتمنى لكم زيارة سعيدة ومفيدة"
GERMAN = "Willkommen auf unserer Webseite wir wünschen Ihnen einen schönen Besuch"

GOOD = """<!doctype html><html lang="en"><meta charset="utf-8"><title>Good</title>
<meta name="viewport" content="width=device-width, initial-scale=1">
<link rel="alternate" hreflang="ar" href="/good-ar"><link rel="alternate" hreflang="de" href="/good-de">
<style>
body{font:16px sans-serif;margin:0;padding:12px;text-align:start}
.row{display:flex;flex-wrap:wrap;gap:8px;align-items:center}
.row>*{margin-inline-start:8px}
button,a.b{padding:12px;min-width:48px;box-sizing:border-box}
input{min-height:44px;box-sizing:border-box;max-width:100%}
</style>
<h1>Welcome</h1>
<div class="row"><a class="b" href="/x">Home</a><button>Add to basket</button><button>Sign in</button></div>
<label for="q">Search</label> <input id="q" type="text" dir="auto">
<p>Welcome to our website, we hope you have a good visit.</p>
"""
GOOD_AR = """<!doctype html><html lang="ar" dir="rtl"><meta charset="utf-8"><title>Good</title>
<meta name="viewport" content="width=device-width, initial-scale=1"><h1>%s</h1>""" % ARABIC
GOOD_DE = """<!doctype html><html lang="de"><meta charset="utf-8"><title>Good</title>
<meta name="viewport" content="width=device-width, initial-scale=1"><h1>%s</h1>""" % GERMAN

BAD = """<!doctype html><html lang="en"><meta charset="utf-8"><title>Bad</title>
<meta name="viewport" content="width=device-width, initial-scale=1">
<link rel="alternate" hreflang="ar" href="/bad-ar">
<style>
body{font:16px sans-serif;margin:0;padding:12px;position:relative}
.logo{float:left;width:80px;height:40px;background:#ccc;display:block}
.slide{position:absolute;left:-60px;top:100px;width:40px;height:20px;background:#999}
.tight{clear:both;width:120px;overflow:hidden;white-space:nowrap}
</style>
<a class="logo" href="/x">Logo</a>
<div class="slide"></div>
<h1>%s</h1><p>%s</p>
<p>CafÃ© â€™ prices</p>
<p style="text-align:left">Left aligned for ever, even when the page is read right to left.</p>
<div class="tight">Add to basket</div>
<input type="text" aria-label="Search">
""" % (ARABIC, ARABIC * 3)
BAD_AR = """<!doctype html><html lang="en"><meta charset="utf-8"><title>Bad</title>
<meta name="viewport" content="width=device-width, initial-scale=1"><h1>%s</h1>""" % ARABIC

PAGES = {"/good": GOOD, "/good-ar": GOOD_AR, "/good-de": GOOD_DE, "/bad": BAD, "/bad-ar": BAD_AR}
NAMES = ["L%d" % i for i in range(1, 12)]


class Handler(http.server.BaseHTTPRequestHandler):
    def do_GET(self):
        body = PAGES.get(self.path.split("?")[0])
        self.send_response(200 if body else 404)
        self.send_header("Content-Type", "text/html; charset=utf-8")
        self.end_headers()
        self.wfile.write((body or "").encode("utf-8"))

    def log_message(self, *a):
        pass


@unittest.skipUnless(shiplist.find_chrome(), "Chrome is not installed")
class Languages(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.server = http.server.ThreadingHTTPServer(("127.0.0.1", 0), Handler)
        threading.Thread(target=cls.server.serve_forever, daemon=True).start()
        cls.base = "http://127.0.0.1:%d" % cls.server.server_port
        browser = shiplist.Browser()
        browser.start()
        try:
            cls.good = {r[0]: r for r in shiplist.lang_rows(browser, cls.base + "/good", ["en", "ar", "de"])}
            cls.bad = {r[0]: r for r in shiplist.lang_rows(browser, cls.base + "/bad", ["ar", "de"])}
            cls.latin = {r[0]: r for r in shiplist.lang_rows(browser, cls.base + "/good", ["de"])}
        finally:
            browser.close()

    @classmethod
    def tearDownClass(cls):
        cls.server.shutdown()
        cls.server.server_close()

    def test_the_clean_page_passes_every_automatic_row(self):
        got = {k: v[2] for k, v in self.good.items() if v[2] != "human"}
        self.assertEqual(sorted(got), ["L%d" % i for i in range(1, 9)], self.good)
        self.assertEqual(set(got.values()), {"green"}, self.good)

    def test_the_faulty_page_is_caught_on_every_automatic_row(self):
        expected = {"L1": "red", "L2": "red", "L3": "orange", "L4": "red", "L5": "red", "L6": "orange",
                    "L7": "orange", "L8": "orange"}
        self.assertEqual({k: self.bad[k][2] for k in expected}, expected, self.bad)

    def test_evidence_names_what_is_wrong(self):
        self.assertIn("Arabic", self.bad["L1"][3])
        self.assertIn("de", self.bad["L3"][3])
        self.assertIn("/bad-ar", self.bad["L4"][3])
        self.assertIn("slide", self.bad["L5"][3])
        self.assertIn("logo", self.bad["L6"][3])
        self.assertIn("input", self.bad["L7"][3])
        self.assertIn("tight", self.bad["L8"][3])

    def test_the_right_to_left_rows_are_not_applicable_without_a_right_to_left_language(self):
        for key in ("L5", "L6", "L7"):
            self.assertEqual(self.latin[key][2], "na", key)
        self.assertEqual(self.latin["L8"][2], "green")

    def test_things_that_need_a_person_are_never_green(self):
        for rows in (self.good, self.bad):
            for key in ("L9", "L10", "L11"):
                self.assertEqual(rows[key][2], "human")


class Parsing(unittest.TestCase):
    def test_languages_are_split_checked_and_lowercased(self):
        self.assertEqual(shiplist.parse_langs("EN, ar,pt-BR"), ["en", "ar", "pt-br"])

    def test_nonsense_is_refused_with_a_clear_message(self):
        with self.assertRaises(ValueError) as caught:
            shiplist.parse_langs("en,../x")
        self.assertIn("../x", str(caught.exception))

    def test_which_languages_run_right_to_left(self):
        for code in ("ar", "he", "fa", "ur", "ar-EG"):
            self.assertTrue(shiplist.is_rtl(code), code)
        for code in ("en", "de", "ja", "hi"):
            self.assertFalse(shiplist.is_rtl(code), code)


class Command(unittest.TestCase):
    def test_run_lang_without_an_address_says_what_is_missing(self):
        done = subprocess.run([sys.executable, str(ROOT / "shiplist.py"), "run", str(ROOT / "tests"), "--lang", "ar",
                               "--no-osv"], capture_output=True, text=True, timeout=120)
        self.assertIn("--lang needs --url", done.stdout + done.stderr)

    def test_a_bad_language_code_is_a_clear_error(self):
        done = subprocess.run([sys.executable, str(ROOT / "shiplist.py"), "ui", "http://127.0.0.1:9/", "--lang", "en,../x"],
                              capture_output=True, text=True, timeout=60)
        self.assertEqual(done.returncode, 2)
        self.assertIn("../x", done.stderr)

    @unittest.skipUnless(shiplist.find_chrome(), "Chrome is not installed")
    def test_ui_lang_prints_its_own_table_and_fails_on_a_red(self):
        server = http.server.ThreadingHTTPServer(("127.0.0.1", 0), Handler)
        threading.Thread(target=server.serve_forever, daemon=True).start()
        try:
            done = subprocess.run([sys.executable, str(ROOT / "shiplist.py"), "ui",
                                   "http://127.0.0.1:%d/bad" % server.server_port, "--lang", "ar,de"],
                                  capture_output=True, text=True, timeout=400)
        finally:
            server.shutdown()
            server.server_close()
        self.assertIn("## Languages (optional)", done.stdout)
        self.assertEqual(len(re.findall(r"(?m)^\| L\d+ \|", done.stdout)), 11, done.stdout)
        self.assertEqual(done.returncode, 1)


class Written(unittest.TestCase):
    def test_the_ui_page_lists_every_language_row_by_the_name_the_tool_uses(self):
        tool = (ROOT / "shiplist.py").read_text(encoding="utf-8")
        listed = (ROOT / "UI.md").read_text(encoding="utf-8")
        names = dict(re.findall(r'"(L\d+)", "([^"]+)"', tool))
        self.assertEqual(sorted(names, key=lambda k: int(k[1:])), NAMES)
        for key, name in names.items():
            self.assertRegex(listed, r"(?m)^\| %s \| %s \|" % (key, re.escape(name)))


if __name__ == "__main__":
    unittest.main()
