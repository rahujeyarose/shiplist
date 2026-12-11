"""Tests for the logo files.  Run:  python3 -m unittest discover -s tests"""
import pathlib
import unittest
import xml.etree.ElementTree as ET

BRAND = pathlib.Path(__file__).resolve().parent.parent / "brand"
SVG = "{http://www.w3.org/2000/svg}"
NAMES = ("mark", "mark-dark", "wordmark", "wordmark-dark", "logo", "logo-dark", "icon-small")


class Logo(unittest.TestCase):
    def test_every_file_exists_as_svg_and_png(self):
        for name in NAMES:
            self.assertTrue((BRAND / ("shiplist-%s.svg" % name)).is_file(), name)
            png = (BRAND / ("shiplist-%s.png" % name)).read_bytes()
            self.assertEqual(png[:8], b"\x89PNG\r\n\x1a\n", name)

    def test_lettering_is_shapes_so_it_looks_the_same_everywhere(self):
        for name in NAMES:
            root = ET.parse(BRAND / ("shiplist-%s.svg" % name)).getroot()
            self.assertEqual(root.findall(".//%stext" % SVG), [], name)

    def test_the_mark_has_three_dots_and_the_small_icon_has_none(self):
        count = lambda name: len(ET.parse(BRAND / ("shiplist-%s.svg" % name)).getroot().findall(".//%scircle" % SVG))
        self.assertEqual(count("mark"), 3)
        self.assertEqual(count("logo"), 3)
        self.assertEqual(count("icon-small"), 0)


if __name__ == "__main__":
    unittest.main()
