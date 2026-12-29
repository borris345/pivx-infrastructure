"""Tests check-budget.py with made-up blocks:  python3 server-scripts/tests/test_check_budget.py"""
import importlib.util
import unittest
from pathlib import Path

spec = importlib.util.spec_from_file_location("check_budget", Path(__file__).resolve().parents[1] / "check-budget.py")
check = importlib.util.module_from_spec(spec)
spec.loader.exec_module(check)
OPEN = 5742720  # submissions for block 5,745,600


def budget(votes, start=5745600):
    return {f"main ({votes})": {"BlockStart": start, "VoteCount": votes}}


class BudgetTest(unittest.TestCase):
    def test_quiet_until_four_hours_after_it_opens(self):
        for height in (5732986, OPEN, OPEN + 239):
            self.assertEqual(check.problem(height, {}, 3339), "")
        self.assertIn("block 5,745,600: nobody", check.problem(OPEN + 240, {}, 3339))

    def test_it_needs_enough_votes(self):
        self.assertIn("166 votes and needs more than 166", check.problem(OPEN + 300, budget(166), 3339))
        self.assertEqual(check.problem(OPEN + 300, budget(167), 3339), "")
        self.assertEqual(check.problem(OPEN + 300, {**budget(3), **budget(2000)}, 3339), "")

    def test_last_months_budget_does_not_count(self):
        self.assertIn("nobody", check.problem(OPEN + 300, budget(2000, 5702400), 3339))

    def test_quiet_again_after_the_payout(self):
        self.assertEqual(check.problem(5745600, {}, 3339), "")


if __name__ == "__main__":
    unittest.main()
