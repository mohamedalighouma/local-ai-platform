from contextlib import redirect_stdout
from copy import deepcopy
from io import StringIO
import unittest
from unittest.mock import patch
import clinic as c
import drills


class Clinic(unittest.TestCase):
    def setUp(self):
        self.p = c.manual()
        self.w = c.read("workloads.json")
        self.t = c.read("tickets.json")
        self.a = c.read("answers.json")

    def test_reference(self):
        with redirect_stdout(StringIO()):
            self.assertTrue(drills.run(c))

    def test_all_tickets(self):
        with patch.object(c, "read", side_effect=AssertionError("unexpected file read")):
            rows = c.evaluate(self.t, self.w, self.p, self.a)
        self.assertEqual(len(rows), 12)
        self.assertEqual(c.summary(rows, "keywords"), dict(correct=5, correct_hold=0, wrong_page=7, missed=0))
        self.assertEqual(c.summary(rows, "checked"), dict(correct=8, correct_hold=4, wrong_page=0, missed=0))

    def test_ambiguous_routes(self):
        self.assertEqual(len(c.evidence(self.w["store-double"])), 2)
        self.assertIsNone(c.analyze(self.t[7], self.w, self.p)["result"])

    def test_operator_label_error_exposed(self):
        wrong = dict(self.t[1], topic="stale-file")
        self.assertEqual(c.analyze(wrong, self.w, self.p)["result"]["page"], 5)
        self.assertNotEqual(self.a["02"], 5)

    def test_volume_source(self):
        for key in ["store-unknown", "store-other"]:
            self.assertEqual(c.evidence(self.w[key]), [])

    def test_wrong_reference(self):
        s = self.w["store-env"]
        s["containers"][0]["env"][0]["valueFrom"]["configMapKeyRef"]["key"] = "SIZE"
        self.assertEqual(c.evidence(s), [])

    def test_subpath_expr_out_of_scope(self):
        s = self.w["store-folder"]
        s["containers"][0]["volumeMounts"][0]["subPathExpr"] = "test"
        self.assertEqual(c.evidence(s), [])

    def test_duplicate_volume_held(self):
        s = self.w["store-single"]
        s["volumes"] *= 2
        self.assertEqual(c.evidence(s), [])

    def test_reorder(self):
        self.w["store-helper"]["containers"].reverse()
        self.assertEqual(c.analyze(self.t[8], self.w, self.p[::-1])["result"]["page"], 1)

    def test_lost_page(self):
        self.assertIsNone(c.analyze(self.t[3], self.w, self.p[:6])["result"])

    def test_faults(self):
        for t in self.t:
            if self.a[t["id"]]:
                result = [ok for _,ok in c.faults(t, self.w, self.p)]
                self.assertEqual(result, [True,False,False,False,False,False])
            else:
                with self.assertRaises(ValueError):
                    list(c.faults(t, self.w, self.p))

    def test_duplicate_page_number(self):
        with self.assertRaises(ValueError):
            c.analyze(self.t[0], self.w, self.p+[deepcopy(self.p[4])])

    def test_missing_answer_key(self):
        with self.assertRaises(ValueError):
            c.evaluate(self.t, self.w, self.p, {})

    def test_labels_only_for_scoring(self):
        self.a["01"] = 1
        self.assertEqual(c.evaluate(self.t,self.w,self.p,self.a)[0]["checked"],2)


if __name__ == "__main__":
    unittest.main()
