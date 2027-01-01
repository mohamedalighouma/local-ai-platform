"""Offline fixtures only. No listener, network socket, runtime or model."""
import contextlib
import csv
import io
import json
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

import benchmark as b


class SorterTest(unittest.TestCase):
    def setUp(self):
        patches = [patch.object(b.http.client, "HTTPConnection"),
                   contextlib.redirect_stdout(io.StringIO()),
                   contextlib.redirect_stderr(io.StringIO())]
        for ctx in patches:
            ctx.__enter__()
            self.addCleanup(ctx.__exit__, None, None, None)
        self.http = b.http.client.HTTPConnection

    def test_structured(self):
        for text,reason,passes in [('"ROUTE NOW"', 'stop',1),('"HOLD"', 'stop',0),
                                   ('"ROUTE NOW"', 'length',0),('ROUTE NOW','stop',0),
                                   ('{"action":"ROUTE NOW"}','stop',0)]:
            data=json.dumps(dict(model='minnow',message=dict(content=text),done=True,done_reason=reason)).encode()
            row=b.parse(io.BytesIO(data),'ollama',b.time.perf_counter(),structured=True)
            self.assertEqual(row['exact'],passes)
        self.http.assert_not_called()

    def test_story(self):
        with tempfile.TemporaryDirectory() as folder:
            out = Path(folder) / "story.csv"
            b.main(["--csv", str(out)])
            with out.open(encoding="utf-8", newline="") as f:
                rows = list(csv.DictReader(f))
            self.assertEqual([r["load"] for r in rows], ["cold"] + ["warm"]*9)
            for row in rows:
                self.assertEqual(row["first_text_s"], "")
                for field in ("exact", "elapsed_s"):
                    row[field] = int(row[field])
            self.assertEqual(b.summary(rows), "First 12.000 s | Total 30.000 s | "
                             "Mean 3.000 s | Median 2.000 s | Exact 10/10")
            with self.assertRaises(SystemExit):
                b.main(["--csv", str(out)])
        self.http.assert_not_called()

    def parse(self, runtime, content):
        with patch.object(b.time, "perf_counter", side_effect=[.5, 1, 1.5, 2, 2.5]):
            return b.parse(io.BytesIO(content), runtime, 0)

    def test_ollama(self):
        data = (b'{"model":"minnow","message":{"content":"ROUTE"},"done":false}\n'
                b'{"model":"minnow","message":{"content":" NOW"},"done":true}\n')
        row = self.parse("ollama", data)
        self.assertEqual((row["first_text_s"], row["elapsed_s"], row["exact"]), (.5, 1, 1))
        for wrong in (b" NOW.", b" NOW or HOLD", b" now"):
            self.assertEqual(self.parse("ollama", data.replace(b" NOW", wrong))["exact"], 0)

    def test_vllm(self):
        data = (b'data: {"model":"minnow","choices":[{"delta":{"role":"assistant"}}]}\n\n'
                b'data: {"choices":[{"delta":{"content":"ROUTE NOW"},"finish_reason":"stop"}]}\n'
                b'data: [DONE]\n')
        self.assertEqual(self.parse("vllm", data)["first_text_s"], 1.5)
        self.assertEqual(self.parse("vllm", data)["exact"], 1)
        self.assertEqual(self.parse("vllm", data.replace(b"stop", b"length"))["exact"], 0)
        with self.assertRaises(ValueError):
            self.parse("vllm", data.split(b"data: [DONE]")[0])

    def test_limits_and_tools(self):
        for chunk in [b"{}", b"x"*65537, b'{"error":"unavailable"}',
                      b'{"model":"local","message":{"tool_calls":[{}]},"done":true}']:
            with self.assertRaises((ValueError, KeyError)):
                self.parse("ollama", chunk)
        with patch.object(b.time, "perf_counter", return_value=61):
            with self.assertRaises(TimeoutError):
                b.parse(io.BytesIO(b"{}"), "ollama", 0)

    def test_fixed_requests(self):
        for runtime, (port, path) in b.ENDPOINT.items():
            body = b.payload(runtime, "minnow", 2048)
            data = json.loads(body)
            self.assertNotIn("tools", data)
            self.assertEqual(data["messages"], [dict(role="user", content=b.PROMPT)])
            limit = data["options"]["num_predict"] if runtime == "ollama" else data["max_completion_tokens"]
            self.assertEqual(limit, 16)
            self.http.return_value.getresponse.return_value.__enter__.return_value.status = 302
            with self.assertRaisesRegex(ValueError, "302"):
                b.request(runtime, body)
            self.http.assert_called_once_with("127.0.0.1", port, timeout=60)
            self.http.return_value.request.assert_called_once_with(
                "POST", path, body, {"Content-Type": "application/json"})
            self.http.reset_mock()

    def test_manual_observations(self):
        fixture = dict(reported_model="minnow", first_text_s=.3, elapsed_s=1, exact=1, finish="stop")
        with tempfile.TemporaryDirectory() as folder, patch.object(b, "request", return_value=fixture) as mock:
            out = Path(folder) / "trial.csv"
            with patch("builtins.input", side_effect=["800", "1000"]):
                b.main(["--runtime", "vllm", "--model", "minnow", "--memory", "ram", "--csv", str(out)])
            self.assertEqual(mock.call_count, 10)
            self.assertTrue(all(call == mock.call_args for call in mock.call_args_list))
            with out.open(encoding="utf-8") as f:
                rows = list(csv.DictReader(f))
            self.assertTrue(all(r["load"] == "unverified" and r["peak_mib"] == "1000"
                                and r["context_tokens"] == "" for r in rows))
        self.http.assert_not_called()


if __name__ == "__main__":
    unittest.main()
