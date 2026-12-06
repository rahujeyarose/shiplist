"""Tests for scan.py. The outside tools are replaced by small stand-ins, so no network is used.

Run:  python3 -m unittest discover -s tests
"""
import contextlib
import io
import json
import os
import pathlib
import shutil
import subprocess
import sys
import tempfile
import unittest

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent))
import scan  # noqa: E402

SECRET = "sk-THIS-MUST-NEVER-BE-PRINTED"

# a stand-in tool: prints/writes what the test asks for, exits with the code it asks for
FAKE = """#!%s
import json, os, sys
name = os.path.basename(sys.argv[0]).upper().replace("-", "_")
out = os.environ.get("FAKE_" + name + "_OUT", "")
if "--report-path" in sys.argv:
    open(sys.argv[sys.argv.index("--report-path") + 1], "w").write(out or "[]")
else:
    sys.stdout.write(out)
sys.exit(int(os.environ.get("FAKE_" + name + "_CODE", "0")))
""" % sys.executable


class Case(unittest.TestCase):
    def setUp(self):
        self.tmp = pathlib.Path(tempfile.mkdtemp())
        self.bin = self.tmp / "bin"
        self.project = self.tmp / "project"
        self.bin.mkdir()
        self.project.mkdir()
        self.old = dict(os.environ)
        git = shutil.which("git")
        os.symlink(git, str(self.bin / "git"))
        os.environ["PATH"] = str(self.bin)

    def tearDown(self):
        os.environ.clear()
        os.environ.update(self.old)
        shutil.rmtree(str(self.tmp))

    def tool(self, name, out="", code=0):
        p = self.bin / name
        p.write_text(FAKE)
        p.chmod(0o755)
        key = name.upper().replace("-", "_")
        os.environ["FAKE_%s_OUT" % key] = out if isinstance(out, str) else json.dumps(out)
        os.environ["FAKE_%s_CODE" % key] = str(code)

    def repo(self):
        def git(*a):
            subprocess.run(["git", "-C", str(self.project)] + list(a), check=True, capture_output=True)
        git("init", "-q")
        git("-c", "user.name=t", "-c", "user.email=t@example.com", "commit", "-q", "--allow-empty", "-m", "x")


class Leaks(Case):
    def test_clean_history_is_green(self):
        self.repo()
        self.tool("gitleaks", [])
        self.assertEqual(scan.scan_history(self.project).status, "green")

    def test_a_leak_is_black_and_names_the_place_but_never_the_secret(self):
        self.repo()
        self.tool("gitleaks", [{"RuleID": "openai-api-key", "File": "src/app.js", "StartLine": 3,
                                "Secret": SECRET, "Match": SECRET}], code=scan.LEAKS_FOUND)
        r = scan.scan_history(self.project)
        self.assertEqual(r.status, "black")
        self.assertIn("src/app.js:3", r.detail)
        self.assertNotIn(SECRET, r.detail)

    def test_a_tool_error_is_not_a_pass(self):
        self.repo()
        self.tool("gitleaks", [], code=1)
        self.assertEqual(scan.scan_history(self.project).status, "untested")

    def test_missing_tool_is_not_a_pass(self):
        self.repo()
        r = scan.scan_history(self.project)
        self.assertEqual(r.status, "untested")
        self.assertIn("gitleaks", r.detail)

    def test_a_folder_without_git_is_not_a_pass(self):
        self.tool("gitleaks", [])
        self.assertEqual(scan.scan_history(self.project).status, "untested")

    def test_build_folder_is_only_scanned_when_it_exists(self):
        self.tool("gitleaks", [])
        self.assertEqual(scan.scan_build(None).status, "untested")
        self.assertEqual(scan.scan_build(self.project / "nope").status, "untested")
        self.assertEqual(scan.scan_build(self.project).status, "untested")  # empty folder
        (self.project / "app.js").write_text("1")
        self.assertEqual(scan.scan_build(self.project).status, "green")


class Packages(Case):
    def npm(self, **counts):
        (self.project / "package-lock.json").write_text("{}")
        v = dict(info=0, low=0, moderate=0, high=0, critical=0)
        v.update(counts)
        self.tool("npm", {"metadata": {"vulnerabilities": v}}, code=1 if any(counts.values()) else 0)
        return scan.scan_dependencies(self.project).status

    def test_npm_grades_by_severity(self):
        self.assertEqual(self.npm(), "green")
        self.assertEqual(self.npm(moderate=2), "orange")
        self.assertEqual(self.npm(high=1), "red")
        self.assertEqual(self.npm(critical=1), "red")

    def test_npm_failure_is_not_a_pass(self):
        (self.project / "package-lock.json").write_text("{}")
        self.tool("npm", {"error": {"code": "ENOAUDIT"}}, code=1)
        self.assertEqual(scan.scan_dependencies(self.project).status, "untested")

    def test_python_requirements(self):
        (self.project / "requirements.txt").write_text("flask==0.1\n")
        self.tool("pip-audit", {"dependencies": [{"name": "flask", "vulns": []}]})
        self.assertEqual(scan.scan_dependencies(self.project).status, "green")
        self.tool("pip-audit", {"dependencies": [{"name": "flask", "vulns": [{"id": "X"}]}]}, code=1)
        r = scan.scan_dependencies(self.project)
        self.assertEqual(r.status, "red")
        self.assertIn("flask", r.detail)

    def test_the_worst_ecosystem_wins_and_an_unscanned_one_blocks_green(self):
        (self.project / "requirements.txt").write_text("flask==0.1\n")
        self.assertEqual(self.npm(), "orange")  # npm clean, pip-audit missing
        self.assertEqual(self.npm(high=1), "red")

    def test_a_second_language_is_not_passed_over(self):
        (self.project / "go.mod").write_text("module x\n")
        self.assertEqual(self.npm(), "orange")  # osv-scanner missing: part not looked at
        self.tool("osv-scanner", code=1)
        self.assertEqual(self.npm(), "red")

    def test_nothing_to_scan_is_not_a_pass(self):
        self.assertEqual(scan.scan_dependencies(self.project).status, "untested")


class Headers(unittest.TestCase):
    full = {"Content-Security-Policy": "default-src 'self'", "Strict-Transport-Security": "max-age=1",
            "X-Content-Type-Options": "nosniff", "Referrer-Policy": "no-referrer"}

    def grade(self, headers, url="https://example.com/"):
        return scan.grade_headers(url, headers).status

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
        self.assertEqual(scan.scan_headers("file:///etc/hosts").status, "untested")
        self.assertEqual(scan.scan_headers(None).status, "untested")


class Whole(Case):
    def run_main(self, *args):
        out = io.StringIO()
        with contextlib.redirect_stdout(out):
            code = scan.main(list(args))
        return code, out.getvalue()

    def test_exit_codes(self):
        code, out = self.run_main(str(self.project))
        self.assertEqual(code, 2)  # nothing could be tested
        self.assertIn("Not tested is not a pass", out)
        self.repo()
        self.tool("gitleaks", [])
        self.assertEqual(self.run_main(str(self.project))[0], 0)
        self.tool("gitleaks", [{"RuleID": "r", "File": "a", "StartLine": 1}], code=scan.LEAKS_FOUND)
        self.assertEqual(self.run_main(str(self.project))[0], 1)


if __name__ == "__main__":
    unittest.main()
