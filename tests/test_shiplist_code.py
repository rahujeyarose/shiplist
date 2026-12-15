"""Tests for the project-reading checks of shiplist.py: dependencies, unused packages, code patterns."""
import json
import pathlib
import shutil
import sys
import tempfile
import unittest

ROOT = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
import shiplist  # noqa: E402


class Project(unittest.TestCase):
    def setUp(self):
        self.dir = pathlib.Path(tempfile.mkdtemp())

    def tearDown(self):
        shutil.rmtree(str(self.dir))

    def write(self, name, text):
        p = self.dir / name
        p.parent.mkdir(parents=True, exist_ok=True)
        p.write_text(text if isinstance(text, str) else json.dumps(text), encoding="utf-8")


class Lockfiles(Project):
    def read(self):
        return set(shiplist.read_lockfiles(str(self.dir)))

    def test_npm_lock_v3_and_v1(self):
        self.write("package-lock.json", {"lockfileVersion": 3, "packages": {
            "": {"name": "app"}, "node_modules/left-pad": {"version": "1.3.0"},
            "node_modules/@scope/x": {"version": "2.0.0"}, "node_modules/a/node_modules/b": {"version": "0.1.0"}}})
        self.assertEqual(self.read(), {("npm", "left-pad", "1.3.0"), ("npm", "@scope/x", "2.0.0"), ("npm", "b", "0.1.0")})
        self.write("package-lock.json", {"lockfileVersion": 1, "dependencies": {"x": {"version": "1.0.0",
                                         "dependencies": {"y": {"version": "2.0.0"}}}}})
        self.assertEqual(self.read(), {("npm", "x", "1.0.0"), ("npm", "y", "2.0.0")})

    def test_yarn_and_pnpm(self):
        self.write("yarn.lock", 'left-pad@^1.0.0:\n  version "1.3.0"\n  resolved "x"\n\n"@s/x@^2", "@s/x@^2.1":\n  version "2.1.0"\n')
        self.assertEqual(self.read(), {("npm", "left-pad", "1.3.0"), ("npm", "@s/x", "2.1.0")})
        (self.dir / "yarn.lock").unlink()
        self.write("pnpm-lock.yaml", "packages:\n  /left-pad@1.3.0:\n    resolution: x\n  '@s/x@2.1.0':\n    resolution: y\n")
        self.assertEqual(self.read(), {("npm", "left-pad", "1.3.0"), ("npm", "@s/x", "2.1.0")})

    def test_python_files(self):
        self.write("requirements.txt", "Flask==2.0.1\nrequests>=2  # not pinned\n# c\n-r other.txt\nPyYAML == 5.4\n")
        self.assertEqual(self.read(), {("PyPI", "flask", "2.0.1"), ("PyPI", "pyyaml", "5.4")})
        self.write("poetry.lock", '[[package]]\nname = "Django"\nversion = "3.2.0"\n\n[[package]]\nname = "x"\nversion = "1"\n')
        self.assertIn(("PyPI", "django", "3.2.0"), self.read())
        self.write("Pipfile.lock", {"default": {"Jinja2": {"version": "==3.0.0"}}, "develop": {}})
        self.assertIn(("PyPI", "jinja2", "3.0.0"), self.read())

    def test_go_cargo_gem_composer(self):
        self.write("go.mod", "module x\n\nrequire (\n\tgithub.com/a/b v1.2.3\n)\nrequire github.com/c/d v0.1.0\n")
        self.write("Cargo.lock", '[[package]]\nname = "serde"\nversion = "1.0.0"\n')
        self.write("Gemfile.lock", "GEM\n  specs:\n    rails (6.1.0)\n      rack (>= 2)\n    rack (2.2.3)\n")
        self.write("composer.lock", {"packages": [{"name": "laravel/framework", "version": "v8.0.0"}]})
        self.assertEqual(self.read(), {("Go", "github.com/a/b", "1.2.3"), ("Go", "github.com/c/d", "0.1.0"),
                                       ("crates.io", "serde", "1.0.0"), ("RubyGems", "rails", "6.1.0"),
                                       ("RubyGems", "rack", "2.2.3"), ("Packagist", "laravel/framework", "8.0.0")})

    def test_node_modules_are_not_read(self):
        self.write("node_modules/x/package-lock.json", {"packages": {"node_modules/z": {"version": "1.0.0"}}})
        self.assertEqual(self.read(), set())


class Dependencies(Project):
    def osv(self, answer):
        return lambda packages: answer(packages)

    def test_severity_decides_the_colour(self):
        self.write("requirements.txt", "flask==1.0\n")
        pkg = ("PyPI", "flask", "1.0")
        for severity, status in (("CRITICAL", "red"), ("HIGH", "red"), ("MODERATE", "orange"), ("LOW", "orange")):
            r = shiplist.scan_dependencies(str(self.dir), self.osv(lambda p, s=severity: {pkg: [s]}))
            self.assertEqual(r.status, status, severity)
        self.assertEqual(shiplist.scan_dependencies(str(self.dir), self.osv(lambda p: {})).status, "green")

    def test_names_the_package_and_how_many(self):
        self.write("requirements.txt", "flask==1.0\n")
        r = shiplist.scan_dependencies(str(self.dir), self.osv(lambda p: {("PyPI", "flask", "1.0"): ["HIGH", "LOW"]}))
        self.assertIn("flask", r.detail)
        self.assertIn("2", r.detail)

    def test_osv_unreachable_is_untested_never_green(self):
        self.write("requirements.txt", "flask==1.0\n")

        def down(packages):
            raise OSError("offline")
        self.assertEqual(shiplist.scan_dependencies(str(self.dir), down).status, "untested")

    def test_no_packages_is_na(self):
        self.assertEqual(shiplist.scan_dependencies(str(self.dir), self.osv(lambda p: {})).status, "na")

    def test_a_package_list_without_a_lockfile_is_orange(self):
        self.write("package.json", {"dependencies": {"left-pad": "^1.0.0"}})
        r = shiplist.scan_dependencies(str(self.dir), self.osv(lambda p: {}))
        self.assertEqual(r.status, "orange")
        self.assertIn("lock", r.detail)

    def test_only_names_and_versions_are_sent(self):
        self.write("requirements.txt", "flask==1.0\n")
        sent = []
        shiplist.scan_dependencies(str(self.dir), lambda p: sent.append(p) or {})
        self.assertEqual(sent, [[("PyPI", "flask", "1.0")]])

    def test_skipping_osv_is_untested(self):
        self.write("requirements.txt", "flask==1.0\n")
        r = shiplist.scan_dependencies(str(self.dir), None)
        self.assertEqual(r.status, "untested")
        self.assertIn("--no-osv", r.detail)


class Unused(Project):
    def test_a_declared_package_nothing_imports_is_orange(self):
        self.write("package.json", {"dependencies": {"left-pad": "1", "react": "18", "@s/x": "1"}})
        self.write("src/app.js", "import React from 'react';\nconst s = require('@s/x/sub');\n")
        r = shiplist.scan_unused(str(self.dir))
        self.assertEqual(r.status, "orange")
        self.assertIn("left-pad", r.detail)
        self.assertNotIn("react", r.detail)

    def test_everything_used_is_green(self):
        self.write("package.json", {"dependencies": {"react": "18"}})
        self.write("a.jsx", "import('react')")
        self.assertEqual(shiplist.scan_unused(str(self.dir)).status, "green")

    def test_a_package_named_in_a_script_or_config_is_not_called_unused(self):
        self.write("package.json", {"dependencies": {"next": "1", "concurrently": "1"},
                                    "scripts": {"dev": "concurrently a b"}})
        self.write("postcss.config.js", "module.exports={plugins:{autoprefixer:{}}}")
        self.assertEqual(shiplist.scan_unused(str(self.dir)).status, "green")

    def test_python_with_aliases(self):
        self.write("requirements.txt", "Pillow==9\nPyYAML==5\nrequests==2\n")
        self.write("a.py", "from PIL import Image\nimport yaml\n")
        r = shiplist.scan_unused(str(self.dir))
        self.assertEqual(r.status, "orange")
        self.assertIn("requests", r.detail)
        self.assertNotIn("pillow", r.detail.lower())

    def test_no_package_list_is_na(self):
        self.assertEqual(shiplist.scan_unused(str(self.dir)).status, "na")


class Profile(Project):
    def test_each_feature_is_detected_from_a_fixture(self):
        cases = {
            "has_signin": ("a.js", "import passport from 'passport'"),
            "has_database": ("a.js", "import { PrismaClient } from '@prisma/client'"),
            "has_ai": ("a.py", "import anthropic"),
            "has_forms": ("a.html", "<form><input name=a></form>"),
            "has_queries": ("a.py", "cur.execute('SELECT 1')"),
            "has_reset_links": ("a.js", "app.post('/reset-password', h)"),
            "has_passwords": ("a.py", "password = request.form['password']"),
        }
        for feature, (name, text) in cases.items():
            with self.subTest(feature=feature):
                folder = pathlib.Path(tempfile.mkdtemp())
                try:
                    (folder / name).write_text(text)
                    self.assertTrue(shiplist.profile(str(folder))[feature], feature)
                    self.assertFalse(any(shiplist.profile(str(self.dir)).values()))
                finally:
                    shutil.rmtree(str(folder))


class Sql(Project):
    def test_string_built_sql_is_red_and_parameterised_is_green(self):
        self.write("db.py", 'cur.execute(f"SELECT * FROM users WHERE id = {uid}")\n')
        r = shiplist.scan_sql(str(self.dir))
        self.assertEqual(r.status, "red")
        self.assertIn("db.py:1", r.detail)
        self.assertNotIn("SELECT", r.detail)
        self.write("db.py", 'cur.execute("SELECT * FROM users WHERE id = %s", (uid,))\n')
        self.assertEqual(shiplist.scan_sql(str(self.dir)).status, "green")

    def test_js_template_and_concatenation_are_red(self):
        self.write("a.js", "db.query(`SELECT * FROM t WHERE a = ${req.query.a}`)\n")
        self.assertEqual(shiplist.scan_sql(str(self.dir)).status, "red")
        self.write("a.js", "db.query('SELECT * FROM t WHERE a = ' + req.query.a)\n")
        self.assertEqual(shiplist.scan_sql(str(self.dir)).status, "red")
        self.write("a.js", "db.query('SELECT * FROM t WHERE a = $1', [a])\n")
        self.assertEqual(shiplist.scan_sql(str(self.dir)).status, "green")

    def test_a_project_with_no_queries_gets_na_not_red(self):
        self.write("a.js", "console.log(1)")
        self.assertEqual(shiplist.scan_sql(str(self.dir)).status, "na")


class Passwords(Project):
    def test_a_weak_hash_on_a_password_is_red_and_bcrypt_is_green(self):
        self.write("a.js", "const h = crypto.createHash('md5').update(password).digest('hex')\n")
        self.assertEqual(shiplist.scan_passwords(str(self.dir)).status, "red")
        self.write("a.js", "const h = await bcrypt.hash(password, 12)\n")
        self.assertEqual(shiplist.scan_passwords(str(self.dir)).status, "green")

    def test_python_weak_hash_and_plain_compare(self):
        self.write("a.py", "h = hashlib.sha1(password.encode()).hexdigest()\n")
        self.assertEqual(shiplist.scan_passwords(str(self.dir)).status, "red")
        self.write("a.py", "if user.password == password:\n    ok()\n")
        self.assertEqual(shiplist.scan_passwords(str(self.dir)).status, "red")

    def test_managed_sign_in_is_not_this_codes_problem(self):
        self.write("a.js", "import { ClerkProvider } from '@clerk/nextjs'; const password = 1")
        self.assertEqual(shiplist.scan_passwords(str(self.dir)).status, "green")

    def test_no_passwords_is_na(self):
        self.write("a.js", "1")
        self.assertEqual(shiplist.scan_passwords(str(self.dir)).status, "na")


class Xss(Project):
    def test_an_html_sink_fed_by_request_data_is_red(self):
        self.write("a.js", "el.innerHTML = location.hash.slice(1)\n")
        self.assertEqual(shiplist.scan_xss(str(self.dir)).status, "red")

    def test_a_sink_alone_is_orange_and_none_is_green(self):
        self.write("a.js", "el.innerHTML = '<b>hi</b>'\n")
        self.assertEqual(shiplist.scan_xss(str(self.dir)).status, "orange")
        self.write("a.js", "el.textContent = location.hash\n<form></form>")
        self.assertEqual(shiplist.scan_xss(str(self.dir)).status, "green")

    def test_react_dangerous_html_and_eval(self):
        self.write("a.jsx", "<div dangerouslySetInnerHTML={{__html: props.q}} />\n")
        self.assertEqual(shiplist.scan_xss(str(self.dir)).status, "red")
        self.write("a.js", "eval(req.body.code)\n")
        self.assertEqual(shiplist.scan_xss(str(self.dir)).status, "red")

    def test_a_static_page_with_nothing_dynamic_is_na(self):
        self.write("index.html", "<p>hello</p>")
        self.assertEqual(shiplist.scan_xss(str(self.dir)).status, "na")


class Database(Project):
    def test_a_table_without_rls_is_red_and_with_rls_is_green(self):
        self.write("supabase/migrations/1.sql", "create table public.notes (id int);\n")
        self.write("a.js", "import { createClient } from '@supabase/supabase-js'")
        r = shiplist.scan_database(str(self.dir))
        self.assertEqual(r.status, "red")
        self.assertIn("notes", r.detail)
        self.write("supabase/migrations/1.sql", "create table public.notes (id int);\n"
                   "alter table public.notes enable row level security;\n")
        self.assertEqual(shiplist.scan_database(str(self.dir)).status, "green")

    def test_a_database_that_cannot_be_read_from_code_needs_a_person(self):
        self.write("a.js", "import { PrismaClient } from '@prisma/client'")
        self.assertEqual(shiplist.scan_database(str(self.dir)).status, "human")

    def test_no_database_is_na(self):
        self.write("a.js", "1")
        self.assertEqual(shiplist.scan_database(str(self.dir)).status, "na")


class Judgement(Project):
    def test_touch_points_needing_judgement_are_human_when_present_and_na_when_absent(self):
        self.write("a.js", "1")
        for fn in (shiplist.scan_signin, shiplist.scan_own_data, shiplist.scan_reset_links, shiplist.scan_prompt_injection):
            self.assertEqual(fn(str(self.dir)).status, "na", fn.__name__)
        self.write("a.js", "import passport from 'passport'; import { PrismaClient } from '@prisma/client'; "
                   "app.post('/reset-password'); import OpenAI from 'openai'")
        for fn in (shiplist.scan_signin, shiplist.scan_own_data, shiplist.scan_reset_links, shiplist.scan_prompt_injection):
            r = fn(str(self.dir))
            self.assertEqual(r.status, "human", fn.__name__)
            self.assertIn("?", r.detail)

    def test_rollback_is_always_a_human_question(self):
        self.assertEqual(shiplist.scan_rollback(str(self.dir)).status, "human")


class Controls(Project):
    def test_rate_limit_library_is_green_with_a_caveat_and_missing_near_signin_is_orange(self):
        self.write("a.js", "import passport from 'passport'; app.post('/login', h)")
        self.assertEqual(shiplist.scan_rate_limit(str(self.dir)).status, "orange")
        self.write("b.js", "import rateLimit from 'express-rate-limit'")
        r = shiplist.scan_rate_limit(str(self.dir))
        self.assertEqual(r.status, "green")
        self.assertIn("not load-tested", r.detail)

    def test_nothing_that_needs_limiting_is_na(self):
        self.write("a.html", "<p>hi</p>")
        self.assertEqual(shiplist.scan_rate_limit(str(self.dir)).status, "na")

    def test_validation_library_and_forms(self):
        self.write("a.html", "<form><input name=a></form>")
        self.assertEqual(shiplist.scan_validation(str(self.dir)).status, "orange")
        self.write("b.js", "import { z } from 'zod'")
        self.assertEqual(shiplist.scan_validation(str(self.dir)).status, "green")

    def test_ai_spend_without_a_token_limit_is_orange_and_with_one_needs_a_person(self):
        self.write("a.py", "client.messages.create(model='x', messages=[])\nimport anthropic")
        self.assertEqual(shiplist.scan_ai_spend(str(self.dir)).status, "orange")
        self.write("a.py", "import anthropic\nclient.messages.create(max_tokens=500)")
        self.assertEqual(shiplist.scan_ai_spend(str(self.dir)).status, "human")
        self.assertEqual(shiplist.scan_ai_spend(str(self.dir / "nothing")).status, "na")

    def test_indexes_in_migrations(self):
        self.write("db/schema.sql", "create table a (id int);\n")
        self.assertEqual(shiplist.scan_indexes(str(self.dir)).status, "orange")
        self.write("db/schema.sql", "create table a (id int);\ncreate index a_id on a (id);\n")
        self.assertEqual(shiplist.scan_indexes(str(self.dir)).status, "human")
        self.assertEqual(shiplist.scan_indexes(str(self.dir / "empty")).status, "na")

    def test_monitoring_found_in_the_project_is_green_and_absence_is_orange(self):
        self.write("a.js", "1")
        self.assertEqual(shiplist.scan_monitoring(str(self.dir)).status, "orange")
        self.write(".github/workflows/uptime.yml", "name: Uptime\non: {schedule: [{cron: '*/5 * * * *'}]}\n")
        self.assertEqual(shiplist.scan_monitoring(str(self.dir)).status, "green")
        (self.dir / ".github/workflows/uptime.yml").unlink()
        self.write("a.js", "import * as Sentry from '@sentry/node'")
        self.assertEqual(shiplist.scan_monitoring(str(self.dir)).status, "green")


class TestFilesAndIgnores(Project):
    def test_test_fixtures_do_not_count_as_the_apps_code(self):
        for name in ("tests/test_db.py", "src/app.test.js", "__tests__/a.js", "spec/x.rb", "fixtures/bad.py"):
            self.write(name, 'cur.execute(f"SELECT * FROM t WHERE a = {x}")\nel.innerHTML = location.hash\n')
        self.assertEqual(shiplist.scan_sql(str(self.dir)).status, "na")
        self.assertEqual(shiplist.scan_xss(str(self.dir)).status, "na")

    def test_shiplistignore_hides_files_from_the_code_checks(self):
        self.write("bad.py", 'cur.execute(f"SELECT * FROM t WHERE a = {x}")\n')
        self.assertEqual(shiplist.scan_sql(str(self.dir)).status, "red")
        self.write(".shiplistignore", "bad.py\n")
        self.assertEqual(shiplist.scan_sql(str(self.dir)).status, "na")


class Prose(Project):
    def test_the_word_password_in_page_text_is_not_a_password_field(self):
        self.write("index.html", "<p>Passwords hashed. Read how a password should be stored.</p>")
        self.assertFalse(shiplist.profile(str(self.dir))["has_passwords"])
        self.write("login.html", "<input type='password' name=p>")
        self.assertTrue(shiplist.profile(str(self.dir))["has_passwords"])


if __name__ == "__main__":
    unittest.main()
