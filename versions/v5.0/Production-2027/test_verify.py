"""Exercise the actual selector, proposal validation and command-line interface."""
import json
from pathlib import Path
import subprocess
import sys
import unittest

import verify as v


class ReleaseTests(unittest.TestCase):
    def test_scenarios_and_reasons(self):
        expected = {
            "wrong": "run", "approved": "ok", "reverse": "ok", "first": "run",
            "duplicate": "duplicate", "missing": "missing", "bad-type": "type",
            "extra": "fields", "other-file": "file", "stale": "stale",
            "invalid": "syntax", "tie": "ok",
        }
        self.assertEqual(len(v.CASES), 12)
        self.assertEqual(set(v.CASES), set(expected))
        for case, reason in expected.items():
            with self.subTest(case=case):
                self.assertEqual(v.check(*v.scenario(case)), reason)

    def test_both_orders(self):
        rows, yes, label = v.scenario("approved")
        _, no, _ = v.scenario("wrong")
        for order in (rows, rows[::-1]):
            self.assertEqual(v.baseline(order), ("ok", (42, "release.zip")))
            self.assertEqual(v.check(order, yes, label), "ok")
            self.assertEqual(v.check(order, no, label), "run")
        self.assertEqual(v.check(*v.scenario("first")), "run")
        self.assertEqual(v.check(*v.scenario("reverse")), "ok")

    def test_exact_reply_types(self):
        rows, _, label = v.scenario("approved")
        for bad in (True, False, "42", 42.0, None, [], {}):
            text = json.dumps({"run_id": bad, "file": "release.zip"})
            self.assertEqual(v.check(rows, text, label), "type")
        for bad in ("", True, 42, None, [], {}):
            text = json.dumps({"run_id": 42, "file": bad})
            self.assertEqual(v.check(rows, text, label), "name")
        for text in ("{}", "null", "[]", '{"run_id":42}'):
            self.assertEqual(v.check(rows, text, label), "fields")
        repeated = '{"run_id":41,"run_id":42,"file":"release.zip"}'
        self.assertEqual(v.check(rows, repeated, label), "syntax")

    def test_counting_and_inventory(self):
        rows, text, label = v.scenario("approved")
        self.assertEqual(v.check([], text, label), "missing")
        self.assertEqual(v.check(rows + [rows[1]], text, label), "duplicate")
        self.assertEqual(v.check(rows + [rows[0]], text, label), "ok")
        self.assertEqual(v.check(rows + [dict(rows[1], run_id=43)], text, label), "ok")
        self.assertEqual(v.check(rows + [{}], text, label), "inventory")
        self.assertEqual(v.check([dict(rows[1], run_id=42.0)], text, label), "inventory")

    def test_snapshot_and_equal_times(self):
        rows, text, label = v.scenario("tie")
        self.assertEqual(rows[0]["finished"], rows[1]["finished"])
        for order in (rows, rows[::-1]):
            self.assertEqual(v.check(order, text, label), "ok")
            for old in (None, "", "A"):
                self.assertEqual(v.check(order, text, old), "stale")
        self.assertEqual(v.scenario("approved")[1], v.scenario("stale")[1])

    def test_cli_both_languages(self):
        for case in v.CASES:
            for fr in (False, True):
                with self.subTest(case=case, fr=fr):
                    code, line = v.report(case, fr)
                    self.assertEqual(code, int(case not in {"approved", "reverse", "tie"}))
                    self.assertLessEqual(len(line), 67)
                    self.assertEqual(len(line.splitlines()), 1)
                    cmd = [sys.executable, "-B", "-X", "utf8", str(Path(v.__file__)), case]
                    p = subprocess.run(cmd + (["--fr"] if fr else []),
                                       capture_output=True, encoding="utf-8")
                    self.assertEqual(p.returncode, code)
                    self.assertEqual(p.stdout, line + "\n")
                    self.assertEqual(p.stderr, "")


if __name__ == "__main__":
    unittest.main()
