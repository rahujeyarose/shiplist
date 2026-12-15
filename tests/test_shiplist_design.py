"""Responsiveness (R rows) and light/dark polarity (P rows), run in a real Chrome on small faulty and clean pages."""
import http.server
import pathlib
import re
import sys
import threading
import unittest

ROOT = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
import shiplist  # noqa: E402

GOOD = """<!doctype html><html lang="en"><meta charset="utf-8"><title>Good</title>
<meta name="viewport" content="width=device-width, initial-scale=1"><meta name="color-scheme" content="light dark">
<style>
:root{color-scheme:light dark}
body{font:16px sans-serif;margin:0;padding:12px;color:#111;background:#fff}
@media (prefers-color-scheme: dark){body{color:#eee;background:#121212}}
.row{display:flex;flex-wrap:wrap;gap:8px}
button{padding:12px;font:inherit;min-width:48px}
img,svg{max-width:100%}
.ico{width:24px;height:24px;fill:currentColor}
p{overflow-wrap:anywhere}
.sr{position:absolute;width:1px;height:1px;overflow:hidden;clip:rect(0 0 0 0);white-space:nowrap}
</style>
<h1>Good page</h1>
<a href="#top">Docs <span class="sr">(opens in a new tab)</span></a>
<div class="row"><button>One</button><button>Two</button><button>Three</button></div>
<p>A paragraph with a very long word: Supercalifragilisticexpialidocious_Supercalifragilisticexpialidocious.</p>
<svg class="ico" viewBox="0 0 24 24" aria-hidden="true"><path d="M2 2h20v20H2z"/></svg>
"""

BAD_LAYOUT = """<!doctype html><html lang="en"><meta charset="utf-8"><title>Bad layout</title>
<style>
body{font:16px sans-serif;margin:0}
.wide{width:700px;height:20px;background:#ccc}
.clip{width:60px;overflow:hidden;white-space:nowrap}
.a,.b{position:absolute;top:200px;left:20px;width:120px;height:44px}
.b{left:40px}
.tiny{font-size:9px}
</style>
<h1>Bad layout</h1>
<div class="wide"></div>
<div class="clip">This sentence is far too long for its box and is simply cut off</div>
<button class="a">First</button><button class="b">Second</button>
<p class="tiny">Tiny text nobody can read on a phone</p>
"""

BAD_DARK = """<!doctype html><html lang="en"><meta charset="utf-8"><title>Bad dark</title>
<meta name="viewport" content="width=device-width, initial-scale=1">
<style>
body{font:16px sans-serif;margin:0;padding:12px;color:#111;background:#fff}
@media (prefers-color-scheme: dark){body{background:#111}}
.one{color:#222}
.ico{width:24px;height:24px;fill:#111}
</style>
<h1 class="one">Bad dark</h1>
<p class="one">Dark text that vanishes once the page turns dark.</p>
<svg class="ico" viewBox="0 0 24 24" aria-hidden="true"><path d="M2 2h20v20H2z"/></svg>
"""

ONE_LOOK = """<!doctype html><html lang="en"><meta charset="utf-8"><title>One look</title>
<meta name="viewport" content="width=device-width, initial-scale=1">
<style>body{font:16px sans-serif;color:#111;background:#fff;margin:0;padding:12px}</style><h1>One look</h1>
"""

PAGES = {"/good": GOOD, "/layout": BAD_LAYOUT, "/dark": BAD_DARK, "/one": ONE_LOOK}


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
class Design(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.server = http.server.ThreadingHTTPServer(("127.0.0.1", 0), Handler)
        threading.Thread(target=cls.server.serve_forever, daemon=True).start()
        base = "http://127.0.0.1:%d" % cls.server.server_port
        cls.rows = {}
        browser = shiplist.Browser()
        browser.start()
        try:
            for name in PAGES:
                cls.rows[name] = {r[0]: r for r in shiplist.design_rows(browser, base + name)}
        finally:
            browser.close()
            cls.server.shutdown()
            cls.server.server_close()

    def status(self, page, key):
        return self.rows[page][key][2]

    def test_a_clean_page_passes_every_responsive_and_polarity_row(self):
        got = {k: r[2] for k, r in self.rows["/good"].items()}
        self.assertEqual(set(got), {"R1", "R2", "R3", "R4", "R5", "P1", "P2", "P3", "P4"})
        self.assertEqual(set(got.values()), {"green"}, self.rows["/good"])

    def test_a_page_that_breaks_at_small_widths_is_caught_on_each_responsive_row(self):
        expected = {"R1": "red", "R2": "orange", "R3": "orange", "R4": "orange", "R5": "red"}
        self.assertEqual({k: self.status("/layout", k) for k in expected}, expected, self.rows["/layout"])

    def test_the_sideways_scroll_names_the_width_and_the_culprit(self):
        evidence = self.rows["/layout"]["R1"][3]
        self.assertRegex(evidence, r"320px")
        self.assertIn("div.wide", evidence)

    def test_dark_text_that_only_fails_in_dark_is_caught_as_polarity(self):
        self.assertEqual(self.status("/dark", "P2"), "red")
        self.assertIn("dark", self.rows["/dark"]["P2"][3])

    def test_an_icon_that_blends_into_the_dark_background_is_caught(self):
        self.assertEqual(self.status("/dark", "P3"), "orange")

    def test_a_dark_mode_without_color_scheme_leaves_native_controls_light(self):
        self.assertEqual(self.status("/dark", "P1"), "green")
        self.assertEqual(self.status("/dark", "P4"), "orange")

    def test_a_page_with_one_look_is_not_marked_down_for_having_no_dark_mode(self):
        self.assertEqual(self.status("/one", "P1"), "na")
        self.assertEqual(self.status("/one", "P4"), "na")
        self.assertEqual(self.status("/one", "P2"), "green")

    def test_every_row_has_an_evidence_line(self):
        for page in self.rows.values():
            for key, (_, name, status, evidence) in page.items():
                self.assertTrue(name and evidence, key)


class Written(unittest.TestCase):
    def test_the_ui_page_describes_every_new_row_by_the_name_the_tool_uses(self):
        tool = (ROOT / "shiplist.py").read_text(encoding="utf-8")
        listed = (ROOT / "UI.md").read_text(encoding="utf-8")
        names = dict(re.findall(r'rows\.append\(\("([RP]\d)", "([^"]+)"', tool))
        self.assertEqual(set(names), {"R1", "R2", "R3", "R4", "R5", "P1", "P2", "P3", "P4"})
        for key, name in names.items():
            self.assertRegex(listed, r"(?m)^\| %s \| %s \|" % (key, re.escape(name)))


if __name__ == "__main__":
    unittest.main()
