"""Sharing and search rows (S): optional, never scored and never red."""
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

GOOD = {"title": "Invoices for freelancers", "description": "Send an invoice in a minute.", "ogTitle": "Invoices",
        "ogDescription": "Send an invoice in a minute.", "ogImage": "https://example.com/og.png",
        "canonical": "https://example.com/", "robots": ""}
FINE = {"image": "", "header": "", "blocked": False}


def judged(address="https://example.com/", outside=None, **changes):
    rows = shiplist.judge_seo(address, dict(GOOD, **changes), dict(FINE, **(outside or {})))
    return {r[0]: (r[2], r[3]) for r in rows}


class Judged(unittest.TestCase):
    def test_a_well_set_up_page_is_green(self):
        self.assertEqual([v[0] for v in judged().values()], ["green"] * 4)

    def test_a_missing_or_starter_title_is_orange(self):
        for title in ("", "React App", "Vite + React + TS", "Create Next App", "Document"):
            self.assertEqual(judged(title=title)["S1"][0], "orange", title)

    def test_a_missing_description_is_orange(self):
        status, why = judged(description="")["S1"]
        self.assertEqual(status, "orange")
        self.assertIn("description", why)

    def test_a_preview_names_what_is_missing(self):
        status, why = judged(ogTitle="", ogImage="")["S2"]
        self.assertEqual(status, "orange")
        self.assertIn("og:title", why)
        self.assertIn("og:image", why)

    def test_a_preview_image_that_does_not_load_is_orange(self):
        status, why = judged(outside={"image": "answered 404"})["S2"]
        self.assertEqual(status, "orange")
        self.assertIn("404", why)

    def test_each_way_of_telling_search_engines_to_stay_away_is_named(self):
        self.assertIn("meta", judged(robots="noindex, nofollow")["S3"][1])
        self.assertIn("X-Robots-Tag", judged(outside={"header": "noindex"})["S3"][1])
        self.assertIn("robots.txt", judged(outside={"blocked": True})["S3"][1])
        for got in (judged(robots="none"), judged(outside={"blocked": True})):
            self.assertEqual(got["S3"][0], "orange")

    def test_a_canonical_on_another_host_is_orange(self):
        status, why = judged(canonical="https://preview-123.example.app/")["S4"]
        self.assertEqual(status, "orange")
        self.assertIn("preview-123.example.app", why)

    def test_canonical_is_not_judged_when_absent_or_tested_locally(self):
        self.assertEqual(judged(canonical="")["S4"][0], "na")
        for local in ("http://localhost:3000/", "http://127.0.0.1:8000/", "file:///tmp/index.html"):
            self.assertEqual(judged(address=local)["S4"][0], "na", local)

    def test_nothing_is_ever_red(self):
        worst = judged(title="", description="", ogTitle="", ogDescription="", ogImage="", canonical="https://x.test/",
                       robots="noindex", outside={"header": "noindex", "blocked": True})
        self.assertNotIn("red", [v[0] for v in worst.values()])

    def test_only_the_noindex_and_none_directives_hide_a_page(self):
        for fine in ("max-image-preview:none", "max-snippet:-1, max-video-preview: none", "index, follow"):
            self.assertEqual(judged(robots=fine)["S3"][0], "green", fine)
            self.assertEqual(judged(outside={"header": fine})["S3"][0], "green", fine)
        for hidden in ("NOINDEX", "follow, none"):
            self.assertEqual(judged(robots=hidden)["S3"][0], "orange", hidden)
        self.assertEqual(judged(outside={"header": "googlebot: noindex"})["S3"][0], "orange")

    def test_a_canonical_that_is_not_an_address_is_said_so(self):
        status, why = judged(canonical="http://[broken")["S4"]
        self.assertEqual(status, "orange")
        self.assertIn("not a valid address", why)

    def test_from_inside_the_page_it_says_what_it_did_not_check(self):
        rows = {r[0]: r for r in shiplist.seo_page_rows(dict(GOOD, url="https://example.com/"))}
        self.assertEqual([r[2] for r in rows.values()], ["green"] * 4)
        self.assertIn("image is not loaded", rows["S2"][3])
        self.assertIn("robots.txt", rows["S3"][3])
        self.assertIn("desktop tool", rows["S3"][3])

    def test_text_from_the_page_is_inert(self):
        why = judged(canonical="https://a.test/|<b>`x`")["S4"][1]
        for bad in "|<>`":
            self.assertNotIn(bad, why)


PAGE = """<!doctype html><html lang="en"><meta charset="utf-8"><title>%s</title>
<meta name="viewport" content="width=device-width, initial-scale=1"><link rel="icon" href="data:,">%s<h1>Hello</h1>"""
SHARE = """<meta name="description" content="A page about invoices."><meta property="og:title" content="Invoices">
<meta property="og:description" content="A page about invoices."><meta property="og:image" content="/og.png">"""


class Pages(http.server.BaseHTTPRequestHandler):
    def do_GET(self):
        kind, body = "text/html", None
        if self.path == "/good":
            body = PAGE % ("Invoices for freelancers", SHARE)
        elif self.path == "/hidden":  # the image address answers, but with a page rather than a picture
            body = PAGE % ("React App", SHARE.replace("/og.png", "/missing") + '<meta name="robots" content="noindex">')
        elif self.path == "/og.png":
            kind, body = "image/png", "png"
        elif self.path == "/missing":
            body = "not a picture"
        self.send_response(200 if body is not None else 404)
        self.send_header("Content-Type", kind)
        self.end_headers()
        self.wfile.write((body or "").encode())

    def log_message(self, *args):
        pass


def table(out):
    return dict(re.findall(r"^\| (S\d) \| [^|]+ \| \S+ (Green|Orange|Red|N/A) \|", out, re.M))


@unittest.skipUnless(shiplist.find_chrome(), "Chrome is not installed")
class InChrome(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.server = http.server.ThreadingHTTPServer(("127.0.0.1", 0), Pages)
        threading.Thread(target=cls.server.serve_forever, daemon=True).start()
        base = "http://127.0.0.1:%d" % cls.server.server_port
        run = lambda *a: subprocess.run([sys.executable, str(ROOT / "shiplist.py")] + list(a),
                                        capture_output=True, text=True, timeout=240)
        cls.good = run("ui", base + "/good", "--seo")
        cls.hidden = run("ui", base + "/hidden", "--seo")
        cls.plain = run("ui", base + "/good")

    @classmethod
    def tearDownClass(cls):
        cls.server.shutdown()
        cls.server.server_close()

    def test_the_rows_are_read_from_the_live_page(self):
        self.assertEqual(table(self.good.stdout), {"S1": "Green", "S2": "Green", "S3": "Green", "S4": "N/A"},
                         self.good.stdout + self.good.stderr)
        self.assertIn("## Sharing and search (optional)", self.good.stdout)

    def test_a_hidden_starter_page_is_told_so(self):
        got = table(self.hidden.stdout)
        self.assertEqual((got["S1"], got["S2"], got["S3"]), ("Orange", "Orange", "Orange"), self.hidden.stdout)

    def test_the_rows_appear_only_when_asked_and_change_no_score(self):
        self.assertEqual(table(self.plain.stdout), {})
        self.assertEqual(shiplist.read_report(self.good.stdout), {})


class InTheExtension(unittest.TestCase):
    def test_the_four_rows_are_judged_on_the_page(self):
        for n in range(1, 5):
            self.assertEqual(shiplist.EXTENSION_ROWS["S%d" % n], "page")
            self.assertEqual(shiplist.EXTENSION_NAMES["S%d" % n], shiplist.SEO_NAME["S%d" % n])


class Command(unittest.TestCase):
    def test_run_without_an_address_says_the_rows_need_one(self):
        done = subprocess.run([sys.executable, str(ROOT / "shiplist.py"), "run", str(ROOT / "brand"), "--seo",
                               "--no-osv"], capture_output=True, text=True, timeout=240)
        self.assertIn("--seo needs --url", done.stdout)

    def test_the_docs_say_how_to_ask_for_them(self):
        for name in ("README.md", "UI.md", "SKILL.md"):
            self.assertIn("--seo", (ROOT / name).read_text(encoding="utf-8"), name)


if __name__ == "__main__":
    unittest.main()
