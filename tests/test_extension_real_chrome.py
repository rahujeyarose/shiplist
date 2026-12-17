"""The extension loaded into a real Chrome: the manifest is accepted and injected files return their answer.

A toolbar click cannot be sent from a test, so this uses a scratch copy that also holds permission for the local test
site. The copy is only for the test. The repository's manifest keeps just activeTab and scripting."""
import http.server
import json
import os
import pathlib
import shutil
import sys
import tempfile
import threading
import unittest

ROOT = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
import shiplist  # noqa: E402
from tests.test_extension_parity import Handler  # noqa: E402


@unittest.skipUnless(shiplist.find_chrome() and os.name == "posix", "Chrome is not installed")
class RealChrome(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.scratch = pathlib.Path(tempfile.mkdtemp(prefix="shiplist-ext-")) / "extension"
        shutil.copytree(ROOT / "extension", cls.scratch)
        manifest = json.loads((cls.scratch / "manifest.json").read_text(encoding="utf-8"))
        manifest["host_permissions"] = ["http://127.0.0.1/*"]
        (cls.scratch / "manifest.json").write_text(json.dumps(manifest), encoding="utf-8")
        cls.server = http.server.ThreadingHTTPServer(("127.0.0.1", 0), Handler)
        threading.Thread(target=cls.server.serve_forever, daemon=True).start()
        cls.base = "http://127.0.0.1:%d" % cls.server.server_port
        real = os.posix_spawn

        def spawn(path, args, env, **kw):  # let this Chrome load an unpacked extension from a test
            args = [a for a in args if a != "--disable-extensions"] + [
                "--enable-unsafe-extension-debugging", "--disable-features=DisableLoadExtensionCommandLineSwitch"]
            return real(path, args, env, **kw)

        os.posix_spawn = spawn
        cls.browser = shiplist.Browser()
        try:
            cls.browser.start()
            cls.id = cls.browser.send("Extensions.loadUnpacked", {"path": str(cls.scratch)}, session=False)["id"]
        except shiplist.ChromeError as e:
            cls.browser.close()
            os.posix_spawn = real
            raise unittest.SkipTest("this Chrome cannot load an unpacked extension: %s" % e)
        finally:
            os.posix_spawn = real

    @classmethod
    def tearDownClass(cls):
        cls.browser.close()
        cls.server.shutdown()
        cls.server.server_close()
        shutil.rmtree(cls.scratch.parent, ignore_errors=True)

    def in_popup(self, script):
        b = self.browser
        target = b.send("Target.createTarget", {"url": "chrome-extension://%s/popup.html" % self.id}, session=False)
        attached = b.send("Target.attachToTarget", {"targetId": target["targetId"], "flatten": True}, session=False)
        page, b.session = b.session, attached["sessionId"]
        try:
            b.send("Runtime.enable")
            b.pump(1.0)
            return b.evaluate(script)
        finally:
            b.session = page

    def test_the_popup_opens_and_says_so_when_it_is_the_only_page(self):
        text = self.in_popup("document.getElementById('problems').innerText")
        self.assertIn("Shiplist cannot look at this page.", text)

    def test_injected_files_return_the_answer_and_leave_the_page_alone(self):
        self.browser.open(self.base + "/bad")
        before = self.browser.evaluate("document.documentElement.outerHTML")
        got = self.in_popup("""(async () => {
          const [tab] = await chrome.tabs.query({ url: 'http://127.0.0.1/*' });
          await chrome.scripting.executeScript({ target: { tabId: tab.id }, files: ['probes.js'] });
          const [out] = await chrome.scripting.executeScript({ target: { tabId: tab.id }, files: ['page.js'] });
          return out.result;
        })()""")
        self.assertFalse(got["hitDeadline"])
        keys = {r["key"]: r["status"] for r in got["rows"]}
        self.assertEqual(keys["U5"], "red")
        self.assertEqual(keys["M10"], "orange")
        self.assertEqual(set(keys), {k for k, v in shiplist.EXTENSION_ROWS.items() if v in ("page", "human")})
        self.assertEqual(self.browser.evaluate("document.documentElement.outerHTML"), before)
        self.assertEqual(self.browser.evaluate(
            "['__shiplist','__shiplistProbes','__shiplistOptions'].filter((n) => n in globalThis)"), [])

    def test_the_popup_draws_what_a_real_run_found(self):
        self.browser.open(self.base + "/bad")
        text = self.in_popup("""(async () => {
          const [tab] = await chrome.tabs.query({ url: 'http://127.0.0.1/*' });
          await ShiplistPopup.start({ tabs: { query: async () => [tab] }, scripting: chrome.scripting }, document);
          return document.getElementById('problems').innerText;
        })()""")
        self.assertRegex(text, r"\d+ problems found")
        self.assertIn("Images have alt text", text)


if __name__ == "__main__":
    unittest.main()
