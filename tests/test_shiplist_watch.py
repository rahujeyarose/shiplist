"""shiplist.py watch and shiplist.py schedule: the monitor that replaced the uptime script."""
import json
import os
import pathlib
import re
import subprocess
import sys
import tempfile
import threading
import time
import unittest
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

ROOT = pathlib.Path(__file__).resolve().parent.parent
TOOL = ROOT / "shiplist.py"
sys.path.insert(0, str(ROOT))
import shiplist  # noqa: E402

WORDS = "Your app works."


class Site(BaseHTTPRequestHandler):
    flaky = 0
    up = True
    posts = []

    def do_GET(self):
        if self.path == "/flaky" and Site.flaky < 1:
            Site.flaky += 1
            return self.reply(503, "try later")
        if self.path == "/slow":
            time.sleep(3)
        if self.path == "/toggle":
            return self.reply(200 if Site.up else 500, "<h1>Your app works.</h1>")
        self.reply({"/down": 500, "/missing": 404}.get(self.path, 200),
                   "<h1>Your app works.</h1>" if self.path != "/wrong" else "<h1>Parked domain</h1>")

    def do_POST(self):
        size = int(self.headers.get("Content-Length") or 0)
        Site.posts.append(json.loads(self.rfile.read(size) or b"{}"))
        self.reply(200, "ok")

    def reply(self, code, body):
        self.send_response(code)
        self.send_header("Content-Type", "text/html")
        self.end_headers()
        self.wfile.write(body.encode())

    def log_message(self, *args):
        pass


def run(*args, cwd=None):
    done = subprocess.run([sys.executable, str(TOOL), *args], capture_output=True, text=True, timeout=90,
                          cwd=cwd)
    return done.returncode, done.stdout.strip()


def watch(url, *more, words=WORDS):
    return run("watch", url, "--once", "--no-state", "--words", words, "--wait", "0", "--timeout", "1", *more)


class Base(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.server = ThreadingHTTPServer(("127.0.0.1", 0), Site)
        threading.Thread(target=cls.server.serve_forever, daemon=True).start()
        cls.base = "http://127.0.0.1:%d" % cls.server.server_port

    @classmethod
    def tearDownClass(cls):
        cls.server.shutdown()
        cls.server.server_close()


class Probe(Base):
    def test_a_page_with_the_expected_words_is_up(self):
        self.assertEqual(watch(self.base + "/ok"), (0, "up"))

    def test_an_error_status_is_down_and_says_which(self):
        code, out = watch(self.base + "/down")
        self.assertEqual(code, 1)
        self.assertIn("500", out)

    def test_a_page_that_answers_but_is_the_wrong_page_is_down(self):
        code, out = watch(self.base + "/wrong")
        self.assertEqual(code, 1)
        self.assertIn("expected words", out)

    def test_without_words_any_good_answer_is_up(self):
        self.assertEqual(run("watch", self.base + "/wrong", "--once", "--no-state"), (0, "up"))

    def test_a_page_that_is_too_slow_is_down(self):
        code, out = watch(self.base + "/slow")
        self.assertEqual(code, 1)
        self.assertIn("did not answer", out)

    def test_nothing_listening_is_down(self):
        code, out = watch("http://127.0.0.1:9/")
        self.assertEqual(code, 1)
        self.assertIn("could not connect", out)

    def test_one_bad_answer_in_a_row_is_forgiven(self):
        Site.flaky = 0
        self.assertEqual(watch(self.base + "/flaky", "--tries", "2")[0], 0)

    def test_a_site_that_stays_down_is_reported_after_every_try(self):
        code, out = watch(self.base + "/down", "--tries", "3")
        self.assertEqual(code, 1)
        self.assertIn("3 tries", out)

    def test_only_web_addresses_are_probed(self):
        code, out = watch("file:///etc/passwd")
        self.assertEqual(code, 2)
        self.assertIn("http", out)

    def test_a_bad_interval_is_refused(self):
        for bad in ("5", "soon", "0s", "-3m"):
            code, out = run("watch", self.base + "/ok", "--every=" + bad)
            self.assertEqual(code, 2, bad)
            self.assertIn("--every", out)

    def test_intervals_in_seconds_minutes_and_hours(self):
        self.assertEqual([shiplist.parse_every(x) for x in ("30s", "5m", "2h")], [30, 300, 7200])


class Alerts(Base):
    def setUp(self):
        Site.posts = []
        Site.up = True
        self.dir = tempfile.mkdtemp(prefix="shiplist-watch-")
        self.state = os.path.join(self.dir, "state.json")

    def once(self, *more):
        return run("watch", self.base + "/toggle", "--once", "--words", WORDS, "--wait", "0", "--timeout", "1",
                   "--tries", "1", "--state", self.state, "--webhook", self.base + "/hook", *more)

    def test_it_alerts_once_when_the_site_goes_down_and_once_when_it_is_back(self):
        self.assertEqual(self.once()[0], 0)
        self.assertEqual(Site.posts, [])
        Site.up = False
        code, out = self.once()
        self.assertEqual(code, 1)
        self.assertIn("DOWN", out)
        self.assertEqual(len(Site.posts), 1)
        self.assertIn("500", Site.posts[0]["text"])
        code, out = self.once()  # still down: no second alert, but the exit code still says so
        self.assertEqual(code, 1)
        self.assertNotIn("DOWN", out)
        self.assertEqual(len(Site.posts), 1)
        Site.up = True
        code, out = self.once()
        self.assertEqual(code, 0)
        self.assertIn("RECOVERED", out)
        self.assertEqual(len(Site.posts), 2)
        self.assertIn("answering again", Site.posts[1]["text"])
        self.assertEqual(self.once()[0], 0)
        self.assertEqual(len(Site.posts), 2)

    def test_the_state_file_remembers_between_runs(self):
        Site.up = False
        self.once()
        saved = json.loads(pathlib.Path(self.state).read_text(encoding="utf-8"))
        self.assertIs(saved["down"], True)
        self.assertTrue(saved["since"])

    def test_a_damaged_state_file_is_treated_as_new(self):
        pathlib.Path(self.state).write_text("{not json", encoding="utf-8")
        Site.up = False
        code, out = self.once()
        self.assertEqual(code, 1)
        self.assertIn("DOWN", out)

    def test_a_webhook_that_cannot_be_reached_does_not_hide_the_outage(self):
        Site.up = False
        code, out = run("watch", self.base + "/toggle", "--once", "--words", WORDS, "--tries", "1", "--wait", "0",
                        "--timeout", "1", "--state", self.state, "--webhook", "http://127.0.0.1:9/hook")
        self.assertEqual(code, 1)
        self.assertIn("DOWN", out)
        self.assertIn("webhook", out.lower())

    def test_only_web_addresses_are_used_as_webhooks(self):
        code, out = run("watch", self.base + "/ok", "--once", "--webhook", "file:///tmp/x")
        self.assertEqual(code, 2)
        self.assertIn("webhook", out.lower())

    def test_it_keeps_watching_until_told_to_stop(self):
        code, out = run("watch", self.base + "/ok", "--every", "1s", "--times", "2", "--no-state")
        self.assertEqual(code, 0)
        self.assertEqual(out.count("up"), 2)


class Steps(unittest.TestCase):
    def test_a_failure_then_a_recovery_are_the_only_two_events(self):
        state, event = shiplist.watch_step({"down": False, "since": None}, None, "t0")
        self.assertEqual(event, None)
        state, event = shiplist.watch_step(state, "answered with status 500", "t1")
        self.assertEqual((event, state["down"], state["since"]), ("down", True, "t1"))
        state, event = shiplist.watch_step(state, "answered with status 500", "t2")
        self.assertEqual((event, state["since"]), (None, "t1"))
        state, event = shiplist.watch_step(state, None, "t3")
        self.assertEqual((event, state["down"]), ("recovered", False))


class Schedule(unittest.TestCase):
    def setUp(self):
        self.dir = tempfile.mkdtemp(prefix="shiplist-schedule-")
        self.file = pathlib.Path(self.dir, ".github", "workflows", "uptime.yml")

    def github(self, *more, url="https://example.com/"):
        return run("schedule", "github", url, *more, cwd=self.dir)

    def text(self):
        return self.file.read_text(encoding="utf-8")

    def test_it_writes_the_workflow_and_nothing_else(self):
        code, out = self.github("--words", "Welcome home")
        self.assertEqual(code, 0, out)
        written = sorted(str(p.relative_to(self.dir)) for p in pathlib.Path(self.dir).rglob("*") if p.is_file())
        self.assertEqual(written, [".github/workflows/uptime.yml"])

    def test_it_runs_every_five_minutes_and_by_hand(self):
        self.github()
        self.assertRegex(self.text(), r"cron: ['\"]\*/5 \* \* \* \*['\"]")
        self.assertIn("workflow_dispatch:", self.text())

    def test_it_can_only_read_the_code_and_write_issues(self):
        self.github()
        block = re.search(r"(?m)^permissions:\n((?:  .+\n)+)", self.text()).group(1)
        self.assertEqual(sorted(block.split("\n")[:-1]), ["  contents: read", "  issues: write"])

    def test_typed_in_values_never_go_into_the_shell_directly(self):
        self.github()
        shell = "\n".join(re.findall(r"run: \|\n((?:      .*\n)+)", self.text()))
        self.assertNotIn("${{ inputs", shell)
        self.assertNotIn("${{ github.event", shell)

    def test_outside_actions_are_pinned_to_an_exact_commit(self):
        self.github()
        uses = re.findall(r"uses: (\S+)", self.text())
        self.assertTrue(uses)
        for use in uses:
            self.assertRegex(use, r"@[0-9a-f]{40}$", use)

    def test_it_alerts_once_and_says_when_the_site_is_back(self):
        self.github()
        for part in ("gh issue create", "gh issue close", "--label uptime", "exit 1"):
            self.assertIn(part, self.text())

    def test_it_runs_the_watch_command_from_the_file_it_checks_out(self):
        self.github()
        self.assertIn("python3 shiplist.py watch", self.text())
        self.assertIn("--once", self.text())
        self.assertIn("sparse-checkout: shiplist.py", self.text())

    def test_the_address_and_words_you_gave_are_the_ones_watched(self):
        self.github("--words", "Welcome home", url="https://example.com/app")
        self.assertIn("https://example.com/app", self.text())
        self.assertIn("Welcome home", self.text())

    def test_a_quote_in_the_words_is_escaped(self):
        self.github("--words", "It's alive")
        self.assertIn("It''s alive", self.text())

    def test_it_will_not_overwrite_a_workflow_that_is_already_there(self):
        self.github()
        before = self.text()
        code, out = self.github("--words", "Different")
        self.assertEqual(code, 1)
        self.assertIn("--force", out)
        self.assertEqual(self.text(), before)
        self.assertEqual(self.github("--words", "Different", "--force")[0], 0)
        self.assertIn("Different", self.text())

    def test_addresses_and_words_that_could_break_the_file_are_refused(self):
        for url, words in (("file:///etc/passwd", ""), ("https://x.com/' y", ""), ("https://x.com/a b", ""),
                           ("https://x.com/", "a\nb"), ("https://x.com/", "${{ secrets.X }}"),
                           ("https://x.com/", "a # b"), ("https://x.com/", 'say "hi"')):
            code, out = self.github("--words", words, url=url)
            self.assertEqual(code, 2, (url, words, out))
            self.assertFalse(self.file.exists(), (url, words))

    def test_github_does_not_run_faster_than_every_five_minutes(self):
        code, out = self.github("--every", "2m")
        self.assertEqual(code, 2)
        self.assertIn("5", out)
        self.assertFalse(self.file.exists())

    def test_a_longer_interval_changes_the_schedule(self):
        self.github("--every", "1h")
        self.assertRegex(self.text(), r"cron: ['\"]0 \*/1 \* \* \*['\"]")

    def test_cron_prints_one_line_and_changes_nothing(self):
        code, out = run("schedule", "cron", "https://example.com/it's", "--every", "10m", "--words", "Hi there",
                        cwd=self.dir)
        self.assertEqual(code, 0, out)
        line = [l for l in out.splitlines() if l.startswith("*/10 * * * *")]
        self.assertEqual(len(line), 1, out)
        self.assertIn("watch", line[0])
        self.assertIn("--once", line[0])
        self.assertIn("'Hi there'", line[0])
        self.assertIn(os.path.abspath(str(TOOL)), line[0])
        self.assertEqual(list(pathlib.Path(self.dir).iterdir()), [])

    def test_cron_remembers_state_so_it_alerts_once(self):
        _, out = run("schedule", "cron", "https://example.com/", cwd=self.dir)
        self.assertIn("--state", out)

    def test_the_repos_own_monitor_is_what_this_command_writes(self):
        code, out = self.github("--words", "Your app works. Is it ready to ship?", url="https://shiplist.si/")
        self.assertEqual(code, 0, out)
        committed = (ROOT / ".github" / "workflows" / "uptime.yml").read_text(encoding="utf-8")
        self.assertEqual(committed, self.text())

    def test_the_old_uptime_script_is_gone(self):
        self.assertFalse((ROOT / ".github" / "scripts" / "uptime.py").exists())
        self.assertFalse((ROOT / "tests" / "test_uptime.py").exists())


class Written(unittest.TestCase):
    def test_the_guide_mentions_every_option_of_both_commands(self):
        guide = (ROOT / "WATCH.md").read_text(encoding="utf-8")
        parser = shiplist.build_parser()
        sub = next(a for a in parser._actions if a.dest == "command").choices
        for name in ("watch", "schedule"):
            for action in sub[name]._actions:
                for flag in action.option_strings:
                    if flag.startswith("--") and flag != "--help":
                        self.assertIn(flag, guide, "%s %s" % (name, flag))


if __name__ == "__main__":
    unittest.main()
