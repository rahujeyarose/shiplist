"""Tests for the landing page.  Run:  python3 -m unittest discover -s tests"""
import base64
import hashlib
import json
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

    def test_the_words_match_the_readme(self):
        for line in ("Everything to sort out before real users arrive.",
                     "For anyone about to launch an app, whether you vibe coded it or wrote it by hand."):
            self.assertIn(line, self.page)
            self.assertIn(line, self.readme)

    def test_nothing_is_loaded_from_anywhere(self):
        self.assertEqual(re.findall(r"<script[^>]+src=|<link[^>]+href=\"https?:|@import|url\(\s*['\"]?https?:", self.page), [])

    def test_the_wave_has_25_dots(self):
        self.assertIn("const DOTS = 25", self.page)

    def test_motion_stops_for_people_who_ask_for_less(self):
        self.assertIn("prefers-reduced-motion: reduce", self.page)

    def test_it_stays_light(self):
        self.assertLess(len(self.page.encode("utf-8")), 20000)

    def test_security_headers_allow_exactly_this_script_and_style(self):
        config = json.loads((ROOT / "site" / "vercel.json").read_text(encoding="utf-8"))
        headers = {h["key"]: h["value"] for h in config["headers"][0]["headers"]}
        policy = headers["Content-Security-Policy"]
        self.assertIn("default-src 'none'", policy)
        self.assertIn("frame-ancestors 'none'", policy)
        self.assertNotIn("unsafe", policy)
        for tag in ("script", "style"):
            allowed = re.search(r"%s-src ([^;]+)" % tag, policy).group(1).split()
            bodies = re.findall(r"<%s>(.*?)</%s>" % (tag, tag), self.page, re.S)
            hashes = ["'sha256-%s'" % base64.b64encode(hashlib.sha256(b.encode("utf-8")).digest()).decode() for b in bodies]
            self.assertEqual(allowed, hashes)
        self.assertIn("img-src 'self'", policy)
        self.assertEqual(headers["X-Content-Type-Options"], "nosniff")

    def test_the_old_parking_address_goes_home(self):
        # the domain's parking page sent visitors to /lander, and browsers remember it
        config = json.loads((ROOT / "site" / "vercel.json").read_text(encoding="utf-8"))
        self.assertIn({"source": "/lander", "destination": "/", "permanent": False},
                      config.get("redirects", []))

    def test_the_button_opens_a_new_tab_and_says_so(self):
        link = re.search(r"<a [^>]*>.*?</a>", self.page, re.S).group(0)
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
            self.assertIn('href="%s"' % href, self.page)
        site = ROOT / "site"
        self.assertEqual((site / "favicon.ico").read_bytes()[:4], b"\x00\x00\x01\x00")
        self.assertEqual((site / "apple-touch-icon.png").read_bytes()[:8], b"\x89PNG\r\n\x1a\n")
        self.assertTrue((site / "icon.svg").is_file())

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
        self.assertIn('tabindex="0"', self.page)
        self.assertIn('"ArrowRight"', self.page)
        self.assertIn('"wheel"', self.page)
        self.assertNotIn("innerHTML", self.page)

    def test_going_back_to_light_plays_the_circle_in_reverse(self):
        self.assertIn(".closing::view-transition-old(root){z-index:1}", self.page)
        self.assertIn('"::view-transition-old(root)" : "::view-transition-new(root)"', self.page)

    def test_an_interrupted_switch_leaves_the_newer_one_alone(self):
        self.assertIn('if (latest === transition) root.classList.remove("closing");', self.page)


if __name__ == "__main__":
    unittest.main()
