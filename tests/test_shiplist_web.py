"""Tests for the web probes of shiplist.py: exposed files, CORS and security headers (9, 18, 21)."""
import contextlib
import http.server
import io
import json
import pathlib
import re
import sys
import threading
import unittest

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent))
import shiplist  # noqa: E402

SECRET = "sk-THIS-MUST-NEVER-BE-PRINTED"


class Headers(unittest.TestCase):
    full = {"Content-Security-Policy": "default-src 'self'", "Strict-Transport-Security": "max-age=1",
            "X-Content-Type-Options": "nosniff", "Referrer-Policy": "no-referrer"}

    def grade(self, headers, url="https://example.com/"):
        return shiplist.grade_headers(url, headers).status

    def test_all_present(self):
        self.assertEqual(self.grade(self.full), "green")
        self.assertEqual(self.grade({k.lower(): v for k, v in self.full.items()}), "green")

    def test_a_smaller_header_missing_is_orange(self):
        self.assertEqual(self.grade({k: v for k, v in self.full.items() if k != "Referrer-Policy"}), "orange")

    def test_report_only_policy_is_orange(self):
        h = dict(self.full)
        h["Content-Security-Policy-Report-Only"] = h.pop("Content-Security-Policy")
        self.assertEqual(self.grade(h), "orange")

    def test_no_policy_or_no_https_is_red(self):
        self.assertEqual(self.grade({k: v for k, v in self.full.items() if k != "Content-Security-Policy"}), "red")
        self.assertEqual(self.grade(self.full, "http://example.com/"), "red")

    def test_only_web_addresses_are_requested(self):
        self.assertEqual(shiplist.scan_headers("file:///etc/hosts").status, "untested")
        self.assertEqual(shiplist.scan_headers(None).status, "untested")


class Server(unittest.TestCase):
    """A real web server on this machine. routes: path -> (status, headers, body)."""

    def setUp(self):
        test = self
        self.routes, self.cors, self.seen = {}, None, []
        self.shut_after = None  # answer 403 to everything after this many requests

        class Handler(http.server.BaseHTTPRequestHandler):
            def answer(self):
                test.seen.append((self.command, self.path))
                status, headers, body = test.routes.get(self.path, test.routes.get("*", (404, {}, b"nope")))
                headers = dict(headers)
                if test.shut_after is not None and len(test.seen) > test.shut_after:
                    status, headers, body = 403, {}, b""
                if test.cors:
                    headers.update(test.cors(self.command, self.headers.get("Origin")))
                self.send_response(status)
                for k, v in headers.items():
                    self.send_header(k, v)
                self.send_header("Content-Length", str(len(body)))
                self.end_headers()
                self.wfile.write(body)

            do_GET = do_OPTIONS = answer

            def log_message(self, *args):
                pass

        self.server = http.server.ThreadingHTTPServer(("127.0.0.1", 0), Handler)
        self.url = "http://127.0.0.1:%d/" % self.server.server_address[1]
        threading.Thread(target=self.server.serve_forever, daemon=True).start()
        self.routes["/"] = (200, {}, b"<!doctype html><p>home")

    def tearDown(self):
        self.server.shutdown()
        self.server.server_close()


class ExposedFiles(Server):
    def test_nothing_served_is_green(self):
        self.assertEqual(shiplist.scan_exposed(self.url).status, "green")

    def test_a_catch_all_page_is_not_a_leak(self):
        self.routes["*"] = (200, {}, b"<!doctype html><script>a = 1\n</script>CREATE TABLE")
        self.assertEqual(shiplist.scan_exposed(self.url).status, "green")

    def test_each_kind_of_file_is_black_and_its_content_is_never_printed(self):
        files = {"/.env": ("# keys\nexport API_KEY=%s\n" % SECRET).encode(),
                 "/.git/config": b"[core]\n\tbare = false\n",
                 "/backup.zip": b"PK\x03\x04rest",
                 "/dump.sql": b"-- dump\nCREATE TABLE users (id int);",
                 "/db.sqlite3": b"SQLite format 3\x00rest"}
        for path, body in files.items():
            self.routes = {"/": (200, {}, b"<p>home"), path: (200, {}, body)}
            r = shiplist.scan_exposed(self.url)
            self.assertEqual(r.status, "black", path)
            self.assertIn(path, r.detail)
            self.assertNotIn(SECRET, r.detail)

    def test_an_app_in_a_folder_is_tested_there_and_at_the_top(self):
        self.routes["/app/"] = (200, {}, b"<p>app")
        self.routes["/app/.env"] = (200, {}, b"A=1\n")
        self.assertIn("/app/.env", shiplist.scan_exposed(self.url + "app/").detail)
        self.assertIn(("GET", "/.env"), self.seen)

    def test_blocked_answers_are_not_a_pass(self):
        self.routes["*"] = (429, {}, b"slow down")
        self.assertEqual(shiplist.scan_exposed(self.url).status, "untested")
        self.routes["*"] = (404, {}, b"")
        self.routes["/.env"] = (500, {}, b"")
        self.assertEqual(shiplist.scan_exposed(self.url).status, "orange")

    def test_a_bot_challenge_is_not_a_pass(self):
        self.routes["*"] = (403, {"x-vercel-mitigated": "challenge"}, b"")
        self.assertEqual(shiplist.scan_exposed(self.url).status, "untested")
        self.routes["*"] = (403, {"cf-mitigated": "challenge"}, b"")
        self.assertEqual(shiplist.scan_exposed(self.url).status, "untested")

    def test_a_site_that_starts_refusing_everything_is_not_a_pass(self):
        self.shut_after = 3
        r = shiplist.scan_exposed(self.url)
        self.assertEqual(r.status, "untested")
        self.assertIn("stopped", r.detail)

    def test_no_site_is_not_a_pass(self):
        self.assertEqual(shiplist.scan_exposed(None).status, "untested")
        self.assertEqual(shiplist.scan_exposed("file:///etc/hosts").status, "untested")
        self.routes["/"] = (500, {}, b"")
        self.assertEqual(shiplist.scan_exposed(self.url).status, "untested")


class Cors(Server):
    def setUp(self):
        super().setUp()
        self.routes["/api"] = (200, {}, b"{}")
        self.api = [self.url + "api"]

    def policy(self, allow, credentials=False, methods=("GET", "OPTIONS")):
        def headers(method, origin):
            if method not in methods:
                return {}
            h = {"Access-Control-Allow-Origin": origin if allow == "echo" else allow}
            if credentials:
                h["Access-Control-Allow-Credentials"] = "true"
            return h
        self.cors = headers

    def grade(self):
        return shiplist.scan_cors(self.url, self.api).status

    def test_a_stranger_kept_out_is_green(self):
        self.assertEqual(self.grade(), "green")
        self.policy("https://my-app.example")
        self.assertEqual(self.grade(), "green")

    def test_any_site_with_sign_in_cookies_is_red(self):
        self.policy("echo", credentials=True)
        self.assertEqual(self.grade(), "red")
        self.policy("null", credentials=True)
        self.assertEqual(self.grade(), "red")

    def test_any_site_without_cookies_is_orange(self):
        self.policy("*")
        self.assertEqual(self.grade(), "orange")
        self.policy("echo")
        self.assertEqual(self.grade(), "orange")

    def test_the_preflight_answer_counts_too(self):
        self.routes["/api"] = (405, {}, b"")
        self.assertEqual(self.grade(), "green")
        self.policy("echo", credentials=True, methods=("OPTIONS",))
        self.assertEqual(self.grade(), "red")

    def test_a_missing_or_failing_address_is_not_a_pass(self):
        self.api = [self.url + "wrong"]
        self.assertEqual(self.grade(), "untested")

    def test_a_bot_challenge_is_not_a_pass(self):
        self.routes["/api"] = (403, {"x-vercel-mitigated": "challenge"}, b"")
        r = shiplist.scan_cors(self.url, self.api)
        self.assertEqual(r.status, "untested")
        self.assertIn("bot protection", r.detail)

    def test_one_untested_address_blocks_green(self):
        self.api.append(self.url + "wrong")
        self.assertEqual(self.grade(), "orange")

    def test_without_an_api_address_only_a_real_hole_is_reported(self):
        self.assertEqual(shiplist.scan_cors(self.url, None).status, "untested")
        self.policy("*")
        self.assertEqual(shiplist.scan_cors(self.url, None).status, "untested")
        self.policy("echo", credentials=True)
        self.assertEqual(shiplist.scan_cors(self.url, None).status, "red")
        self.assertEqual(shiplist.scan_cors(None, None).status, "untested")


class Order(Server):
    def test_file_probing_runs_last_and_the_table_stays_in_number_order(self):
        out = io.StringIO()
        with contextlib.redirect_stdout(out):
            shiplist.main(["run", str(pathlib.Path(__file__).parent), "--url", self.url, "--api", self.url])
        first_probe = self.seen.index(("GET", "/.env"))
        self.assertNotIn(("OPTIONS", "/"), self.seen[first_probe:])
        rows = [int(n) for n in re.findall(r"(?m)^\| (\d+) \|", out.getvalue())]
        self.assertEqual(rows, sorted(rows))


class Debug(Server):
    def test_a_stack_trace_on_a_missing_page_is_red(self):
        self.routes["*"] = (500, {}, b"Traceback (most recent call last):\n  File app.py")
        self.assertEqual(shiplist.scan_debug(self.url).status, "red")

    def test_a_framework_debug_screen_is_red(self):
        self.routes["*"] = (404, {}, b"<h1>Page not found</h1> You're seeing this error because you have DEBUG = True")
        self.assertEqual(shiplist.scan_debug(self.url).status, "red")

    def test_a_clean_404_is_green(self):
        self.routes["*"] = (404, {}, b"<h1>Not here</h1><a href='/'>Home</a>")
        self.assertEqual(shiplist.scan_debug(self.url).status, "green")

    def test_an_unreachable_site_is_not_a_pass(self):
        self.assertEqual(shiplist.scan_debug("http://127.0.0.1:1/").status, "untested")

    def test_no_address_is_not_a_pass(self):
        self.assertEqual(shiplist.scan_debug(None).status, "untested")


class Admin(Server):
    def test_an_open_admin_page_is_red(self):
        self.routes["/admin"] = (200, {}, b"<h1>Admin</h1><table>All users</table>")
        r = shiplist.scan_admin(self.url)
        self.assertEqual(r.status, "red")
        self.assertIn("/admin", r.detail)

    def test_a_login_wall_is_not_red_and_not_green(self):
        self.routes["/admin"] = (200, {}, b"<h1>Admin</h1><input type='password'>")
        self.assertEqual(shiplist.scan_admin(self.url).status, "human")

    def test_a_redirect_or_refusal_is_not_red(self):
        self.routes["/admin"] = (403, {}, b"no")
        self.assertEqual(shiplist.scan_admin(self.url).status, "human")

    def test_a_catch_all_app_page_is_not_a_finding(self):
        self.routes["*"] = (200, {}, b"<div id=root>admin dashboard app shell</div>")
        self.assertEqual(shiplist.scan_admin(self.url).status, "human")

    def test_nothing_is_ever_green(self):
        self.assertNotEqual(shiplist.scan_admin(self.url).status, "green")


class Errors(Server):
    def test_a_custom_404_with_a_way_back_is_green(self):
        self.routes["*"] = (404, {}, b"<h1>Lost?</h1><a href='/'>Go home</a>")
        self.assertEqual(shiplist.scan_errors(self.url).status, "green")

    def test_a_bare_default_error_page_is_orange(self):
        self.routes["*"] = (404, {}, b"Cannot GET /x")
        self.assertEqual(shiplist.scan_errors(self.url).status, "orange")

    def test_a_blank_error_page_is_orange(self):
        self.routes["*"] = (404, {}, b"")
        self.assertEqual(shiplist.scan_errors(self.url).status, "orange")

    def test_a_site_that_answers_200_for_missing_pages_needs_a_person(self):
        self.routes["*"] = (200, {}, b"<p>app")
        self.assertEqual(shiplist.scan_errors(self.url).status, "human")


class Cookies(unittest.TestCase):
    def test_a_cookie_without_flags_is_orange_and_a_safe_one_is_fine(self):
        base = {"strict-transport-security": "x", "x-content-type-options": "nosniff", "referrer-policy": "x",
                "content-security-policy": "default-src 'self'"}
        weak = shiplist.grade_headers("https://x.example/", dict(base, **{"Set-Cookie": "sid=1; Path=/"}))
        self.assertEqual(weak.status, "orange")
        self.assertIn("cookie", weak.detail)
        safe = shiplist.grade_headers("https://x.example/", dict(base, **{"Set-Cookie": "sid=1; Secure; HttpOnly; SameSite=Lax"}))
        self.assertEqual(safe.status, "green")

    def test_http_that_does_not_move_to_https_is_orange(self):
        stay = lambda url, *a, **k: (200, {}, b"", url)  # noqa: E731
        move = lambda url, *a, **k: (200, {}, b"", url.replace("http://", "https://"))  # noqa: E731
        self.assertEqual(shiplist.https_redirect_note("https://x.example/", stay), "http:// is not sent to https://")
        self.assertIsNone(shiplist.https_redirect_note("https://x.example/", move))


class RedirectWiring(unittest.TestCase):
    def test_a_site_whose_http_stays_http_cannot_be_green(self):
        from unittest import mock
        good = {"strict-transport-security": "x", "x-content-type-options": "nosniff", "referrer-policy": "x",
                "content-security-policy": "default-src 'self'"}

        class Response:
            headers = good

            def geturl(self):
                return "https://x.example/"

            def __enter__(self):
                return self

            def __exit__(self, *a):
                return False
        with mock.patch.object(shiplist, "urlopen", return_value=Response()):
            with mock.patch.object(shiplist, "https_redirect_note", return_value="http:// is not sent to https://"):
                r = shiplist.scan_headers("https://x.example/")
            self.assertEqual(r.status, "orange")
            self.assertIn("http://", r.detail)
            with mock.patch.object(shiplist, "https_redirect_note", return_value=None):
                self.assertEqual(shiplist.scan_headers("https://x.example/").status, "green")


class Redirects(Server):
    def test_a_308_and_a_307_are_followed(self):
        for code in (308, 307, 301):
            self.routes["/a"] = (code, {"Location": "/b"}, b"")
            self.routes["/b"] = (200, {}, b"<p>there")
            status, _, body, final = shiplist.fetch(self.url + "a")
            self.assertEqual((status, body, final.endswith("/b")), (200, b"<p>there", True), code)

    def test_a_redirect_to_https_counts_as_https(self):
        move = lambda url, *a, **k: (308, {"Location": "https://x.example/"}, b"", url)  # noqa: E731
        self.assertIsNone(shiplist.https_redirect_note("https://x.example/", move))


if __name__ == "__main__":
    unittest.main()
