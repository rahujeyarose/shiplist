"""The UI rows of shiplist.py, run in a real Chrome against a faulty page and a clean one."""
import pathlib
import re
import subprocess
import sys
import threading
import time
import unittest
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

ROOT = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
import shiplist  # noqa: E402

BAD = """<!doctype html><meta charset="utf-8"><meta name="viewport" content="width=device-width, user-scalable=no">
<style>
a:focus-visible{outline:3px solid blue}
#panel{display:none}#panel:target{display:block}
.quiet,.quiet:focus,.quiet:focus-visible{outline:none;border:0;background:#eee;color:#000;padding:12px}
.faint{color:#bbb;background:#fff}
.wide{width:700px;height:10px}
.tiny{width:16px;height:16px;padding:0;border:0}
.spin{animation:spin 1s linear infinite}@keyframes spin{to{transform:rotate(360deg)}}
</style>
<a id="open" href="#panel">Open details</a>
<div id="panel"><p>Details</p></div>
<button class="quiet">No focus style</button>
<div onclick="void 0" style="cursor:pointer">Only a mouse can press me</div>
<button style="width:40px;height:40px"></button>
<img src="data:image/gif;base64,R0lGODlhAQABAIAAAP///wAAACH5BAEAAAAALAAAAAABAAEAAAICRAEAOw==">
<p class="faint">Hard to read</p>
<div class="wide"></div>
<button class="tiny" aria-label="Tiny">x</button>
<p class="spin">Spinning</p>
<a href="#nowhere">Broken in-page link</a>
<script>
const open = document.getElementById("open");
addEventListener("keydown", (e) => { if (e.key === "Escape" && location.hash) { location.hash = ""; open.focus(); } });
console.error("boom");
</script>
"""

GOOD = """<!doctype html><html lang="en"><meta charset="utf-8"><title>Clean page</title>
<meta name="viewport" content="width=device-width, initial-scale=1">
<link rel="icon" href="data:,">
<style>
body{font:16px sans-serif;color:#111;background:#fff}
a,button{display:inline-block;padding:12px;font:inherit}
:focus-visible{outline:3px solid #0060df}
#panel{display:none}#panel:target{display:block}
</style>
<h1>Clean page</h1>
<a id="open" href="#panel">Open details</a>
<div id="panel"><p>Details</p><a href="#">Close</a></div>
<button type="button" onclick="fetch('/delete', {method: 'POST'})">Save</button>
<button type="button" onclick="document.getElementById('more').hidden = false">Show more</button>
<div id="more" hidden><p>More</p><p>text</p></div>
<script>
const open = document.getElementById("open");
let byKey = false;
open.addEventListener("click", (e) => byKey = e.detail === 0);
addEventListener("keydown", (e) => {
  if (e.key !== "Escape" || !location.hash) return;
  location.hash = "";
  if (byKey) open.focus(); else document.activeElement.blur();
});
</script>
"""


class Pages(BaseHTTPRequestHandler):
    posts = []

    def do_GET(self):
        if self.path.startswith("/slow"):
            time.sleep(4)
        body = {"/bad": BAD, "/good": GOOD, "/slow": GOOD}.get(self.path.split("?")[0].split("#")[0])
        self.send_response(200 if body else 404)
        self.send_header("Content-Type", "text/html; charset=utf-8")
        self.end_headers()
        self.wfile.write((body or "").encode())

    def do_POST(self):
        Pages.posts.append(self.path)
        self.send_response(204)
        self.end_headers()

    def log_message(self, *args):
        pass


def run(*args):
    return subprocess.run([sys.executable, str(ROOT / "shiplist.py"), "ui", *args], capture_output=True, text=True,
                          timeout=300)


def results(out):
    return {k: status for k, status in re.findall(r"^\| (U\d+) \| [^|]+\| \S+ (Green|Orange|Red|N/A) \|", out, re.M)}


@unittest.skipUnless(shiplist.find_chrome(), "Chrome is not installed")
class Browser(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        server = ThreadingHTTPServer(("127.0.0.1", 0), Pages)
        threading.Thread(target=server.serve_forever, daemon=True).start()
        base = "http://127.0.0.1:%d" % server.server_port
        cls.bad, cls.good = run(base + "/bad"), run(base + "/good")
        cls.slow = run(base + "/slow")
        server.shutdown()
        server.server_close()

    def test_the_faulty_page_is_caught_on_every_automatic_check(self):
        got = results(self.bad.stdout)
        expected = {"U1": "Orange", "U2": "Red", "U3": "Red", "U4": "Red", "U5": "Red", "U6": "Red", "U7": "Red",
                    "U8": "Red", "U9": "Red", "U10": "Orange", "U11": "Orange", "U12": "Red", "U13": "Red"}
        self.assertEqual(got, expected, self.bad.stdout + self.bad.stderr)
        self.assertEqual(self.bad.returncode, 1)

    def test_the_clean_page_passes(self):
        got = results(self.good.stdout)
        self.assertEqual(len(got), 13, self.good.stdout + self.good.stderr)
        self.assertEqual(set(got.values()), {"Green"}, self.good.stdout)
        self.assertEqual(self.good.returncode, 0)

    def test_a_slow_site_is_still_checked_to_the_end(self):
        self.assertEqual(self.slow.returncode, 0, self.slow.stdout + self.slow.stderr)
        self.assertEqual(len(results(self.slow.stdout)), 13)

    def test_pressing_buttons_sends_nothing_to_the_server(self):
        self.assertEqual(Pages.posts, [])

    def test_the_table_does_not_disturb_the_score(self):
        self.assertEqual(shiplist.read_report(self.bad.stdout), {})

    def test_a_bad_address_says_so(self):
        done = run("ftp://nope")
        self.assertEqual(done.returncode, 2)
        self.assertIn("http", done.stderr)


@unittest.skipUnless(shiplist.find_chrome(), "Chrome is not installed")
class OurOwnSite(unittest.TestCase):
    def test_the_shiplist_site_passes_its_own_ui_check(self):
        done = run((ROOT / "site" / "index.html").as_uri())
        got = results(done.stdout)
        self.assertEqual(len(got), 13, done.stdout + done.stderr)
        self.assertEqual(set(got.values()), {"Green"}, done.stdout)

    def test_so_does_the_error_page(self):
        done = run((ROOT / "site" / "404.html").as_uri())
        self.assertEqual(done.returncode, 0, done.stdout + done.stderr)
        self.assertNotIn("Orange", done.stdout.split("| # |")[1])




def text(name):
    return (ROOT / name).read_text(encoding="utf-8")


class Written(unittest.TestCase):
    def test_the_list_names_every_row_the_tool_runs(self):
        tool = dict(re.findall(r'(?:row|verdict)\("(U\d+)", "([^"]+)"', text("shiplist.py")))
        listed = dict(re.findall(r"(?m)^\| (U\d+) \| ([^|]+?) \|", text("UI.md")))
        self.assertEqual(len(tool), 13)
        self.assertEqual({k: listed.get(k) for k in tool}, tool)
        self.assertEqual(sorted(listed, key=lambda k: int(k[1:])), ["U%d" % i for i in range(1, 24)])

    def test_the_ui_page_can_be_found(self):
        for name, link in (("README.md", "(UI.md)"), ("LIST.md", "(UI.md)"), ("REPORT.md", "(UI.md)"),
                           ("SCAN.md", "(UI.md)"), ("topics/10-final-pass.md", "(../UI.md)")):
            self.assertIn(link, text(name), name)
        self.assertIn("shiplist.py ui", text("SKILL.md"))
        self.assertIn("UI.md", text("SKILL.md"))

    def test_the_scorecard_shows_the_ui_rows(self):
        self.assertIn("13 of 13 passed", text("site/index.html"))
        self.assertEqual(len(re.findall(r"(?m)^\| U\d+ \| [^|]+\| 🟢 Green \|", text("SCORECARD.md"))), 13)


if __name__ == "__main__":
    unittest.main()
