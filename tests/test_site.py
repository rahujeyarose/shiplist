"""Tests for the landing page.  Run:  python3 -m unittest discover -s tests"""
import base64
import hashlib
import json
import struct
import pathlib
import re
import unittest

ROOT = pathlib.Path(__file__).resolve().parent.parent
REPO = "https://github.com/rahujeyarose/shiplist"


class Page(unittest.TestCase):
    def setUp(self):
        self.page = (ROOT / "site" / "index.html").read_text(encoding="utf-8")
        self.readme = (ROOT / "README.md").read_text(encoding="utf-8")

    def test_the_button_goes_to_the_repo(self):
        self.assertIn('href="%s"' % REPO, self.page)

    def test_the_headline_asks_and_the_line_answers(self):
        self.assertIn("<h1>Your app works. Is it ready to ship?</h1>", self.page)
        self.assertIn('<p class="who">Vibe coded or written by hand, <a href="%s/blob/main/REPORT.md" target="_blank" rel="noopener">'
                      'get its scorecard<span class="sr"> (opens in a new tab)</span></a> before you go live.</p>' % REPO, self.page)
        self.assertIn("<title>shiplist: is your app ready to ship?</title>", self.page)
        self.assertNotIn("sort out before real users", self.page)

    def test_nothing_is_loaded_from_anywhere(self):
        self.assertEqual(re.findall(r"<script[^>]+src=|<link(?! rel=\"canonical\")[^>]+href=\"https?:|@import|url\(\s*['\"]?https?:", self.page), [])

    def test_the_wave_has_25_dots(self):
        self.assertIn("const DOTS = 25", self.page)

    def test_motion_stops_for_people_who_ask_for_less(self):
        self.assertIn("prefers-reduced-motion: reduce", self.page)

    def test_it_stays_light(self):
        self.assertLess(len(self.page.encode("utf-8")), 42000)

    def test_security_headers_allow_exactly_this_script_and_style(self):
        config = json.loads((ROOT / "site" / "vercel.json").read_text(encoding="utf-8"))
        headers = {h["key"]: h["value"] for h in config["headers"][0]["headers"]}
        policy = headers["Content-Security-Policy"]
        self.assertIn("default-src 'none'", policy)
        self.assertIn("frame-ancestors 'none'", policy)
        self.assertNotIn("unsafe", policy)
        for tag in ("script", "style"):
            allowed = re.search(r"%s-src ([^;]+)" % tag, policy).group(1).split()
            pages = [self.page, (ROOT / "site" / "404.html").read_text(encoding="utf-8")]
            bodies = dict.fromkeys(b for page in pages for b in re.findall(r"<%s>(.*?)</%s>" % (tag, tag), page, re.S))
            hashes = ["'sha256-%s'" % base64.b64encode(hashlib.sha256(b.encode("utf-8")).digest()).decode() for b in bodies]
            self.assertEqual(allowed, hashes)
        self.assertIn("img-src 'self'", policy)
        self.assertEqual(headers["X-Content-Type-Options"], "nosniff")

    def test_every_page_has_one_main_landmark_around_its_content(self):
        for name in ("index.html", "404.html"):
            page = (ROOT / "site" / name).read_text(encoding="utf-8")
            self.assertEqual(len(re.findall(r"<main[ >]", page)), 1, name)
            inside = re.search(r"<main[^>]*>(.*?)</main>", page, re.S).group(1)
            self.assertIn("<h1", inside, name)
            self.assertNotIn("<script", inside, name)
            self.assertNotIn('class="report', inside, name)  # the full-page views are laid over it, not inside it
        inside = re.search(r"<main[^>]*>(.*?)</main>", self.page, re.S).group(1)
        for part in ('class="stage"', 'class="who"', 'class="go"', 'class="sample"'):
            self.assertIn(part, inside)

    def test_the_old_parking_address_goes_home(self):
        # the domain's parking page sent visitors to /lander, and browsers remember it
        config = json.loads((ROOT / "site" / "vercel.json").read_text(encoding="utf-8"))
        self.assertIn({"source": "/lander", "destination": "/", "permanent": False},
                      config.get("redirects", []))

    def test_the_button_opens_a_new_tab_and_says_so(self):
        link = re.search(r'<a class="go" [^>]*>.*?</a>', self.page, re.S).group(0)
        self.assertIn('target="_blank"', link)
        self.assertIn('rel="noopener"', link)
        self.assertIn('aria-label="Open on GitHub (opens in a new tab)"', link)
        self.assertEqual(link.count('<svg aria-hidden="true"'), 2)

    def test_the_page_carries_the_logo(self):
        brand = (ROOT / "brand" / "shiplist-logo.svg").read_text(encoding="utf-8")
        shapes = re.findall(r' d="([^"]+)"', brand)
        self.assertEqual(len(shapes), 2)  # hull and lettering
        for shape in shapes:
            self.assertIn(shape, self.page)

    def test_the_tab_icon_is_there_in_formats_safari_can_read(self):
        for href in ("/favicon.ico", "/icon.svg", "/apple-touch-icon.png"):
            self.assertIn('href="%s?v=3"' % href, self.page)
        site = ROOT / "site"
        self.assertEqual((site / "favicon.ico").read_bytes()[:4], b"\x00\x00\x01\x00")
        self.assertEqual((site / "apple-touch-icon.png").read_bytes()[:8], b"\x89PNG\r\n\x1a\n")
        self.assertTrue((site / "icon.svg").is_file())

    def test_the_site_can_be_installed(self):
        """A web app manifest with a name, start page, display mode and 192 and 512 icons, that the page links and the
        security policy lets the browser fetch."""
        site = ROOT / "site"
        self.assertIn('<link rel="manifest" href="/manifest.webmanifest">', self.page)
        manifest = json.loads((site / "manifest.webmanifest").read_text(encoding="utf-8"))
        self.assertEqual(manifest["name"], "shiplist")
        self.assertEqual(manifest["start_url"], "/")
        self.assertEqual(manifest["display"], "standalone")
        sizes = {}
        for icon in manifest["icons"]:
            data = (site / icon["src"].lstrip("/")).read_bytes()
            self.assertEqual(data[:8], b"\x89PNG\r\n\x1a\n")
            self.assertEqual("%dx%d" % struct.unpack(">II", data[16:24]), icon["sizes"])
            sizes[icon["sizes"]] = icon["type"]
        self.assertEqual(sizes, {"192x192": "image/png", "512x512": "image/png"})
        config = json.loads((site / "vercel.json").read_text(encoding="utf-8"))
        policy = {h["key"]: h["value"] for h in config["headers"][0]["headers"]}["Content-Security-Policy"]
        self.assertIn("manifest-src 'self'", policy)  # default-src 'none' would otherwise block it

    def test_there_is_a_named_moon_switch_and_the_choice_is_remembered(self):
        button = re.search(r"<button [^>]*>.*?</button>", self.page, re.S)
        self.assertIsNotNone(button)
        self.assertIn('aria-label="Dark mode"', button.group(0))
        self.assertIn("aria-pressed", button.group(0))
        self.assertIn("localStorage", self.page.split("</head>")[0])  # before first paint

    def test_text_stays_readable_in_both_modes(self):
        def light_of(colour):
            c = colour.lstrip("#")
            if len(c) == 3:
                c = "".join(x * 2 for x in c)
            parts = [int(c[i:i + 2], 16) / 255 for i in (0, 2, 4)]
            r, g, b = [p / 12.92 if p <= 0.04045 else ((p + 0.055) / 1.055) ** 2.4 for p in parts]
            return 0.2126 * r + 0.7152 * g + 0.0722 * b

        def ratio(a, b):
            high, low = sorted((light_of(a), light_of(b)), reverse=True)
            return (high + 0.05) / (low + 0.05)

        themes = [dict(re.findall(r"--([a-z-]+):(#[0-9a-f]+)", block))
                  for block in re.findall(r"\{[^{}]*--bg:[^{}]*\}", self.page)]
        self.assertEqual(len(themes), 3)  # light, dark by system, dark by switch
        self.assertEqual(themes[1], themes[2])
        for theme in themes:
            for text, back in (("ink", "bg"), ("soft", "bg"), ("on-ink", "ink")):
                self.assertGreaterEqual(ratio(theme[text], theme[back]), 4.5, (text, back, theme))

    def test_each_dot_names_a_touch_point_from_the_report(self):
        report = (ROOT / "REPORT.md").read_text(encoding="utf-8")
        names = re.findall(r"^\d+\. ([^:]+): ", report.split("TOUCH-POINTS")[1].split("STATUS")[0], re.M)
        self.assertEqual(len(names), 25)
        points = re.findall(r'^  \["([^"]+)", "(?:[^"\\]|\\.)+"\],?$', self.page, re.M)
        self.assertEqual(points, names)  # same names, same order

    def test_the_captions_work_without_a_mouse(self):
        self.assertIn('aria-live="polite"', self.page)
        self.assertIn('setAttribute("tabindex", "0")', self.page)
        self.assertIn('"ArrowRight"', self.page)
        self.assertIn('"wheel"', self.page)
        self.assertNotIn("innerHTML", self.page)

    def test_going_back_to_light_plays_the_circle_in_reverse(self):
        self.assertIn(".closing::view-transition-old(root){z-index:1}", self.page)
        self.assertIn('"::view-transition-old(root)" : "::view-transition-new(root)"', self.page)

    def test_an_interrupted_switch_leaves_the_newer_one_alone(self):
        self.assertIn('if (latest === transition) root.classList.remove("closing");', self.page)

    def test_a_second_button_opens_a_sample_scorecard_of_this_page(self):
        button = re.search(r'<a class="sample" href="#scorecard">(.*?)</a>', self.page, re.S)
        self.assertRegex(button.group(1), r'^<svg [^>]*aria-hidden="true"[^>]*>.*</svg><span><b>View a sample shiplist scorecard</b><small>Run on this very page</small></span>$')
        self.assertLess(self.page.index('class="go"'), button.start())
        self.assertNotIn("<footer", self.page)
        card = self.page.split('<section class="report" id="scorecard"')[1].split("</section>")[0]
        self.assertIn("Sample scorecard", card)
        self.assertIn("run on this very page", card)
        self.assertIn('href="#"', card)  # a way back

    def test_the_report_lists_all_25_and_its_score_adds_up(self):
        names = re.findall(r"^\d+\. ([^:]+): ", (ROOT / "REPORT.md").read_text(encoding="utf-8")
                           .split("TOUCH-POINTS")[1].split("STATUS")[0], re.M)
        rows = re.findall(r'<li data-status="(\w+)"><span class="what"><b>([^<]+)</b>', self.page)
        self.assertEqual([name for _, name in rows], names)
        points = [6] * 10 + [3] * 10 + [2] * 5
        share = {"green": 1, "orange": 0.5, "red": 0, "black": 0}
        applies = [(points[i], share[status]) for i, (status, _) in enumerate(rows) if status != "na"]
        score = int(100 * sum(p * s for p, s in applies) / sum(p for p, _ in applies) + 0.5)
        self.assertIn('<p class="score">%d<span>/100</span></p>' % score, self.page)
        self.assertIn("based on %d of 25 items" % len(applies), self.page)

    def test_the_report_stays_readable_and_gives_focus_back(self):
        self.assertNotIn("[data-status=na]{opacity", self.page)
        self.assertIn('document.querySelector(`[href="#${shown.id}"]`).focus', self.page)

    def test_report_text_cannot_show_through_the_corner_buttons(self):
        self.assertIn("body:has(.report:target) button,.close{background:var(--bg)}", self.page)

    def test_the_score_heading_is_kept(self):
        self.assertIn('<h2 id="report-title">Shiplist score for this page:</h2>', self.page)

    def test_the_graphs_match_the_rows(self):
        rows = re.findall(r'<li data-status="(\w+)">', self.page)
        self.assertIn('stroke-dasharray="97 100"', self.page)
        for status in ("green", "orange", "red", "black", "na"):
            self.assertIn('data-count="%s">%d<' % (status, rows.count(status)), self.page)
        share = {"green": 1, "orange": 0.5, "red": 0, "black": 0}
        for name, first, last in (("Critical", 0, 10), ("Important", 10, 20), ("Lesser", 20, 25)):
            got = [share[r] for r in rows[first:last] if r != "na"]
            percent = int(100 * sum(got) / len(got) + 0.5)
            self.assertRegex(self.page, r'<dt>%s</dt><dd><svg[^>]*>.*?width="%d".*?</svg>%d%%</dd>' % (name, percent, percent))

    def test_the_report_ends_with_how_to_fix_things(self):
        report = self.page.split('<section class="report" id="scorecard"')[1].split("</section>")[0]
        self.assertNotIn("Fix first", report)
        self.assertNotIn("Not verified", report)
        self.assertIn("How to fix what you find", report)
        links = re.findall(r'href="https://github\.com/rahujeyarose/shiplist/blob/main/(topics/[\w-]+\.md)"', report)
        self.assertGreaterEqual(len(links), 8)
        for path in links:
            self.assertTrue((ROOT / path).is_file(), path)
        self.assertIn('rel="noopener"', report)

    def test_the_black_dot_shows_on_a_black_page(self):
        self.assertIn(".split .black::before{box-shadow:0 0 0 1px var(--soft)}", self.page)

    def test_graph_colours_do_not_repaint_the_logo(self):
        self.assertNotRegex(self.page, r"(?m)^rect\{")
        self.assertIn(".split rect,.tiers rect{fill:var(--tone)}", self.page)

    def test_a_short_desktop_window_tightens_up(self):
        self.assertIn("@media (min-width:700px) and (max-height:760px){", self.page)

    def test_both_buttons_share_one_size_and_shape(self):
        self.assertIn(".go,.sample{width:min(100%,330px);min-height:60px;justify-content:flex-start;border-radius:999px}", self.page)

    def test_the_landing_page_has_no_third_link(self):
        self.assertNotIn('class="start"', self.page)
        self.assertNotIn(".start{", self.page)

    def test_the_scorecard_ends_with_the_full_list(self):
        card = self.page.split('<section class="report" id="scorecard"')[1].split("</section>")[0]
        link = 'href="%s/blob/main/LIST.md" target="_blank" rel="noopener">Go deeper: all 98 items on GitHub' % REPO
        self.assertIn(link, card)
        items = re.findall(r"(?m)^- \[ \]", (ROOT / "LIST.md").read_text(encoding="utf-8"))
        self.assertEqual(len(items), 98)

    def test_the_tab_icon_is_two_black_lines_over_the_ship(self):
        icon = (ROOT / "site" / "icon.svg").read_text(encoding="utf-8")
        self.assertNotIn("<circle", icon)
        self.assertEqual(len(re.findall(r'<rect x="', icon)), 2)  # the two list lines
        self.assertEqual(icon.count("<path "), 1)                 # the hull
        self.assertIn('<g fill="#1d1d1f"', icon)
        self.assertIn('rx="22" fill="#ffffff"', icon)             # shows on dark tab bars too

    def test_the_corner_mark_opens_the_credits(self):
        corner = re.search(r'<a class="corner" href="#credits" aria-label="Credits and copyright">(.*?)</a>', self.page, re.S).group(1)
        self.assertEqual(corner.count("<circle"), 3)
        self.assertNotIn("<text", corner)
        credits = self.page.split('<section class="report credits" id="credits"')[1].split("</section>")[0]
        holder = re.search(r"Copyright \(c\) (.+)", (ROOT / "LICENSE").read_text()).group(1)
        self.assertIn("© " + holder, credits)
        self.assertIn("MIT", credits)
        self.assertIn("blob/main/LICENSE", credits)
        self.assertIn("SIL Open Font License", credits)
        self.assertIn('href="#"', credits)

    def test_the_credits_end_with_privacy_and_terms(self):
        credits = self.page.split('<section class="report credits" id="credits"')[1].split("</section>")[0]
        footer = re.search(r'<p class="small legal">(.*?)</p>', credits, re.S).group(1)
        base = "https://github.com/rahujeyarose/shiplist/blob/main/"
        links = re.findall(r"<a [^>]*>", footer)
        self.assertEqual([re.search(r'href="([^"]+)"', a).group(1) for a in links], [base + "PRIVACY.md", base + "TERMS.md"])
        for a in links:
            self.assertIn('target="_blank"', a)
            self.assertIn('rel="noopener"', a)
        self.assertEqual(footer.count("opens in a new tab"), 2)
        self.assertTrue(credits.rstrip().endswith("</p>\n</div>"))
        self.assertLess(credits.index("Wordmark drawn from Inter"), credits.index('class="small legal"'))
        for name in ("PRIVACY.md", "TERMS.md"):
            self.assertTrue((ROOT / name).exists(), name)

    def test_the_hotspot_cursor_takes_its_colours_from_the_theme(self):
        # the cursor is the path with class "cur" itself, so a "descendant path" rule never reached it and it
        # stayed black on the dark page
        css = self.page.split("<style>")[1].split("</style>")[0]
        rules = re.findall(r"\.cur\{([^}]*)\}", css)
        body = ";".join(rules)
        self.assertIn("fill:var(--ink)", body)
        self.assertIn("stroke:var(--bg)", body)
        self.assertNotIn(".cur path", css)

    def test_the_scorecard_link_stays_on_one_line(self):
        self.assertRegex(self.page, r"\.who a\{[^}]*white-space:nowrap")

    def test_the_readme_opens_like_the_site(self):
        top = self.readme.split("## The basics")[0]
        self.assertIn('srcset="brand/shiplist-logo-dark.svg"', top)
        self.assertIn('<img src="brand/shiplist-logo.svg" alt="shiplist"', top)
        self.assertIn("**Your app works. Is it ready to ship?**", top)
        self.assertIn("Vibe coded or written by hand, [get its scorecard](REPORT.md) before you go live.", top)
        self.assertNotIn("sort out before real users", self.readme)

    def test_the_readme_says_scorecard(self):
        words = re.sub(r"\]\([^)]*\)", "]", self.readme)  # file names keep theirs
        self.assertNotRegex(words, r"(?i)\breport\b")
        self.assertIn("## Get your shiplist score", self.readme)
        self.assertIn("(SCORECARD.md)", self.readme)
        self.assertIn("(https://shiplist.si)", self.readme)

    def test_the_scorecard_file_matches_the_one_on_the_site(self):
        text = (ROOT / "SCORECARD.md").read_text(encoding="utf-8")
        site = re.findall(r'<li data-status="(\w+)"><span class="what"><b>([^<]+)</b>', self.page)
        rows = re.findall(r"(?m)^\| \d+ \| ([^|]+?) \| \S+ (Green|Orange|Red|Black|N/A) \|", text)
        self.assertEqual(rows, [(name, {"na": "N/A"}.get(status, status.title())) for status, name in site])
        self.assertIn("97/100", text)
        self.assertIn("(https://shiplist.si/#scorecard)", text)

    def test_the_readme_carries_the_credits(self):
        credits = self.readme.split("## Credits")[1].split("## Licence")[0]
        for words in ("© 2026 rahujeyarose", "SIL Open Font License", "Gitleaks", "OSV-Scanner", "pip-audit", "GitHub, Inc."):
            self.assertIn(words, credits)

    def test_the_linked_pages_say_scorecard_too(self):
        for name in ("README.md", "REPORT.md", "SAMPLE-REPORT.md", "SCAN.md", "LIST.md", "SCORECARD.md"):
            text = (ROOT / name).read_text(encoding="utf-8")
            words = re.sub(r"\]\([^)]*\)", "]", text)  # file names keep theirs
            self.assertNotRegex(words, r"(?i)\breport\b|\b(two|saved|sample|your) reports\b", name)
            self.assertNotIn("#compare-two-reports", text)

    def test_scrolled_text_passes_under_a_solid_top_strip(self):
        self.assertIn('.report::before{content:"";position:fixed;z-index:1;top:0;left:0;right:0;height:68px;background:var(--bg)}', self.page)

    def test_a_shared_link_shows_a_picture(self):
        head = self.page.split("</head>")[0]
        for tag in ('<meta property="og:image" content="https://shiplist.si/og.png">',
                    '<meta property="og:url" content="https://shiplist.si/">',
                    '<meta name="twitter:card" content="summary_large_image">',
                    '<link rel="canonical" href="https://shiplist.si/">'):
            self.assertIn(tag, head)
        picture = (ROOT / "site" / "og.png").read_bytes()
        self.assertEqual(picture[:8], b"\x89PNG\r\n\x1a\n")
        self.assertEqual((int.from_bytes(picture[16:20], "big"), int.from_bytes(picture[20:24], "big")), (1200, 630))
        self.assertLess(len(picture), 300000)  # some apps drop large pictures

    def test_the_moon_button_only_shows_when_it_works(self):
        self.assertRegex(self.page, r'<button type="button" aria-label="Dark mode" aria-pressed="false" hidden>')
        self.assertIn("button[hidden]{display:none}", self.page)  # a display rule would otherwise beat hidden
        self.assertIn("toggle.hidden = false", self.page)

    def test_a_wrong_address_gets_our_own_page(self):
        page = (ROOT / "site" / "404.html").read_text(encoding="utf-8")
        for words in ('<html lang="en">', "<title>Page not found · shiplist</title>", "<h1>", 'href="/"'):
            self.assertIn(words, page)

    def test_the_www_address_goes_to_the_main_one(self):
        config = json.loads((ROOT / "site" / "vercel.json").read_text(encoding="utf-8"))
        self.assertIn({"source": "/:path*", "has": [{"type": "host", "value": "www.shiplist.si"}],
                       "destination": "https://shiplist.si/:path*", "permanent": True}, config["redirects"])

    def test_the_verdict_and_score_follow_from_the_rows(self):
        rows = re.findall(r'<li data-status="(\w+)">', self.page)
        verdict = ("Do not launch" if "black" in rows else "Fix before launch" if "red" in rows
                   else "Confirm the orange items first" if "orange" in rows else "Ready on these 25")
        points = [6] * 10 + [3] * 10 + [2] * 5
        share = {"green": 1, "orange": 0.5, "red": 0, "black": 0}
        applies = [(w, share[r]) for w, r in zip(points, rows) if r != "na"]
        score = int(100 * sum(w * x for w, x in applies) / sum(w for w, _ in applies) + 0.5)
        self.assertIn('<p class="verdict">%s</p>' % verdict, self.page)
        self.assertIn('<p class="score">%d<span>' % score, self.page)
        card = (ROOT / "SCORECARD.md").read_text(encoding="utf-8")
        self.assertIn("**Score %d/100, based on %d of 25 items. %s.**" % (score, len(applies), verdict), card)
        self.assertIn("(SCORECARD.md)", self.readme)
        self.assertIn("scorecard, %d/100]" % score, self.readme)

    def test_the_monitoring_row_names_what_was_tried(self):
        self.assertIn("A test alert reached the owner's inbox", self.page)


if __name__ == "__main__":
    unittest.main()
