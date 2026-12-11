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
        self.assertLess(len(self.page.encode("utf-8")), 10000)

    def test_security_headers_allow_exactly_this_script_and_style(self):
        config = json.loads((ROOT / "site" / "vercel.json").read_text(encoding="utf-8"))
        headers = {h["key"]: h["value"] for h in config["headers"][0]["headers"]}
        policy = headers["Content-Security-Policy"]
        self.assertIn("default-src 'none'", policy)
        self.assertIn("frame-ancestors 'none'", policy)
        self.assertNotIn("unsafe", policy)
        for tag in ("script", "style"):
            body = re.search(r"<%s>(.*?)</%s>" % (tag, tag), self.page, re.S).group(1)
            digest = base64.b64encode(hashlib.sha256(body.encode("utf-8")).digest()).decode()
            self.assertIn("%s-src 'sha256-%s'" % (tag, digest), policy)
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


if __name__ == "__main__":
    unittest.main()
