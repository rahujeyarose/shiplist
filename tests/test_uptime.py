"""The uptime probe and the schedule that runs it."""
import pathlib
import re
import subprocess
import sys
import threading
import time
import unittest
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

ROOT = pathlib.Path(__file__).resolve().parent.parent
PROBE = ROOT / ".github" / "scripts" / "uptime.py"
WORKFLOW = ROOT / ".github" / "workflows" / "uptime.yml"


class Site(BaseHTTPRequestHandler):
    flaky = 0

    def do_GET(self):
        if self.path == "/flaky" and Site.flaky < 1:
            Site.flaky += 1
            return self.reply(503, "try later")
        if self.path == "/slow":
            time.sleep(3)
        self.reply({"/down": 500, "/missing": 404}.get(self.path, 200),
                   "<h1>Your app works.</h1>" if self.path != "/wrong" else "<h1>Parked domain</h1>")

    def reply(self, code, body):
        self.send_response(code)
        self.send_header("Content-Type", "text/html")
        self.end_headers()
        self.wfile.write(body.encode())

    def log_message(self, *args):
        pass


def probe(url, expect="Your app works.", *more):
    done = subprocess.run([sys.executable, str(PROBE), url, expect, "--wait", "0", "--timeout", "1", *more],
                          capture_output=True, text=True, timeout=60)
    return done.returncode, done.stdout.strip()


class Probe(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.server = ThreadingHTTPServer(("127.0.0.1", 0), Site)
        threading.Thread(target=cls.server.serve_forever, daemon=True).start()
        cls.base = "http://127.0.0.1:%d" % cls.server.server_port

    @classmethod
    def tearDownClass(cls):
        cls.server.shutdown()
        cls.server.server_close()

    def test_a_page_with_the_expected_words_is_up(self):
        code, out = probe(self.base + "/ok")
        self.assertEqual((code, out), (0, "up"))

    def test_an_error_status_is_down_and_says_which(self):
        code, out = probe(self.base + "/down")
        self.assertEqual(code, 1)
        self.assertIn("500", out)

    def test_a_page_that_answers_but_is_the_wrong_page_is_down(self):
        code, out = probe(self.base + "/wrong")
        self.assertEqual(code, 1)
        self.assertIn("expected words", out)

    def test_a_page_that_is_too_slow_is_down(self):
        code, out = probe(self.base + "/slow")
        self.assertEqual(code, 1)
        self.assertIn("did not answer", out)

    def test_nothing_listening_is_down(self):
        code, out = probe("http://127.0.0.1:9/")
        self.assertEqual(code, 1)
        self.assertIn("could not connect", out)

    def test_one_bad_answer_in_a_row_is_forgiven(self):
        Site.flaky = 0
        self.assertEqual(probe(self.base + "/flaky", "Your app works.", "--tries", "2")[0], 0)

    def test_a_site_that_stays_down_is_reported_after_every_try(self):
        code, out = probe(self.base + "/down", "Your app works.", "--tries", "3")
        self.assertEqual(code, 1)
        self.assertIn("3 tries", out)

    def test_only_web_addresses_are_probed(self):
        code, out = probe("file:///etc/passwd")
        self.assertEqual(code, 2)
        self.assertIn("http", out)


class Schedule(unittest.TestCase):
    def setUp(self):
        self.text = WORKFLOW.read_text(encoding="utf-8")

    def test_it_runs_every_five_minutes_and_by_hand(self):
        self.assertRegex(self.text, r"cron: ['\"]\*/5 \* \* \* \*['\"]")
        self.assertIn("workflow_dispatch:", self.text)

    def test_it_can_only_read_the_code_and_write_issues(self):
        block = re.search(r"(?m)^permissions:\n((?:  .+\n)+)", self.text).group(1)
        self.assertEqual(sorted(block.split("\n")[:-1]), ["  contents: read", "  issues: write"])

    def test_typed_in_values_never_go_into_the_shell_directly(self):
        shell = "\n".join(re.findall(r"run: \|\n((?:      .*\n)+)", self.text))
        self.assertNotIn("${{ inputs", shell)
        self.assertNotIn("${{ github.event", shell)

    def test_outside_actions_are_pinned_to_an_exact_commit(self):
        for use in re.findall(r"uses: (\S+)", self.text):
            self.assertRegex(use, r"@[0-9a-f]{40}$", use)

    def test_it_alerts_once_and_says_when_the_site_is_back(self):
        self.assertIn("gh issue create", self.text)
        self.assertIn("gh issue close", self.text)
        self.assertIn("--label uptime", self.text)
        self.assertRegex(self.text, r"exit 1")  # a failed run also emails the owner

    def test_it_watches_the_real_site(self):
        self.assertIn("https://shiplist.si/", self.text)
        self.assertIn("Your app works. Is it ready to ship?", self.text)


if __name__ == "__main__":
    unittest.main()
