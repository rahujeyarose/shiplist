"""Tests for the built-in secret finder (touch-points 1, 2 and 8).

Fake keys are assembled at run time so this file never holds a string that looks like a real one.
"""
import os
import pathlib
import shutil
import stat
import subprocess
import sys
import tempfile
import unittest

ROOT = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
import shiplist  # noqa: E402

A = "A" * 3
FAKES = {
    "aws-access-key": "AK" + "IA" + "ABCDEFGHIJKLMNOP",
    "google-api-key": "AI" + "za" + "SyA-1234567890abcdefghijklmnopqrstu",
    "stripe-live-key": "sk_" + "live_" + "4eC39HqLyjWDarjtT1zdp7dc",
    "github-token": "gh" + "p_" + "abcdefghijklmnopqrstuvwxyz0123456789",
    "slack-token": "xo" + "xb-" + "1234567890-abcdefghij",
    "ai-provider-key": "sk" + "-ant-" + "api03-abcdefghijklmnopqrstuvwxyz0123456789",
    "private-key": "-----BEGIN " + "RSA PRIVATE KEY-----",
    "database-url": "postgres" + "://admin:" + "Zq8vT3mKd91x" + "@db.internal.example:5432/app",
    "sendgrid-key": "S" + "G." + "abcdefghijklmnop" + "." + "qrstuvwxyzabcdefg",
    "generic-secret": 'api_key = "' + "9fK2mQ7xLw4Zt8Rb3NvY6cDh" + '"',
}


class Tree(unittest.TestCase):
    def setUp(self):
        self.dir = pathlib.Path(tempfile.mkdtemp())

    def tearDown(self):
        shutil.rmtree(str(self.dir))

    def write(self, name, text, mode="w"):
        p = self.dir / name
        p.parent.mkdir(parents=True, exist_ok=True)
        with open(str(p), mode) as f:
            f.write(text)
        return p

    def git(self, *args):
        subprocess.run(["git", "-C", str(self.dir), "-c", "user.name=t", "-c", "user.email=t@example.com"]
                       + list(args), check=True, capture_output=True)


class Finding(Tree):
    def test_each_rule_finds_a_planted_fake_key(self):
        for rule, fake in FAKES.items():
            with self.subTest(rule=rule):
                self.write("src/%s.js" % rule, "const x = '%s';\n" % fake if rule != "generic-secret" else fake + "\n")
                found = shiplist.find_secrets(str(self.dir))
                self.assertIn(("src/%s.js" % rule, rule), found)

    def test_the_value_is_never_in_the_result(self):
        for fake in FAKES.values():
            self.write("a.txt", fake + "\n")
        flat = repr(shiplist.find_secrets(str(self.dir)))
        for fake in FAKES.values():
            self.assertNotIn(fake, flat)
        self.assertNotIn("Zq8vT3mKd91x", flat)

    def test_a_minified_one_line_bundle_is_scanned(self):
        self.write("dist/app.js", "var a=1;" * 50000 + "var k='%s';" % FAKES["stripe-live-key"] + "var b=2;" * 50000)
        self.assertIn(("dist/app.js", "stripe-live-key"), shiplist.find_secrets(str(self.dir)))

    def test_binary_and_huge_files_are_skipped_without_a_crash(self):
        self.write("logo.png", b"\x89PNG\r\n\x00\x00".decode("latin-1") + FAKES["aws-access-key"], mode="w")
        with open(str(self.dir / "big.txt"), "wb") as f:
            f.truncate(shiplist.MAX_FILE_BYTES + 1)
        self.assertEqual(shiplist.find_secrets(str(self.dir)), [])

    def test_ordinary_text_hashes_and_ids_are_not_flagged(self):
        self.write("a.md", "commit 3f786850e387550fdab836ed7e6dc881de23001b\n"
                           "id 123e4567-e89b-12d3-a456-426614174000\n"
                           "password = \"changeme\"\ntoken: 'your-token-here-please'\n"
                           "api_key = 'xxxxxxxxxxxxxxxxxxxxxxxx'\n" + "data:image/png;base64," + "iVBORw0KGgo" * 40)
        self.assertEqual(shiplist.find_secrets(str(self.dir)), [])

    def test_a_public_anon_token_is_not_flagged_but_a_service_role_one_is(self):
        import base64, json

        def jwt(role):
            enc = lambda d: base64.urlsafe_b64encode(json.dumps(d).encode()).decode().rstrip("=")  # noqa: E731
            return enc({"alg": "HS256"}) + "." + enc({"role": role, "iss": "supabase"}) + ".c2lnbmF0dXJlc2lnbmF0dXJl"
        self.write("anon.js", "k='%s'" % jwt("anon"))
        self.write("svc.js", "k='%s'" % jwt("service_role"))
        found = shiplist.find_secrets(str(self.dir))
        self.assertIn(("svc.js", "service-role-token"), found)
        self.assertNotIn("anon.js", [f for f, _ in found])

    def test_node_modules_and_git_folders_are_not_walked(self):
        self.write("node_modules/x/index.js", FAKES["aws-access-key"])
        self.write(".git/config", FAKES["aws-access-key"])
        self.assertEqual(shiplist.find_secrets(str(self.dir)), [])


class History(Tree):
    def repo(self):
        self.git("init", "-q")

    def test_a_key_deleted_in_a_later_commit_is_still_found(self):
        self.repo()
        self.write("config.js", "k='%s'\n" % FAKES["stripe-live-key"])
        self.git("add", "."), self.git("commit", "-q", "-m", "add")
        self.write("config.js", "k=process.env.K\n")
        self.git("commit", "-q", "-am", "remove")
        r = shiplist.scan_history(str(self.dir))
        self.assertEqual(r.status, "black")
        self.assertIn("config.js", r.detail)
        self.assertIn("stripe-live-key", r.detail)
        self.assertNotIn(FAKES["stripe-live-key"], r.detail)

    def test_a_clean_history_is_green(self):
        self.repo()
        self.write("a.js", "1\n")
        self.git("add", "."), self.git("commit", "-q", "-m", "x")
        self.assertEqual(shiplist.scan_history(str(self.dir)).status, "green")

    def test_no_git_is_not_a_pass(self):
        self.assertEqual(shiplist.scan_history(str(self.dir)).status, "untested")

    def test_a_repository_with_no_commits_is_not_a_pass(self):
        self.repo()
        self.assertEqual(shiplist.scan_history(str(self.dir)).status, "na")

    def test_a_shallow_copy_is_orange(self):
        self.repo()
        self.write("a.js", "1\n")
        self.git("add", "."), self.git("commit", "-q", "-m", "x")
        self.write("a.js", "2\n")
        self.git("commit", "-q", "-am", "y")
        clone = self.dir.parent / (self.dir.name + "-shallow")
        subprocess.run(["git", "clone", "-q", "--depth", "1", "file://" + str(self.dir), str(clone)], check=True,
                       capture_output=True)
        try:
            self.assertEqual(shiplist.scan_history(str(clone)).status, "orange")
        finally:
            shutil.rmtree(str(clone))


class Build(Tree):
    def test_the_build_folder_is_only_scanned_when_it_exists(self):
        self.assertEqual(shiplist.scan_build(None).status, "untested")
        self.assertEqual(shiplist.scan_build(str(self.dir / "nope")).status, "untested")
        self.assertEqual(shiplist.scan_build(str(self.dir)).status, "untested")  # empty
        self.write("app.js", "1")
        self.assertEqual(shiplist.scan_build(str(self.dir)).status, "green")

    def test_a_key_in_the_published_files_is_black(self):
        self.write("app.js", "k='%s'" % FAKES["github-token"])
        r = shiplist.scan_build(str(self.dir))
        self.assertEqual(r.status, "black")
        self.assertNotIn(FAKES["github-token"], r.detail)


class Env(Tree):
    def test_a_tracked_env_file_is_red(self):
        self.git("init", "-q")
        self.write(".env", "A=1\n")
        self.git("add", "-f", "."), self.git("commit", "-q", "-m", "x")
        self.assertEqual(shiplist.scan_env(str(self.dir)).status, "red")

    def test_an_ignored_env_file_is_green(self):
        self.git("init", "-q")
        self.write(".gitignore", ".env\n")
        self.write(".env", "A=1\n")
        self.git("add", "."), self.git("commit", "-q", "-m", "x")
        self.assertEqual(shiplist.scan_env(str(self.dir)).status, "green")

    def test_an_env_file_that_exists_but_is_not_ignored_is_orange(self):
        self.git("init", "-q")
        self.write(".env", "A=1\n")
        self.assertEqual(shiplist.scan_env(str(self.dir)).status, "orange")

    def test_secrets_behind_public_prefixes_are_red(self):
        self.write(".env.example", "NEXT_PUBLIC_STRIPE_SECRET=abc\nVITE_API_TOKEN=abc\nREACT_APP_DATABASE_PASSWORD=x\n")
        r = shiplist.scan_env(str(self.dir))
        self.assertEqual(r.status, "red")
        self.assertIn("NEXT_PUBLIC_STRIPE_SECRET", r.detail)

    def test_public_variables_with_harmless_names_are_fine(self):
        self.write(".env.example", "NEXT_PUBLIC_SITE_URL=https://x.example\nVITE_APP_NAME=a\n")
        self.assertEqual(shiplist.scan_env(str(self.dir)).status, "green")

    def test_no_env_use_at_all_is_na(self):
        self.assertEqual(shiplist.scan_env(str(self.dir)).status, "na")


class Extra(Tree):
    def test_gitleaks_adds_findings_when_installed_and_is_not_required(self):
        bin_dir = pathlib.Path(tempfile.mkdtemp())
        tool = bin_dir / "gitleaks"
        tool.write_text("#!%s\nimport sys, json\nrp = sys.argv[sys.argv.index('--report-path') + 1]\n"
                        "open(rp, 'w').write(json.dumps([{'File': 'src/app.js', 'StartLine': 3, 'Secret': 'SHH'}]))\n"
                        "sys.exit(%d)\n" % (sys.executable, shiplist.LEAKS_FOUND))
        tool.chmod(tool.stat().st_mode | stat.S_IEXEC)
        old = os.environ["PATH"]
        os.environ["PATH"] = str(bin_dir) + os.pathsep + old
        try:
            self.write("app.js", "1")
            r = shiplist.scan_build(str(self.dir))
        finally:
            os.environ["PATH"] = old
            shutil.rmtree(str(bin_dir))
        self.assertEqual(r.status, "black")
        self.assertIn("src/app.js:3", r.detail)
        self.assertNotIn("SHH", r.detail)


class Ignoring(Tree):
    def test_an_allow_marker_on_a_line_skips_that_line_only(self):
        self.write("a.js", "k='%s' // shiplist:allow\nj='%s'\n" % (FAKES["stripe-live-key"], FAKES["github-token"]))
        self.assertEqual(shiplist.find_secrets(str(self.dir)), [("a.js", "github-token")])

    def test_shiplistignore_skips_listed_files_and_folders(self):
        self.write(".shiplistignore", "# fixtures\ntests/\nfake.txt\n*.sample\n")
        for name in ("tests/a.js", "fake.txt", "x/y.sample", "src/real.js"):
            self.write(name, FAKES["stripe-live-key"])
        self.assertEqual(shiplist.find_secrets(str(self.dir)), [("src/real.js", "stripe-live-key")])

    def test_shiplistignore_also_applies_to_git_history(self):
        self.git("init", "-q")
        self.write(".shiplistignore", "fake.txt\n")
        self.write("fake.txt", FAKES["stripe-live-key"])
        self.git("add", "."), self.git("commit", "-q", "-m", "x")
        self.assertEqual(shiplist.scan_history(str(self.dir)).status, "green")


if __name__ == "__main__":
    unittest.main()
