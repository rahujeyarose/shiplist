"""The Chrome driver of shiplist.py. Needs a real Chrome; skipped without one."""
import http.server
import os
import pathlib
import sys
import threading
import time
import unittest

ROOT = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
import shiplist  # noqa: E402

HAVE_CHROME = bool(shiplist.find_chrome())


class Site(http.server.BaseHTTPRequestHandler):
    pages, seen = {}, []

    def do_GET(self):
        Site.seen.append(("GET", self.path))
        body = Site.pages.get(self.path.split("?")[0], "<title>none</title>")
        self.send_response(200)
        self.send_header("Content-Type", "text/html; charset=utf-8")
        self.end_headers()
        self.wfile.write(body.encode())

    def do_POST(self):
        Site.seen.append(("POST", self.path))
        self.send_response(204)
        self.end_headers()

    def log_message(self, *a):
        pass


@unittest.skipUnless(HAVE_CHROME, "Chrome is not installed")
class Driver(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.server = http.server.ThreadingHTTPServer(("127.0.0.1", 0), Site)
        threading.Thread(target=cls.server.serve_forever, daemon=True).start()
        cls.base = "http://127.0.0.1:%d" % cls.server.server_port

    @classmethod
    def tearDownClass(cls):
        cls.server.shutdown()
        cls.server.server_close()

    def setUp(self):
        Site.pages, Site.seen = {}, []
        self.browser = shiplist.Browser()
        self.browser.start()

    def tearDown(self):
        self.browser.close()

    def test_it_runs_javascript_in_the_page_and_returns_the_answer(self):
        Site.pages["/a"] = "<title>Hello</title><p id=x>hi</p>"
        self.browser.open(self.base + "/a")
        self.assertEqual(self.browser.evaluate("document.title"), "Hello")
        self.assertEqual(self.browser.evaluate("[1, {a: 2}]"), [1, {"a": 2}])

    def test_a_javascript_error_in_the_expression_is_raised(self):
        self.browser.open(self.base + "/a")
        with self.assertRaises(shiplist.ChromeError):
            self.browser.evaluate("nope.nope")

    def test_a_post_is_blocked_and_a_get_is_not(self):
        Site.pages["/p"] = ("<title>p</title><script>fetch('/w',{method:'POST'});fetch('/r');</script>")
        self.browser.open(self.base + "/p")
        self.browser.pump(1)
        self.assertIn(("GET", "/r"), Site.seen)
        self.assertNotIn(("POST", "/w"), Site.seen)

    def test_a_dialog_does_not_stall_the_page(self):
        Site.pages["/d"] = "<title>d</title><script>alert('hi'); confirm('x');</script>"
        self.browser.open(self.base + "/d")
        self.assertEqual(self.browser.evaluate("document.title"), "d")

    def test_a_phone_screen_is_375_wide_and_a_desktop_1280(self):
        Site.pages["/a"] = '<title>a</title><meta name="viewport" content="width=device-width">'
        self.browser.open(self.base + "/a", screen=shiplist.PHONE)
        self.assertEqual(self.browser.evaluate("innerWidth"), 375)
        self.browser.open(self.base + "/a")
        self.assertEqual(self.browser.evaluate("innerWidth"), 1280)

    def test_the_colour_scheme_and_reduced_motion_are_emulated(self):
        Site.pages["/a"] = "<title>a</title>"
        self.browser.open(self.base + "/a", scheme="dark", motion="reduce")
        self.assertTrue(self.browser.evaluate("matchMedia('(prefers-color-scheme: dark)').matches"))
        self.assertTrue(self.browser.evaluate("matchMedia('(prefers-reduced-motion: reduce)').matches"))

    def test_console_errors_and_failed_requests_are_collected(self):
        Site.pages["/e"] = "<title>e</title><script>console.error('boom');</script>"
        self.browser.open(self.base + "/e")
        self.assertTrue(any("boom" in p for p in self.browser.problems))

    def test_a_key_press_reaches_the_page(self):
        Site.pages["/k"] = ("<title>k</title><input id=i><script>window.keys=[];addEventListener('keydown',"
                            "e=>keys.push(e.key))</script>")
        self.browser.open(self.base + "/k")
        self.browser.press("Tab", "Tab", 9)
        self.browser.pump(0.2)
        self.assertEqual(self.browser.evaluate("keys"), ["Tab"])

    def test_closing_stops_chrome_and_removes_the_profile(self):
        pid, profile = self.browser.pid, self.browser.profile
        self.assertTrue(os.path.isdir(profile))
        self.browser.close()
        self.assertFalse(os.path.exists(profile))
        time.sleep(0.3)
        with self.assertRaises(OSError):
            os.kill(pid, 0)


class Missing(unittest.TestCase):
    def test_no_chrome_is_a_clear_error_not_a_crash(self):
        old = os.environ.get("CHROME_PATH")
        try:
            os.environ["CHROME_PATH"] = "/no/such/chrome"
            from unittest import mock
            with mock.patch.object(shiplist, "CHROMES", ["/no/such/other"]):
                self.assertIsNone(shiplist.find_chrome())
                with self.assertRaises(shiplist.ChromeError) as caught:
                    shiplist.Browser().start()
                self.assertIn("Chrome", str(caught.exception))
        finally:
            if old is None:
                os.environ.pop("CHROME_PATH", None)
            else:
                os.environ["CHROME_PATH"] = old


if __name__ == "__main__":
    unittest.main()
