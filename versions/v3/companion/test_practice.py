"""Offline checks for the two companion exercises."""
import unittest
from build4 import summary
from ticket14 import run
from worksheet4 import replay, check_topic


class WorkshopChecks(unittest.TestCase):
    def test_label_example(self):
        self.assertEqual(replay(), [4, 5])
        self.assertEqual(check_topic("fresh-file", "coral", "coral", True), "CONSISTENT")
        self.assertEqual(check_topic("stale-file", "coral", "coral", True), "REVIEW")
        self.assertEqual(check_topic("fresh-file", "coral", "coral", False), "REVIEW")

    def test_build_4(self):
        rows = [dict(target=a, result=b) for a, b in
                [(2, 2), (None, None), (2, 4), (None, 4), (8, None), (1, 1)]]
        self.assertEqual(summary(rows, "result"),
                         dict(correct=2, correct_hold=1, wrong_page=2, missed=1))
        self.assertEqual(sum(summary([], "result").values()), 0)

    def test_another_source(self):
        reply = run("theme-preview")
        self.assertIsNone(reply["result"])
        self.assertEqual(reply["routes"], [])

    def test_original_source(self):
        reply = run("theme")
        self.assertEqual(reply["scope"], "env")
        self.assertEqual(reply["result"]["page"], 2)


if __name__ == "__main__":
    unittest.main()
