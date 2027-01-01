"""Offline behavior checks for the local routing lesson."""
from contextlib import redirect_stdout
import io
import json
from pathlib import Path
import socket
import tempfile
import unittest
from unittest.mock import patch

import demo


class LocalTraffic(unittest.TestCase):
    def test_real_requests_and_repeat(self):
        with patch.object(socket, "getfqdn", side_effect=AssertionError("reverse DNS")):
            proof = demo.run()
            self.assertEqual(proof, demo.run())
        self.assertEqual(proof["lines"], [
            "APP 127.0.0.1:8080", "80 -> 8081  REFUSED",
            "80 -> 8080  HTTP 200  coral", "NO LISTENER EVIDENCE  HOLD"
        ])
        self.assertEqual(proof["served_paths"], ["/color"])
        self.assertEqual([x["attempted"] for x in proof["cases"]], [True, True, False])

    def test_missing_evidence(self):
        with patch.object(demo, "_get", side_effect=AssertionError("unexpected call")):
            self.assertEqual(demo.observe(8080, None)["result"], "HOLD")
            self.assertEqual(demo.observe(8081, None)["result"], "HOLD")

    def test_unsuitable_inputs(self):
        with patch.object(demo.http.client, "HTTPConnection", side_effect=AssertionError("unexpected call")):
            for n in ("8080", 8080.0, False, 0, 9000, {}, -1):
                with self.assertRaises(ValueError):
                    demo.observe(n, 8080)
                with self.assertRaises(ValueError):
                    demo.observe(8080, n)
                with self.assertRaises(ValueError):
                    demo._get(n)

    def test_occupied_port_stops_before_request(self):
        for port in (8080, 8081):
            with socket.socket() as busy:
                busy.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
                busy.bind(("127.0.0.1", port))
                busy.listen()
                with patch.object(demo, "_get", side_effect=AssertionError("unexpected call")):
                    with self.assertRaises(OSError):
                        demo.run()

    def test_timeout_does_not_count_as_refusal(self):
        with patch.object(demo.http.client.HTTPConnection, "connect", side_effect=TimeoutError):
            with self.assertRaises(TimeoutError):
                demo.run()

    def test_wrong_payload_is_rejected(self):
        with patch.object(demo.http.client.HTTPResponse, "read", return_value=b"blue"):
            with self.assertRaisesRegex(RuntimeError, "Unexpected local response"):
                demo.run()

    def test_cli_matches_run(self):
        buf = io.StringIO()
        with patch.object(demo.sys, "argv", ["demo.py", "--json"]), redirect_stdout(buf):
            demo.main()
        self.assertEqual(json.loads(buf.getvalue()), demo.run())


class LabFiles(unittest.TestCase):
    def test_write_only(self):
        with tempfile.TemporaryDirectory() as work, patch.object(socket, "socket", side_effect=AssertionError("network")):
            folder = Path(work) / "test"
            ns = demo.manifests(folder)
            self.assertRegex(ns, r"^studio-port-[a-f0-9]{12}$")
            with self.assertRaises(FileExistsError):
                demo.manifests(folder)
            files = sorted(folder.iterdir())
            self.assertEqual(len(files), 5)
            created, app, wrong, client, fixed = [json.loads(p.read_text()) for p in files]
            self.assertEqual(created["metadata"]["name"], ns)
            for record in (app, client, wrong, fixed):
                self.assertEqual(record["metadata"]["namespace"], ns)
            for record in (app, client):
                spec = record["spec"]
                self.assertFalse(spec["automountServiceAccountToken"])
                self.assertEqual(spec["restartPolicy"], "Never")
                self.assertEqual(spec["activeDeadlineSeconds"], 600)
                c = spec["containers"][0]
                self.assertEqual(c["imagePullPolicy"], "Never")
                self.assertFalse(c["securityContext"]["allowPrivilegeEscalation"])
                compile(c["command"][-1], "<inline>", "exec")
            self.assertEqual(app["metadata"]["labels"], wrong["spec"]["selector"])
            self.assertNotEqual(client["metadata"]["labels"], wrong["spec"]["selector"])
            self.assertEqual(wrong["spec"]["type"], "ClusterIP")
            endpoint = app["spec"]["containers"][0]["readinessProbe"]["httpGet"]
            self.assertEqual(endpoint, {"port": 8080, "path": "/color"})
            mapping = wrong["spec"]["ports"][0]
            self.assertEqual((mapping["port"], mapping["targetPort"]), (80, 8081))
            mapping["targetPort"] = 8080
            self.assertEqual(wrong, fixed)


if __name__ == "__main__":
    unittest.main()
