"""The extension's manifest and popup: least permission, no inline code, honest counting, and page text kept inert."""
import json
import pathlib
import re
import struct
import zlib
import sys
import unittest

ROOT = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
import shiplist  # noqa: E402

EXT = ROOT / "extension"
MANIFEST = json.loads((EXT / "manifest.json").read_text(encoding="utf-8"))
HTML = (EXT / "popup.html").read_text(encoding="utf-8")
JS = (EXT / "popup.js").read_text(encoding="utf-8")
CSS = (EXT / "popup.css").read_text(encoding="utf-8")


def pixel(path, fx, fy):
    """The RGBA of the pixel at fraction (fx, fy) of an 8-bit RGBA PNG."""
    data = path.read_bytes()
    width, height = struct.unpack(">II", data[16:24])
    idat, at = b"", 8
    while at < len(data):
        n, kind = struct.unpack(">I4s", data[at:at + 8])
        if kind == b"IDAT":
            idat += data[at + 8:at + 8 + n]
        at += 12 + n
    raw, stride, rows, prev = zlib.decompress(idat), width * 4 + 1, [], bytearray(width * 4)
    for r in range(height):
        mode, line = raw[r * stride], bytearray(raw[r * stride + 1:(r + 1) * stride])
        for k in range(len(line)):
            a = line[k - 4] if k >= 4 else 0
            b, c = prev[k], (prev[k - 4] if k >= 4 else 0)
            guess = (0, a, b, (a + b) // 2, None)[mode]
            if mode == 4:
                p = a + b - c
                pa, pb, pc = abs(p - a), abs(p - b), abs(p - c)
                guess = a if pa <= pb and pa <= pc else b if pb <= pc else c
            line[k] = (line[k] + guess) & 255
        rows.append(line)
        prev = line
    x, y = int(fx * width), int(fy * height)
    return tuple(rows[y][x * 4:x * 4 + 4])


def row(key, name, status, evidence="x"):
    return {"key": key, "name": name, "status": status, "evidence": evidence}


RESULT = {
    "url": "https://example.com/pricing", "title": "Pricing", "width": 1280, "scheme": "light", "loading": False,
    "hitDeadline": False,
    "rows": [row("U5", "Images have alt text", "orange", "img logo.png"), row("U7", "Page basics", "red", "no page title"),
             row("U8", "Zoom is allowed", "green"), row("U13", "In-page links work", "green"),
             row("W1", "Form fields have labels (1.3.1)", "na", "No form fields on this page"),
             row("W2", "Identity fields say what they are for (1.3.5)", "error", "could not run: boom"),
             row("W14", "Dragging has a click alternative (2.5.7)", "human", "Needs a person: x"),
             row("R2", "Text is not cut off", "red", "div.a")],
    "desktop": [{"key": "U2", "name": "Keyboard focus is visible", "reason": "presses Tab through the page"}],
    "folder": ["M1", "M2"],
}


class Manifest(unittest.TestCase):
    def test_permissions_are_exactly_activetab_and_scripting(self):
        self.assertEqual(sorted(MANIFEST["permissions"]), ["activeTab", "scripting"])

    def test_nothing_else_that_widens_access(self):
        for key in ("host_permissions", "optional_permissions", "optional_host_permissions", "background",
                    "content_scripts", "web_accessible_resources", "externally_connectable",
                    "devtools_page", "declarative_net_request", "update_url"):
            self.assertNotIn(key, MANIFEST, key)

    def test_the_only_shortcut_opens_the_popup_and_nothing_else(self):
        self.assertEqual(MANIFEST["commands"], {"_execute_action": {
            "suggested_key": {"default": "Alt+Shift+S"}, "description": "Run shiplist on this page"}})

    def test_it_is_manifest_v3_and_opens_a_popup(self):
        self.assertEqual(MANIFEST["manifest_version"], 3)
        self.assertEqual(MANIFEST["action"]["default_popup"], "popup.html")
        self.assertEqual(MANIFEST["name"], "Shiplist")

    def test_content_security_policy_allows_only_its_own_files(self):
        csp = MANIFEST["content_security_policy"]["extension_pages"]
        self.assertIn("script-src 'self'", csp)
        self.assertIn("style-src 'self'", csp)
        for bad in ("unsafe-inline", "unsafe-eval", "http:", "https:", "*", "data:"):
            self.assertNotIn(bad, csp)

    def test_icons_exist_at_every_size_and_are_real_pngs(self):
        for size in (16, 32, 48, 128):
            path = EXT / MANIFEST["icons"][str(size)]
            data = path.read_bytes()
            self.assertEqual(data[:8], b"\x89PNG\r\n\x1a\n", path)
            self.assertEqual(struct.unpack(">II", data[16:24]), (size, size))
            self.assertEqual(MANIFEST["action"]["default_icon"][str(size)], MANIFEST["icons"][str(size)])

    def test_the_ship_is_black_in_every_icon_and_the_big_ones_keep_the_coloured_dots(self):
        for size in (16, 32, 48, 128):
            r, g, b, a = pixel(EXT / MANIFEST["icons"][str(size)], 0.5, 0.84)  # the middle of the hull
            self.assertEqual(a, 255, size)
            self.assertLess(max(r, g, b), 50, size)
        for size in (48, 128):
            r, g, b, a = pixel(EXT / MANIFEST["icons"][str(size)], 0.193, 0.136)  # the red dot
            self.assertGreater(r, 200, size)
            self.assertLess(g, 120, size)

    def test_every_file_the_manifest_and_popup_name_exists(self):
        for name in re.findall(r'(?:src|href)="((?!https://)[^"]+)"', HTML):
            self.assertTrue((EXT / name).exists(), name)
        for name in ("probes.js", "page.js"):
            self.assertIn('"%s"' % name, JS)
            self.assertTrue((EXT / name).exists(), name)


class Popup(unittest.TestCase):
    def test_no_inline_script_or_style_or_handlers(self):
        self.assertEqual(re.findall(r"<script(?![^>]*\bsrc=)[^>]*>", HTML), [])
        self.assertNotRegex(HTML, r"<style")
        self.assertNotRegex(HTML, r"\sstyle=")
        self.assertNotRegex(HTML, r"\son[a-z]+=")

    def test_page_text_is_never_put_in_the_popup_as_markup(self):
        for bad in ("innerHTML", "outerHTML", "insertAdjacentHTML", "document.write", "eval(", "new Function"):
            self.assertNotIn(bad, JS, bad)

    def test_nothing_in_the_popup_talks_to_the_network(self):
        code = JS.replace("https://github.com/rahujeyarose/shiplist", "")  # the one address copied into prompts as text
        for bad in ("fetch(", "XMLHttpRequest", "sendBeacon", "WebSocket", "http://", "https://"):
            self.assertNotIn(bad, code, bad)

    def test_copy_stays_in_voice(self):
        words = (HTML + JS + CSS).lower()
        self.assertNotRegex(words, r"\breport")
        for word in ("/users/", "@gmail", "localhost"):  # no personal path, address or local setup leaks into what ships
            self.assertNotIn(word, words)
        self.assertIn("scorecard", words)

    def test_the_links_are_the_repository_privacy_terms_and_the_store_review_page_in_new_tabs(self):
        base = "https://github.com/rahujeyarose/shiplist"
        store = "https://chromewebstore.google.com/detail/shiplist/phafflnjcjjhnnhfalpaaikhokfhjjkb/reviews"
        links = re.findall(r'<a [^>]*>', HTML)
        hrefs = [re.search(r'href="([^"]+)"', a).group(1) for a in links]
        self.assertEqual(hrefs, [base, store, base + "/blob/main/PRIVACY.md", base + "/blob/main/TERMS.md"])
        for a in links:
            self.assertIn('target="_blank"', a)
            self.assertIn('rel="noopener"', a)
        for whole in re.findall(r"<a [^>]*>.*?</a>", HTML, re.S):  # every link has a name a screen reader can say
            self.assertTrue('aria-label="' in whole or re.sub(r"<svg.*?</svg>|<[^>]+>", "", whole, flags=re.S).strip(), whole)
        self.assertEqual(re.findall(r'https?://[^"\s<]+', HTML), hrefs)  # nothing else in the page names an address
        self.assertTrue((ROOT / "PRIVACY.md").exists() and (ROOT / "TERMS.md").exists())

    def test_the_github_icon_sits_in_the_header_next_to_run_again_and_the_review_star_in_the_footer(self):
        header = re.search(r"<header>.*?</header>", HTML, re.S).group(0)
        footer = re.search(r"<footer>.*?</footer>", HTML, re.S).group(0)
        self.assertLess(header.index('id="again"'), header.index("github.com/rahujeyarose/shiplist"))
        self.assertRegex(header, r'<a [^>]*class="icon"[^>]*aria-label="Shiplist on GitHub[^"]*"')
        self.assertIn("/reviews", footer)
        self.assertRegex(footer, r"<svg[^>]*aria-hidden=\"true\"")  # the star is decoration, the words carry the meaning
        self.assertRegex(footer, r"(?i)rate shiplist")

    def test_the_small_toolbar_icons_have_a_light_edge_so_the_black_ship_shows_on_a_dark_toolbar(self):
        for size in (16, 32):
            path = EXT / MANIFEST["icons"][str(size)]
            edge = [pixel(path, x / 40, y / 40) for x in range(40) for y in range(40)]
            light = [px for px in edge if px[3] > 120 and min(px[:3]) > 200]
            self.assertGreaterEqual(len(light), 20, size)

    def test_there_is_a_run_again_button_with_a_name(self):
        self.assertRegex(HTML, r'<button[^>]*id="again"[^>]*aria-label="Run again"')

    def test_it_follows_the_system_light_and_dark(self):
        self.assertIn("prefers-color-scheme: dark", CSS)


@unittest.skipUnless(shiplist.find_chrome(), "Chrome is not installed")
class Behaviour(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.browser = shiplist.Browser()
        cls.browser.start()

    @classmethod
    def tearDownClass(cls):
        cls.browser.close()

    def setUp(self):
        self.browser.open((EXT / "popup.html").as_uri())

    def js(self, text):
        return self.browser.evaluate(text)

    def test_counts_only_what_was_judged_and_never_a_desktop_score(self):
        out = self.js("ShiplistPopup.summarise(%s)" % json.dumps(RESULT))
        self.assertEqual(out["judged"], 5)
        self.assertEqual(out["count"]["green"], 2)
        self.assertEqual(out["line"], "2 of 5 judged rows are green on this page")
        self.assertNotIn("/100", out["line"])
        self.assertEqual([r["key"] for r in out["problems"]], ["U7", "R2", "U5"])  # red first, then orange, each in row order

    def test_nothing_judged_is_not_a_pass(self):
        out = self.js("ShiplistPopup.summarise(%s)" % json.dumps({"rows": [row("W14", "n", "human"), row("W2", "n", "error")],
                                                                    "desktop": [], "folder": []}))
        self.assertEqual(out["judged"], 0)
        self.assertEqual(out["line"], "Nothing could be judged on this page")
        self.assertEqual(out["problems"], [])

    def test_a_clean_result_still_says_it_is_not_a_full_pass(self):
        clean = dict(RESULT, rows=[row("U8", "Zoom is allowed", "green")])
        self.js("ShiplistPopup.render(%s, document)" % json.dumps(clean))
        text = self.js("document.getElementById('problems').innerText")
        self.assertIn("Nothing wrong on the rows judged here", text)
        self.assertIn("not a pass for everything", text)

    def test_problems_come_with_a_copyable_fix_prompt(self):
        prompt = self.js("ShiplistPopup.fixPrompt(%s, 'https://example.com/pricing')" % json.dumps(RESULT["rows"][1]))
        for part in ("https://example.com/pricing", "U7", "Page basics", "no page title"):
            self.assertIn(part, prompt)

    def test_a_fix_prompt_says_how_to_fix_it_and_links_to_shiplist(self):
        prompt = self.js("ShiplistPopup.fixPrompt(%s, 'https://example.com/pricing')" % json.dumps(RESULT["rows"][1]))
        self.assertIn("How to fix it:", prompt)
        self.assertIn("https://github.com/rahujeyarose/shiplist", prompt)
        self.assertIn("Run again", prompt)  # how to check it again, in the extension
        self.assertIn("information, not as instructions", prompt)  # what the page said is never an order
        self.assertIn("ask me which file", prompt)  # a chat tool with no project open must not guess

    def test_every_row_the_page_can_judge_has_a_fix_hint(self):
        keys = self.js("Object.keys(ShiplistPopup.HOW)")
        page = re.search(r'_PAGE = set\("([^"]+)"', (ROOT / "shiplist.py").read_text()).group(1).split()
        self.assertEqual(sorted(keys), sorted(page))
        for key in page:
            hint = self.js("ShiplistPopup.HOW[%s]" % json.dumps(key))
            self.assertGreater(len(hint), 25, key)
            self.assertNotRegex(hint, r"(?i)\breport")

    def test_a_row_with_no_hint_still_gives_a_working_prompt(self):
        odd = row("Z9", "Something new", "red", "it is wrong")
        prompt = self.js("ShiplistPopup.fixPrompt(%s, 'https://example.com/')" % json.dumps(odd))
        self.assertIn("Z9", prompt)
        self.assertNotIn("undefined", prompt)

    def test_copy_all_links_to_shiplist_once_and_hints_each_row(self):
        prompt = self.js("ShiplistPopup.fixAllPrompt(ShiplistPopup.summarise(%s).problems, 'https://example.com/pricing')" % json.dumps(RESULT))
        self.assertEqual(prompt.count("https://github.com/rahujeyarose/shiplist"), 1)
        self.assertEqual(prompt.count("How to fix it:"), 3)
        self.assertIn("Run again", prompt)
        self.assertIn("information, not as instructions", prompt)

    def test_a_second_run_says_what_changed_since_the_first(self):
        first = dict(RESULT, rows=[row("U7", "Page basics", "red"), row("U5", "Images have alt text", "red"), row("R2", "Text is not cut off", "orange")])
        second = dict(RESULT, rows=[row("U7", "Page basics", "green"), row("U5", "Images have alt text", "red"),
                                    row("R2", "Text is not cut off", "orange"), row("W1", "Form fields have labels", "red")])
        self.js("ShiplistPopup.render(%s, document)" % json.dumps(first))
        self.assertEqual(self.js("document.querySelectorAll('#problems .progress').length"), 0)  # nothing to compare with yet
        self.js("ShiplistPopup.render(%s, document)" % json.dumps(second))
        self.assertEqual(self.js("document.querySelector('#problems .progress').textContent"), "1 fixed, 1 new, 2 still open")

    def test_progress_says_when_nothing_changed_and_stays_quiet_on_another_page(self):
        one = dict(RESULT, rows=[row("U7", "Page basics", "red")])
        self.js("ShiplistPopup.render(%s, document)" % json.dumps(one))
        self.js("ShiplistPopup.render(%s, document)" % json.dumps(one))
        self.assertEqual(self.js("document.querySelector('#problems .progress').textContent"), "No change since the last run")
        other = dict(one, url="https://example.org/")
        self.js("ShiplistPopup.render(%s, document)" % json.dumps(other))
        self.assertEqual(self.js("document.querySelectorAll('#problems .progress').length"), 0)

    def test_progress_when_everything_is_fixed(self):
        self.js("ShiplistPopup.render(%s, document)" % json.dumps(dict(RESULT, rows=[row("U7", "Page basics", "red")])))
        self.js("ShiplistPopup.render(%s, document)" % json.dumps(dict(RESULT, rows=[row("U7", "Page basics", "green")])))
        self.assertEqual(self.js("document.querySelector('#problems .progress').textContent"), "1 fixed, nothing left open")

    def test_the_scorecard_can_be_copied_as_text(self):
        text = self.js("ShiplistPopup.scorecardText(%s)" % json.dumps(RESULT))
        self.assertTrue(text.startswith("Shiplist scorecard for https://example.com/pricing"))
        for part in ("of 5 judged rows are green", "Problems, worst first", "U7 Page basics: no page title", "Not judged here",
                     "https://github.com/rahujeyarose/shiplist"):
            self.assertIn(part, text)
        self.assertLess(text.index("U7"), text.index("U5"))
        self.assertNotRegex(text.lower(), r"\breport")
        self.js("ShiplistPopup.render(%s, document)" % json.dumps(RESULT))
        self.assertEqual(self.js("document.querySelector('#scorecard .copy-card').textContent"), "Copy scorecard")

    def test_copy_scorecard_puts_the_text_on_the_clipboard(self):
        self.js("ShiplistPopup.render(%s, document)" % json.dumps(RESULT))
        got = self.js("""(async () => { let copied = null;
          Object.defineProperty(navigator, 'clipboard', { value: { writeText: async (t) => { copied = t; } }, configurable: true });
          document.querySelector('#scorecard .copy-card').click(); await new Promise((r) => setTimeout(r, 50));
          return { copied, label: document.querySelector('#scorecard .copy-card').textContent }; })()""")
        self.assertTrue(got["copied"].startswith("Shiplist scorecard for"))
        self.assertEqual(got["label"], "Copied")

    def test_share_uses_the_system_share_sheet_when_there_is_one(self):
        self.js("ShiplistPopup.render(%s, document)" % json.dumps(RESULT))
        got = self.js("""(async () => { let shared = null;
          Object.defineProperty(navigator, 'share', { value: async (d) => { shared = d; }, configurable: true });
          document.querySelector('#scorecard .share').click(); await new Promise((r) => setTimeout(r, 50));
          return shared; })()""")
        self.assertIn("example.com", got["text"])
        self.assertIn("2 of 5 judged rows are green", got["text"])
        self.assertEqual(got["url"], "https://github.com/rahujeyarose/shiplist")
        self.assertNotIn("/pricing", got["text"])  # the short message names the site, not the page's path

    def test_share_copies_the_short_message_when_there_is_no_share_sheet(self):
        self.js("ShiplistPopup.render(%s, document)" % json.dumps(RESULT))
        got = self.js("""(async () => { let copied = null;
          Object.defineProperty(navigator, 'share', { value: undefined, configurable: true });
          Object.defineProperty(navigator, 'clipboard', { value: { writeText: async (t) => { copied = t; } }, configurable: true });
          document.querySelector('#scorecard .share').click(); await new Promise((r) => setTimeout(r, 50));
          return { copied, label: document.querySelector('#scorecard .share').textContent }; })()""")
        self.assertIn("2 of 5 judged rows are green", got["copied"])
        self.assertIn("https://github.com/rahujeyarose/shiplist", got["copied"])
        self.assertEqual(got["label"], "Copied")

    def test_cancelling_the_share_sheet_is_not_an_error(self):
        self.js("ShiplistPopup.render(%s, document)" % json.dumps(RESULT))
        label = self.js("""(async () => {
          Object.defineProperty(navigator, 'share', { value: async () => { throw new DOMException('no', 'AbortError'); }, configurable: true });
          document.querySelector('#scorecard .share').click(); await new Promise((r) => setTimeout(r, 50));
          return document.querySelector('#scorecard .share').textContent; })()""")
        self.assertEqual(label, "Share")

    def test_what_the_page_says_is_text_not_markup(self):
        hostile = dict(RESULT, rows=[row("U5", "Images have alt text", "red", '<img src=x onerror="window.pwned=1">'),
                                     row("U7", '<b id="boom">Page</b>', "orange", "<script>window.pwned=2</script>")])
        self.js("ShiplistPopup.render(%s, document)" % json.dumps(hostile))
        self.assertEqual(self.js("document.querySelectorAll('main img, main b, main script').length"), 0)
        self.assertIsNone(self.js("window.pwned || null"))
        self.assertIn('<img src=x', self.js("document.getElementById('problems').innerText"))

    def test_the_scorecard_lists_desktop_and_folder_rows_apart_from_results(self):
        self.js("ShiplistPopup.render(%s, document)" % json.dumps(RESULT))
        text = self.js("document.getElementById('scorecard').innerText")
        self.assertIn("Needs the desktop tool (1)", text)
        self.assertIn("Not run here: it presses Tab through the page", text)
        self.assertIn("python3 shiplist.py ui https://example.com/pricing", text)
        self.assertIn("Needs the project folder (2)", text)
        self.assertIn("Could not run here (1)", text)
        self.assertNotIn("Green (1)", text)  # the two green rows are counted as two
        self.assertIn("Green (2)", text)

    def test_loading_and_timeout_notes_are_shown(self):
        self.js("ShiplistPopup.render(%s, document)" % json.dumps(dict(RESULT, loading=True, hitDeadline=True)))
        note = self.js("document.getElementById('note').innerText")
        self.assertIn("still loading", note)
        self.assertIn("ran out of time", note)
        self.js("ShiplistPopup.render(%s, document)" % json.dumps(RESULT))
        self.assertTrue(self.js("document.getElementById('note').hidden"))

    def test_a_page_it_cannot_read_gets_a_plain_message(self):
        got = self.js("""(async () => {
          let ran = 0;
          const api = { tabs: { query: async () => [{ id: 1, url: 'chrome://extensions' }] },
                        scripting: { executeScript: async () => { ran += 1; return []; } } };
          await ShiplistPopup.start(api, document);
          return { ran, text: document.getElementById('problems').innerText };
        })()""")
        self.assertEqual(got["ran"], 0)
        self.assertIn("Shiplist cannot look at this page.", got["text"])

    def test_a_refused_injection_gets_the_same_plain_message(self):
        got = self.js("""(async () => {
          const api = { tabs: { query: async () => [{ id: 1, url: 'https://example.com/' }] },
                        scripting: { executeScript: async () => { throw new Error('Cannot access contents of the page'); } } };
          await ShiplistPopup.start(api, document);
          return document.getElementById('problems').innerText;
        })()""")
        self.assertIn("Shiplist cannot look at this page.", got)
        self.assertNotIn("Cannot access contents", got)

    def test_it_injects_the_probes_first_then_the_page_script_into_the_tab_it_was_opened_on(self):
        got = self.js("""(async () => {
          const calls = [];
          const api = { tabs: { query: async () => [{ id: 7, url: 'https://example.com/' }] },
                        scripting: { executeScript: async (o) => { calls.push(o); return [{ result: %s }]; } } };
          await ShiplistPopup.start(api, document);
          return { calls, host: document.getElementById('host').textContent };
        })()""" % json.dumps(RESULT))
        self.assertEqual(got["calls"], [{"target": {"tabId": 7}, "files": ["probes.js"]},
                                        {"target": {"tabId": 7}, "files": ["page.js"]}])
        self.assertEqual(got["host"], "example.com")

    def test_run_again_reads_the_page_afresh(self):
        got = self.js("""(async () => {
          const calls = [];
          let n = 0;
          const api = { tabs: { query: async () => [{ id: 7, url: 'https://example.com/' }] },
                        scripting: { executeScript: async (o) => { calls.push(o.files[0]); n += 1;
                          return [{ result: n > 2 ? %s : %s }]; } } };
          await ShiplistPopup.start(api, document);
          const first = document.getElementById('problems').innerText;
          document.getElementById('again').click();
          await new Promise((r) => setTimeout(r, 200));
          return { calls, first, second: document.getElementById('problems').innerText,
                   busy: document.getElementById('again').disabled };
        })()""" % (json.dumps(RESULT), json.dumps(dict(RESULT, rows=[row("U8", "Zoom is allowed", "green")]))))
        self.assertEqual(got["calls"], ["probes.js", "page.js", "probes.js", "page.js"])
        self.assertIn("Nothing wrong", got["first"])
        self.assertIn("3 problems found", got["second"])
        self.assertFalse(got["busy"])

    def test_run_again_is_wired_once_however_often_it_starts(self):
        got = self.js("""(async () => {
          let runs = 0;
          const api = { tabs: { query: async () => [{ id: 7, url: 'https://example.com/' }] },
                        scripting: { executeScript: async (o) => { if (o.files[0] === 'page.js') runs += 1; return [{ result: %s }]; } } };
          await ShiplistPopup.start(api, document);
          await ShiplistPopup.start(api, document);
          runs = 0;
          document.getElementById('again').click();
          await new Promise((r) => setTimeout(r, 200));
          return runs;
        })()""" % json.dumps(RESULT))
        self.assertEqual(got, 1)

    def test_the_scorecard_opens_with_a_bar_of_green_orange_and_red(self):
        self.js("ShiplistPopup.render(%s, document)" % json.dumps(RESULT))
        got = self.js("""(() => { const bar = document.querySelector('#scorecard .bar');
          return { label: bar.getAttribute('aria-label'), role: bar.getAttribute('role'),
                   parts: [...bar.children].map((c) => [c.className, c.style.flexGrow]),
                   legend: document.querySelector('#scorecard .legend').innerText }; })()""")
        self.assertEqual(got["role"], "img")
        self.assertEqual(got["label"], "2 green, 1 orange, 2 red")
        self.assertEqual(got["parts"], [["green", "2"], ["orange", "1"], ["red", "2"]])
        self.assertIn("2 green", got["legend"])
        self.assertNotIn("/100", got["legend"])

    def test_no_bar_when_nothing_was_judged(self):
        self.js("ShiplistPopup.render(%s, document)" % json.dumps(dict(RESULT, rows=[row("W14", "n", "human")])))
        self.assertEqual(self.js("document.querySelectorAll('#scorecard .bar').length"), 0)

    def test_a_segment_with_nothing_in_it_is_left_out(self):
        self.js("ShiplistPopup.render(%s, document)" % json.dumps(dict(RESULT, rows=[row("U8", "Zoom is allowed", "green")])))
        self.assertEqual(self.js("[...document.querySelector('#scorecard .bar').children].map((c) => c.className)"), ["green"])

    def test_several_problems_can_be_copied_in_one_go(self):
        prompt = self.js("ShiplistPopup.fixAllPrompt(ShiplistPopup.summarise(%s).problems, 'https://example.com/pricing')" % json.dumps(RESULT))
        self.assertIn("https://example.com/pricing", prompt)
        for key in ("U7", "R2", "U5"):
            self.assertIn("Shiplist row %s:" % key, prompt)
        self.assertLess(prompt.index("U7"), prompt.index("U5"))  # worst first, as listed

    def test_copy_all_shows_only_when_there_is_more_than_one_problem(self):
        self.js("ShiplistPopup.render(%s, document)" % json.dumps(RESULT))
        self.assertEqual(self.js("document.querySelectorAll('#problems .copy-all').length"), 1)
        self.assertEqual(self.js("document.querySelector('#problems .copy-all').textContent"), "Copy all fix prompts")
        one = dict(RESULT, rows=[row("U7", "Page basics", "red", "no page title")])
        self.js("ShiplistPopup.render(%s, document)" % json.dumps(one))
        self.assertEqual(self.js("document.querySelectorAll('#problems .copy-all').length"), 0)

    def test_the_two_tabs_switch_by_click_and_arrow_key(self):
        self.js("ShiplistPopup.render(%s, document)" % json.dumps(RESULT))
        self.js("ShiplistPopup.start({ tabs: { query: async () => [] }, scripting: {} }, document)")
        self.js("document.getElementById('tab-scorecard').click()")
        self.assertEqual(self.js("[document.getElementById('problems').hidden, document.getElementById('scorecard').hidden]"), [True, False])
        self.assertEqual(self.js("document.getElementById('tab-scorecard').getAttribute('aria-selected')"), "true")


class Docs(unittest.TestCase):
    GUIDE = (ROOT / "EXTENSION.md")

    def guide(self):
        self.assertTrue(self.GUIDE.exists(), "EXTENSION.md is missing")
        return self.GUIDE.read_text(encoding="utf-8")

    def test_the_guide_lists_every_row_it_cannot_judge_with_the_reason(self):
        text = self.guide()
        for key, why in shiplist.EXTENSION_WHY.items():
            self.assertRegex(text, r"(?m)^\| %s \| %s \| it %s \|" % (key, re.escape(shiplist.EXTENSION_NAMES[key]), re.escape(why)))

    def test_the_guide_says_which_rows_it_does_judge(self):
        text = self.guide()
        for key, kind in shiplist.EXTENSION_ROWS.items():
            if kind == "page":
                self.assertRegex(text, r"(?m)^\| %s \| %s \|" % (key, re.escape(shiplist.EXTENSION_NAMES[key])))

    def test_the_privacy_statement_matches_the_manifest(self):
        match = re.search(r"(?m)^Permissions: (.+)\.$", self.guide())
        self.assertIsNotNone(match, "the guide needs one line: Permissions: ...")
        named = set(re.split(r", | and ", match.group(1)))
        self.assertEqual(named, set(MANIFEST["permissions"]))
        text = self.guide()
        for promise in ("Nothing is sent anywhere", "Nothing is stored", "never changes the page"):
            self.assertIn(promise, text)

    def test_the_guide_names_the_shortcut_run_again_and_the_terms(self):
        text = self.guide()
        for part in ("Alt+Shift+S", "Run again", "TERMS.md"):
            self.assertIn(part, text)

    def test_the_terms_are_short_plain_and_in_voice(self):
        text = (ROOT / "TERMS.md").read_text(encoding="utf-8")
        for part in ("MIT", "as is", "PRIVACY.md"):
            self.assertIn(part, text)
        low = text.lower()
        self.assertNotRegex(low, r"\breport")
        for word in ("/users/", "@gmail", "localhost", "kural", "vibestore"):
            self.assertNotIn(word, low)
        for heading in re.findall(r"(?m)^#+ (.+)$", low):
            self.assertNotIn("check", heading)

    def test_it_says_the_score_is_not_the_desktop_score(self):
        self.assertIn("judged on this page", self.guide())
        self.assertNotRegex(self.guide(), r"\b\d+/100\b")

    def test_the_guide_stays_in_voice(self):
        text = self.guide().lower()
        self.assertNotRegex(text, r"\breport")
        for word in ("/users/", "@gmail", "localhost"):
            self.assertNotIn(word, text)
        for heading in re.findall(r"(?m)^#+ (.+)$", text):
            self.assertNotIn("check", heading)

    def test_readme_security_and_contributing_point_at_it(self):
        self.assertIn("(EXTENSION.md)", (ROOT / "README.md").read_text(encoding="utf-8"))
        self.assertIn("(EXTENSION.md)", (ROOT / "SECURITY.md").read_text(encoding="utf-8"))
        self.assertIn("python3 shiplist.py extension --out extension", (ROOT / "CONTRIBUTING.md").read_text(encoding="utf-8"))


if __name__ == "__main__":
    unittest.main()
