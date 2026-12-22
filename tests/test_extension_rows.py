"""extension/page.js: the page rows, decided inside the page, and what it leaves behind."""
import http.server
import json
import pathlib
import sys
import threading
import time
import unittest

ROOT = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
import shiplist  # noqa: E402

PROBES = (ROOT / "extension" / "probes.js").read_text(encoding="utf-8")
PAGE = (ROOT / "extension" / "page.js").read_text(encoding="utf-8")

CLEAN = """<!doctype html><html lang="en"><head><meta charset="utf-8"><title>Clean</title>
<meta name="viewport" content="width=device-width, initial-scale=1">
<meta name="description" content="A page that does its job."><meta property="og:title" content="Clean">
<meta property="og:description" content="A page that does its job."><meta property="og:image" content="/og.png"></head>
<body><main><h1>A clean page</h1><p>Some words that explain what this page is for and who it helps today.</p>
<label for="e">Email</label><input id="e" type="email" autocomplete="email">
<a href="#end">Jump to the end</a><h2 id="end">The end</h2></main></body></html>"""

BAD = """<!doctype html><html><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width, maximum-scale=1"></head>
<body><img src="/x.png"><input type="email" name="email"><a href="/more">click here</a>
<h2>skipped the first level</h2><h4>and another</h4><a href="#nowhere">gone</a>
<div aria-labelledby="missing">hello</div><button aria-label="Close" style="width:10px;height:10px">x</button>
<button aria-label="Save now">Done</button></body></html>"""

NAMED = """<!doctype html><html lang="en"><head><meta charset="utf-8"><title>Named</title>
<meta name="viewport" content="width=device-width, initial-scale=1"></head>
<body><main><h1>Named</h1>
<textarea class="border-input" placeholder="Type a message"></textarea>
<input class="field" name="coupon">
<input type="submit" class="go" value="Send it">
<div aria-controls="the-menu-panel-that-is-not-there" tabindex="0" class="menu" title="Open the menu"></div>
</main></body></html>"""

SLOW = CLEAN.replace("</head>", '<link rel="manifest" href="/slow.json"></head>')


class Handler(http.server.BaseHTTPRequestHandler):
    def do_GET(self):
        pages = {"/clean": CLEAN, "/bad": BAD, "/named": NAMED, "/slow": SLOW}
        path = self.path.split("?")[0]
        if path == "/slow.json":  # a manifest that takes its time, like a bad connection
            time.sleep(2)
            self.send_response(200)
            self.send_header("Content-Type", "application/json")
            self.end_headers()
            self.wfile.write(b"{}")
            return
        if path not in pages:
            self.send_response(404)
            self.end_headers()
            return
        self.send_response(200)
        self.send_header("Content-Type", "text/html; charset=utf-8")
        self.end_headers()
        self.wfile.write(pages[path].encode())

    def log_message(self, *a):
        pass


def run_page(browser, options=None):
    if options:
        browser.evaluate("globalThis.__shiplistOptions = " + json.dumps(options))
    return browser.evaluate(PROBES + "\n" + PAGE)


@unittest.skipUnless(shiplist.find_chrome(), "Chrome is not installed")
class InThePage(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.server = http.server.ThreadingHTTPServer(("127.0.0.1", 0), Handler)
        threading.Thread(target=cls.server.serve_forever, daemon=True).start()
        cls.base = "http://127.0.0.1:%d" % cls.server.server_port
        cls.browser = shiplist.Browser()
        cls.browser.start()

    @classmethod
    def tearDownClass(cls):
        cls.browser.close()
        cls.server.shutdown()
        cls.server.server_close()

    def open(self, path):
        self.browser.open(self.base + path)

    def test_a_broken_page_is_caught_on_the_rows_that_can_see_it(self):
        self.open("/bad")
        got = {r["key"]: r for r in run_page(self.browser)["rows"]}
        for key, status in (("U5", "red"), ("U7", "red"), ("U8", "red"), ("U13", "red"), ("W1", "red"),
                            ("W3", "orange"), ("W4", "orange"), ("W5", "orange"), ("W8", "orange"),
                            ("W13", "red"), ("L1", "red"), ("M10", "orange"), ("M12", "orange")):
            self.assertEqual(got[key]["status"], status, got[key])
        self.assertIn("x.png", got["U5"]["evidence"])
        self.assertIn("#nowhere", got["U13"]["evidence"])

    def test_a_finding_names_the_element_by_what_people_can_see_or_what_it_is_called(self):
        self.open("/named")
        got = {r["key"]: r for r in run_page(self.browser)["rows"]}
        w1 = got["W1"]["evidence"]
        self.assertIn('textarea.border-input "Type a message"', w1)  # the placeholder says which one
        self.assertIn("input.field[name=coupon]", w1)  # no words at all: its name attribute does
        self.assertIn('"Open the menu"', got["W13"]["evidence"])  # a title counts as words

    def test_a_long_finding_is_not_cut_in_the_middle_of_a_word_so_soon(self):
        self.open("/named")
        evidence = {r["key"]: r for r in run_page(self.browser)["rows"]}["W13"]["evidence"]
        self.assertIn("points at missing #the-menu-panel-that-is-not-there", evidence)

    def test_a_clean_page_has_no_red_or_orange_on_the_rows_that_can_see_it(self):
        self.open("/clean")
        got = {r["key"]: r for r in run_page(self.browser)["rows"] if r["status"] not in ("human", "error")}
        bad = {k: v for k, v in got.items() if v["status"] in ("red", "orange") and not k.startswith("M")}
        self.assertEqual(bad, {})

    def test_rows_and_lists_match_the_classification(self):
        self.open("/clean")
        out = run_page(self.browser)
        kinds = shiplist.EXTENSION_ROWS
        self.assertEqual({r["key"] for r in out["rows"]}, {k for k, v in kinds.items() if v in ("page", "human")})
        self.assertEqual({r["key"] for r in out["desktop"]}, {k for k, v in kinds.items() if v == "desktop"})
        self.assertEqual(set(out["folder"]), {k for k, v in kinds.items() if v == "folder"})
        for r in out["desktop"]:
            self.assertTrue(r["reason"])
        for r in out["rows"]:
            self.assertEqual(r["status"] == "human", kinds[r["key"]] == "human")

    def test_a_probe_that_throws_gives_error_rows_not_green(self):
        self.open("/clean")
        self.browser.evaluate("""(() => {
          const real = Document.prototype.querySelectorAll;
          document.querySelectorAll = function (s) { if (s === "video,audio,marquee,blink") throw new Error("boom"); return real.call(this, s); };
        })()""")
        got = {r["key"]: r for r in run_page(self.browser)["rows"]}
        for key in ("W1", "W3", "W13"):
            self.assertEqual(got[key]["status"], "error", got[key])
            self.assertIn("could not run", got[key]["evidence"])
        self.assertIn(got["U7"]["status"], ("green", "red"))  # other probes still answered
        self.assertIn("L1", got)

    def test_run_twice_gives_the_same_answer_and_leaves_nothing_behind(self):
        self.open("/bad")
        before = self.browser.evaluate("document.documentElement.outerHTML")
        first = run_page(self.browser)
        second = run_page(self.browser)
        self.assertEqual(first, second)
        self.assertEqual(self.browser.evaluate("document.documentElement.outerHTML"), before)
        left = self.browser.evaluate(
            "['__shiplist','__shiplistProbes','__shiplistOptions','__looks'].filter((n) => n in globalThis)")
        self.assertEqual(left, [])

    def test_a_page_that_defines_its_own_helper_name_gets_it_back(self):
        self.open("/clean")
        self.browser.evaluate("globalThis.__shiplist = 'the page owns this'")
        run_page(self.browser)
        self.assertEqual(self.browser.evaluate("globalThis.__shiplist"), "the page owns this")

    def test_a_page_still_loading_is_flagged(self):
        self.open("/clean")
        self.browser.evaluate("Object.defineProperty(document, 'readyState', { get: () => 'loading', configurable: true })")
        self.assertTrue(run_page(self.browser)["loading"])
        self.open("/clean")
        self.assertFalse(run_page(self.browser)["loading"])

    def test_a_run_that_takes_too_long_says_so_and_keeps_the_rest(self):
        self.open("/slow")
        out = run_page(self.browser, {"deadlineMs": 500})
        got = {r["key"]: r for r in out["rows"]}
        self.assertTrue(out["hitDeadline"])
        for key in ("M10", "M12", "M13"):
            self.assertEqual(got[key]["status"], "error", got[key])
            self.assertIn("ran out of time", got[key]["evidence"])
        self.assertEqual(got["U5"]["status"], "green")

    def test_the_answer_names_the_page_and_how_it_was_seen(self):
        self.open("/clean")
        out = run_page(self.browser)
        self.assertEqual(out["url"], self.base + "/clean")
        self.assertEqual(out["title"], "Clean")
        self.assertIn(out["scheme"], ("light", "dark"))
        self.assertGreater(out["width"], 0)


if __name__ == "__main__":
    unittest.main()
