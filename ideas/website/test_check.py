"""Tries to trick check.py:  python3 ideas/website/test_check.py"""
import shutil
import tempfile
import unittest
from pathlib import Path

import check

HERE = Path(__file__).resolve().parent
TRICKS = [
    '<script>steal()</script>',
    '<a href="https://evil.example" href="https://pivx.org">two links</a>',
    '<meta http-equiv="refresh" content="0;url=https://evil.example">',
    '<a href="https://github.com/evil/PIVX/releases/latest">somebody else\'s GitHub</a>',
    '<a href="https://github.com/PIVX-Project/../evil/x">a way out</a>',
    '<a href="https://t.me/PIVX_support">a fake support group</a>',
    '<a href="https://pivx.org.evil.example">looks like PIVX</a>',
    '<a href="https://pivx.org%sevil.example">looks like PIVX too</a>' % chr(64),
    '<a href="http://pivx.org">not safe on the way</a>',
    '<a href="javascript:steal()">a script in a link</a>',
    '<a href="//evil.example">half an address</a>',
    '<p onclick="steal()">a script on a click</p>',
    '<p style="background:url(https://evil.example)">a hidden picture</p>',
    '<img src="https://evil.example/tracker.png">',
    '<form action="https://evil.example"><input name="words"></form>',
    '<base href="https://evil.example">',
    '<style>@import "https://evil.example";</style>',
    '<a href="missing.html">a page that isn\'t there</a>',
]


class CheckTest(unittest.TestCase):
    def setUp(self):
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.site = Path(folder.name, "site")
        self.site.mkdir()
        for f in [*HERE.glob("*.html"), HERE / "style.css"]:
            shutil.copy(f, self.site)

    def test_the_real_pages_are_fine(self):
        self.assertEqual(check.look(self.site)[0], [])

    def test_every_trick_is_refused(self):
        page = self.site / "help.html"
        clean = page.read_text(encoding="utf-8")
        for trick in TRICKS:
            page.write_text(clean.replace("</main>", trick + "</main>"), encoding="utf-8")
            self.assertTrue(check.look(self.site)[0], trick)

    def test_other_files_and_styles_are_refused(self):
        (self.site / "picture.svg").write_text("<svg onload='steal()'/>")
        self.assertTrue(check.look(self.site)[0])
        (self.site / "picture.svg").unlink()
        with open(self.site / "style.css", "a") as f:
            f.write("body { background: u\\72l(https://evil.example) }")
        self.assertTrue(check.look(self.site)[0])


if __name__ == "__main__":
    unittest.main()
