"""The extension decides every page row the way shiplist.py does, on the same probe data and on real pages."""
import http.server
import json
import pathlib
import sys
import threading
import unittest

ROOT = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
import shiplist  # noqa: E402
from tests.test_extension_rows import BAD, CLEAN, PAGE, PROBES  # noqa: E402

RICH = """<!doctype html><html lang="en"><head><meta charset="utf-8"><title>Rich</title>
<meta name="viewport" content="width=device-width, initial-scale=1"><link rel="manifest" href="/manifest.json">
<meta name="theme-color" content="#fff"><link rel="apple-touch-icon" href="/icon-192.png"></head>
<body><main><h1>مرحبا بكم في موقعنا الجديد اليوم مع الكثير من الكلمات العربية الطويلة هنا مرحبا بكم في موقعنا الجديد اليوم مع الكثير من الكلمات العربية الطويلة هنا مرحبا بكم في موقعنا الجديد اليوم مع الكثير من الكلمات العربية الطويلة هنا مرحبا بكم في موقعنا الجديد اليوم مع الكثير من الكلمات العربية الطويلة هنا</h1>
<p style="font-size:9px">tiny words here</p>
<div style="width:40px;height:20px;overflow:hidden;white-space:nowrap">a very long piece of text that will be cut</div>
<button style="position:absolute;left:10px;top:200px;width:80px;height:30px">One</button>
<button style="position:absolute;left:20px;top:205px;width:80px;height:30px">Two</button>
<input type="text" name="email" style="font-size:12px"><video src="/v.mp4" autoplay></video>
<a href="/x">more</a><p>Ã©Ã¨ garbled</p></main></body></html>"""
MANIFEST = json.dumps({"name": "Rich", "start_url": "/", "display": "browser", "icons": [
    {"src": "/icon-192.png", "sizes": "192x192"}]})


class Handler(http.server.BaseHTTPRequestHandler):
    def do_GET(self):
        path = self.path.split("?")[0]
        table = {"/clean": (CLEAN, "text/html; charset=utf-8"), "/bad": (BAD, "text/html; charset=utf-8"),
                 "/rich": (RICH, "text/html; charset=utf-8"), "/manifest.json": (MANIFEST, "application/json"),
                 "/icon-192.png": ("x", "image/png")}
        if path not in table:
            self.send_response(404)
            self.end_headers()
            return
        self.send_response(200)
        self.send_header("Content-Type", table[path][1])
        self.end_headers()
        self.wfile.write(table[path][0].encode())

    def log_message(self, *a):
        pass


def probe_data(browser):
    """What Python's own row functions are given for the page that is open now."""
    browser.call(shiplist.UI_HELPERS)
    design = browser.call(shiplist.DESIGN_PROBE)
    return {"ui": browser.call(shiplist.UI_BASICS), "design": design, "wcag": browser.call(shiplist.WCAG_PROBE),
            "lang": browser.call(shiplist.LANG_BASICS), "mobile": browser.call(shiplist.MOBILE_PROBE),
            "seo": browser.call(shiplist.SEO_PROBE)}


def js_decide(browser, fn, data):
    browser.evaluate("globalThis.__shiplistOptions = " + json.dumps({"decide": {"fn": fn, "data": data}}))
    return [(r["key"], r["name"], r["status"], r["evidence"]) for r in browser.evaluate(PROBES + "\n" + PAGE)["rows"]]


LONG = ["button#%d" % i for i in range(7)]
def seo_case(**changes):
    return dict({"title": "Invoices", "description": "d", "ogTitle": "t", "ogDescription": "d", "ogImage": "/og.png",
                 "canonical": "", "robots": "", "url": "https://example.com/a"}, **changes)


EDGES = {
    "seo": [seo_case(), seo_case(title="", description="", ogTitle="", ogImage=""), seo_case(title="VITE + React"),
            seo_case(title="a|b<c>" + "x" * 100), seo_case(robots="max-image-preview:none"),
            seo_case(robots="NOINDEX, nofollow"), seo_case(robots="follow,none"), seo_case(canonical="/a"),
            seo_case(canonical="https://EXAMPLE.com:443/a"), seo_case(canonical="https://other.test:8443/a"),
            seo_case(canonical="http://[broken"), seo_case(canonical="https://b\u00fccher.example/"),
            seo_case(canonical="https://x.test/", url="http://localhost:3000/"),
            seo_case(canonical="https://x.test/", url="http://[::1]:8000/"),
            seo_case(canonical="https://x.test/", url="file:///tmp/a.html")],
    "ui": [{"images": LONG, "missing": ["no page title"], "zoom": ["width=device-width, maximum-scale=1"], "broken": ["#a", "#a", "#b"]},
           {"images": ["a|b`c<d>\ne", "x" * 80, "😀" * 60, "same", "same", "same", "same"], "missing": [], "zoom": [], "broken": []}],
    "design": [{"clipped": LONG, "tiny": ["p 9px"], "overlaps": []}, {"clipped": [], "tiny": [], "overlaps": ["a overlaps b"]}],
    "wcag": [dict(unlabelled=LONG, fieldCount=7, noAutocomplete=["input"], skip=False, links=["a"] * 5, skipped=["h1 to h3"],
                  small=["b"], named=["c"], passwordCount=1, paste=[], mediaCount=2, autoplay=["video"], videoCount=1,
                  uncaptioned=["video"], bad=["x points at missing #y"]),
             dict(unlabelled=[], fieldCount=0, noAutocomplete=[], skip=True, links=[], skipped=[], small=[], named=[],
                  passwordCount=0, paste=[], mediaCount=0, autoplay=[], videoCount=0, uncaptioned=[], bad=[])],
    "lang": [{"lang": "", "script": "Latin", "share": 1, "letters": 100, "charset": "UTF-8", "mojibake": False},
             {"lang": "english", "script": "Latin", "share": 1, "letters": 100, "charset": "windows-1252", "mojibake": True},
             {"lang": "en", "script": "Arabic", "share": 0.9, "letters": 100, "charset": "utf-8", "mojibake": False},
             {"lang": "ar-SA", "script": "Arabic", "share": 0.9, "letters": 100, "charset": "UTF-8", "mojibake": False},
             {"lang": "en", "script": "Arabic", "share": 0.9, "letters": 10, "charset": "UTF-8", "mojibake": False},
             {"lang": "xx", "script": "Arabic", "share": 0.9, "letters": 100, "charset": "UTF-8", "mojibake": False}],
    "mobile": [dict(link=True, manifest=m, error="boom", icons=i, worker=False, viewport=v, theme=t, apple=a, small=s, zoom=z)
               for m, i, v, t, a, s, z in (
                   (None, [], "width=device-width", True, True, [], []),
                   ({}, [], "", False, False, ["button is 20px"], ["input text is 12px, under 16px"]),
                   (["not", "an", "object"], [], "width=device-width", True, True, [], []),
                   ("text", [], "width=device-width", True, True, [], []),
                   ({"name": "x", "start_url": "/", "display": "standalone"}, [{"src": "a", "sizes": "192x192", "ok": True},
                                                                              {"src": "b", "sizes": "512x512", "ok": False}],
                    "width = device-width", True, True, LONG, []),
                   ({"short_name": "x", "start_url": "/", "display": "minimal-ui"}, [{"src": "a", "sizes": "192x192 512x512", "ok": True}],
                    "initial-scale=1", True, False, [], []))],
}


@unittest.skipUnless(shiplist.find_chrome(), "Chrome is not installed")
class Parity(unittest.TestCase):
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

    def test_the_same_probe_data_gives_the_same_rows_in_both_languages(self):
        self.browser.open(self.base + "/clean")
        for fn, cases in EDGES.items():
            for data in cases:
                want = [tuple(r) for r in shiplist.PAGE_ROW_FUNCS[fn](data)]
                self.assertEqual(js_decide(self.browser, fn, data), want, (fn, data))

    def test_every_real_page_gets_the_same_rows_from_page_js_as_from_python(self):
        kinds = shiplist.EXTENSION_ROWS
        for path in ("/clean", "/bad", "/rich"):
            self.browser.open(self.base + path)
            data = probe_data(self.browser)
            want = {}
            for fn, probe in data.items():
                want.update({r[0]: r for r in shiplist.PAGE_ROW_FUNCS[fn](probe)})
            got = {r["key"]: (r["key"], r["name"], r["status"], r["evidence"])
                   for r in self.run_page() if kinds[r["key"]] == "page"}
            self.assertEqual(got, want, path)

    def test_the_rich_page_actually_exercises_the_rows(self):
        """Guards the fixtures: if they stopped finding anything, the parity above would prove nothing."""
        self.browser.open(self.base + "/rich")
        got = {r["key"]: r["status"] for r in self.run_page()}
        for key in ("R2", "R3", "R4", "W1", "W4", "L1", "L2", "M10", "M13"):
            self.assertIn(got[key], ("red", "orange"), key)

    def run_page(self):
        return self.browser.evaluate(PROBES + "\n" + PAGE)["rows"]

    def test_rows_not_judged_here_are_exactly_the_desktop_rows(self):
        self.browser.open(self.base + "/clean")
        out = self.browser.evaluate(PROBES + "\n" + PAGE)
        self.assertEqual({r["key"] for r in out["desktop"]},
                         {k for k, v in shiplist.EXTENSION_ROWS.items() if v == "desktop"})


if __name__ == "__main__":
    unittest.main()
