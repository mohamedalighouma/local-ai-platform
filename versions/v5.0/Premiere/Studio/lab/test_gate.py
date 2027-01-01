import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

import gate


class ReleaseGateTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.file = Path(self.temp.name) / "copy.json"

    def test_scenarios(self):
        expected = {
            "early": ("not-ready", False), "late": ("ok", True),
            "delayed": ("not-ready", False), "bad-checkout": ("checkout", True),
            "missing-probe": ("missing", False), "wrong-revision": ("revision", True),
            "wrong-backend": ("backend", True), "stale-probe": ("stale", False),
        }
        self.assertEqual(set(expected), set(gate.CASES))
        for case, result in expected.items():
            with self.subTest(case=case):
                self.assertEqual(gate.evaluate(case), result)

    def test_tampered_or_incomplete_late_frame(self):
        cases = [
            (["sample"], "run17-t05"),
            (["slice", "metadata", "namespace"], "prod"),
            (["slice", "metadata", "labels", "kubernetes.io/service-name"], "other"),
            (["slice", "endpoints"], []),
            (["slice", "endpoints", 0, "conditions"], {}),
            (["slice", "endpoints", 0, "conditions", "ready"], 1),
            (["slice", "endpoints", 0, "conditions", "ready"], None),
            (["slice", "endpoints", 0, "conditions", "terminating"], True),
            (["canary", "request", "cart"], "cart-18"),
            (["canary", "response", "status"], 503),
            (["canary", "response", "body", "currency"], "USD"),
            (["canary", "response", "body", "total_cents"], 1299.0),
            (["canary", "response"], {}),
        ]
        for keys, value in cases:
            with self.subTest(keys=keys, value=value):
                data = json.loads(gate.FIXTURE.read_text(encoding="utf-8"))
                target = data["late"]
                for key in keys[:-1]:
                    target = target[key]
                target[keys[-1]] = value
                self.file.write_text(json.dumps(data), encoding="utf-8")
                self.assertNotEqual(gate.evaluate("late", self.file)[0], "ok")

    def test_unreadable_evidence(self):
        self.assertEqual(gate.evaluate("late", self.file), ("invalid", False))
        for text in ("{", "null", '{"late":{}}'):
            self.file.write_text(text, encoding="utf-8")
            self.assertEqual(gate.evaluate("late", self.file), ("invalid", False))

    def test_cli_and_exit_codes(self):
        for case, lang, label, code in [
            ("late", "en", "PASS", 0), ("wrong-revision", "en", "HOLD", 1),
            ("late", "fr", "FEU VERT", 0), ("early", "fr", "BLOCAGE", 1),
        ]:
            with self.subTest(case=case, lang=lang):
                result = subprocess.run(
                    [sys.executable, "-B", str(gate.FIXTURE.with_name("gate.py")),
                     case, "--lang", lang], stdout=subprocess.PIPE, stderr=subprocess.PIPE)
                self.assertEqual(result.returncode, code, result.stderr)
                self.assertIn(label.encode(), result.stdout)


if __name__ == "__main__":
    unittest.main()
