"""Tests for backup.py: what happens when GitHub has a problem with a long list."""
import sys
import unittest
from pathlib import Path
from subprocess import CompletedProcess
from unittest import mock

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import backup

BUSY = CompletedProcess([], 1, "", "gh: Server Error (HTTP 502)")
GOOD = CompletedProcess([], 0, "[[1, 2], [3]]", "")


class Ask(unittest.TestCase):
    def ask(self, *answers):
        with mock.patch.object(backup, "run", side_effect=answers) as self.run_, mock.patch.object(backup.time, "sleep"):
            return backup.ask("repos/A/B/pulls/comments?per_page=100", True)

    def sizes(self):
        return [call.args[-1].split("=")[-1] for call in self.run_.call_args_list]

    def test_a_good_answer_is_used_straight_away(self):
        self.assertEqual(self.ask(GOOD), [1, 2, 3])
        self.assertEqual(self.sizes(), ["100"])

    def test_shorter_pages_when_github_gives_up(self):
        self.assertEqual(self.ask(BUSY, BUSY, GOOD), [1, 2, 3])
        self.assertEqual(self.sizes(), ["100", "50", "20"])

    def test_it_stops_after_the_shortest_pages(self):
        with self.assertRaisesRegex(LookupError, "502"):
            self.ask(BUSY, BUSY, BUSY)

    def test_other_problems_are_not_tried_again(self):
        with self.assertRaisesRegex(LookupError, "404"):
            self.ask(CompletedProcess([], 1, "", "gh: Not Found (HTTP 404)"))
        self.assertEqual(self.sizes(), ["100"])


if __name__ == "__main__":
    unittest.main()
