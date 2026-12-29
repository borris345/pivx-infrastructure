"""Tests explained.py:  python3 .github/tests/test_explained.py"""
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
import explained  # noqa: E402

GOOD = "\n".join(f"## {p}\nA plain sentence about it.\n" for p in explained.PARTS)


class ExplainedTest(unittest.TestCase):
    def test_a_full_explanation_passes(self):
        self.assertEqual(explained.missing(GOOD), [])
        self.assertEqual(explained.missing(GOOD.replace("'", "\u2019").replace("\n", "\r\n").replace("## Drawbacks", "### Drawbacks:")), [])

    def test_a_missing_or_empty_part_is_noticed(self):
        for part in explained.PARTS:
            self.assertEqual(explained.missing(GOOD.replace(f"## {part}\nA plain sentence about it.", "")), [part])
            self.assertEqual(explained.missing(GOOD.replace(f"## {part}\nA plain sentence about it.", f"## {part}\n<!-- write it here -->")), [part])

    def test_nothing_and_the_empty_form_are_refused(self):
        form = (ROOT / "pull_request_template.md").read_text(encoding="utf-8")
        for text in (None, "", "Fixed it.", form):
            self.assertEqual(explained.missing(text), list(explained.PARTS))


if __name__ == "__main__":
    unittest.main()
