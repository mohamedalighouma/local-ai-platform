"""Small regression and adversarial tests. No network or third party packages."""
from copy import deepcopy
import unittest
from unittest.mock import patch

import runbook as rb


class ManualTests(unittest.TestCase):
    def setUp(self):
        self.pages = rb.load("pages.json")
        self.cases = rb.load("cases.json")
        self.case = self.cases[1]

    def test_decisions(self):
        rows = rb.compare(self.cases, self.pages, rb.load("expected.json"))
        self.assertEqual([r["keywords"] for r in rows], [1, 1, 1, 1, 1])
        self.assertEqual([r["scoped"] for r in rows], [1, 2, 3, None, None])
        self.assertTrue(all(r["scoped"] == r["expected"] for r in rows))

    def test_authentic_wrong_scope(self):
        best = rb.rank(self.pages, self.case)[0]
        self.assertTrue(rb.matches(best, self.pages))
        self.assertFalse(rb.scoped(best, self.pages, self.case))
        self.assertEqual(len(best["hits"]), 7)

    def test_mutated_or_wrong_page(self):
        pool = rb.rank(self.pages, self.case)
        for altered in [dict(pool[1], page=1), dict(pool[1], quote="Just wait."),
                        dict(pool[1], quote=pool[1]["quote"].split(".")[0]+".")]:
            self.assertFalse(rb.matches(altered, self.pages))
            self.assertIsNone(rb.pick([altered], self.pages, self.case, True))

    def test_missing_context(self):
        for mode in [None, "unknown", "random"]:
            case = dict(self.case, mode=mode)
            self.assertIsNone(rb.pick(rb.rank(self.pages, case), self.pages, case, True))

    def test_context_without_evidence(self):
        case = self.cases[3]
        self.assertIsNone(rb.pick(rb.rank(self.pages, case), self.pages, case, True))

    def test_double_match_gets_held(self):
        evidence = self.pages + [dict(self.pages[1], page=4)]
        self.assertIsNone(rb.pick(rb.rank(evidence, self.case), evidence, self.case, True))

    def test_page_integrity(self):
        for bad in [dict(self.pages[0], page=2), dict(self.pages[0], passage=" ")]:
            with self.assertRaises(ValueError):
                rb.rank([bad, self.pages[1]], self.case)

    def test_order_does_not_change_results(self):
        expected = rb.load("expected.json")
        self.assertEqual(rb.compare(self.cases, self.pages, expected),
                         rb.compare(self.cases, self.pages[::-1], expected))

    def test_scoring_independent(self):
        expected = rb.load("expected.json")
        expected["B"] = 1
        with patch.object(rb, "load", side_effect=AssertionError("unexpected file access")):
            row = rb.compare(self.cases, self.pages, expected)[1]
        self.assertEqual(row["scoped"], 2)
        self.assertEqual(row["expected"], 1)

    def test_incomplete_labels(self):
        with self.assertRaises(ValueError):
            rb.compare(self.cases, self.pages, {})

    def test_wrong_tags_are_a_known_limit(self):
        pages = deepcopy(self.pages)
        pages[0]["mode"], pages[1]["mode"] = "env", "volume"
        # This failure on wrongly annotated pages is intentionally exposed in the lesson.
        bad = rb.pick(rb.rank(pages, self.case), pages, self.case, True)
        self.assertEqual(bad["page"], 1)
        self.assertNotEqual(bad["page"], rb.load("expected.json")["B"])


if __name__ == "__main__":
    unittest.main()
