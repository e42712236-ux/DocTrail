import unittest
from pathlib import Path
from tempfile import TemporaryDirectory
from doctrail import scan


class Checks(unittest.TestCase):
    def check(self, text):
        with TemporaryDirectory() as folder:
            root = Path(folder)
            (root / "Home.md").write_text(text, encoding="utf8")
            (root / "My Page.md").write_text("# Тест\n# Тест", encoding="utf8")
            return scan(root)

    def test_duplicates(self):
        self.assertFalse(self.check("[x](My%20Page.md#тест-1)")["issues"])

    def test_case(self):
        self.assertEqual(self.check("[x](home.md)")["issues"][0]["hint"], "Home.md")

    def test_missing_image(self):
        row = self.check("Text\n![logo](logo.png)")["issues"][0]
        self.assertEqual((row["line"], row["code"]), (2, "missing"))

    def test_skip(self):
        self.assertEqual(self.check("~~~\n[x](bad)\n~~~\n[x](https://example.org)")["links"], 0)

    def test_escape(self):
        self.assertEqual(self.check("[x](%2e%2e/file)")["issues"][0]["code"], "outside")

    def test_anchor(self):
        self.assertEqual(self.check("# Intro\n[x](#intr)")["issues"][0]["hint"], "intro")

    def test_reference(self):
        self.assertEqual(self.check("[x][id]\n\n[id]: missing")["links"], 1)

    def test_table(self):
        self.assertEqual(self.check("| Title |\n| --- |\n| [a](/Home.md) |")["links"], 1)
