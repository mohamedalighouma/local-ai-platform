"""Validate release evidence, historical source seals and the documentation index offline."""
import csv
import hashlib
import json
from pathlib import Path
import re
import subprocess
import unittest
from xml.etree import ElementTree

ROOT = Path(__file__).resolve().parents[1]
DOC = ROOT / "docs"
MEDIA = DOC / "multilingual-production"


def records(name):
    with (MEDIA / name).open(encoding="utf-8", newline="") as stream:
        return list(csv.DictReader(stream))


class Archive(unittest.TestCase):
    def test_engines(self):
        locks = list(ROOT.glob("versions/v4*/engine*.json"))
        self.assertEqual(len(locks), 5)
        for lock in locks:
            for name, digest in json.loads(lock.read_bytes()).items():
                file = (lock.parent / name).resolve()
                self.assertTrue(file.is_relative_to(lock.parent))
                self.assertEqual(hashlib.sha256(file.read_bytes()).hexdigest(), digest, file)

    def test_media(self):
        rows = records("media.csv")
        self.assertEqual(len(rows), 869)
        self.assertEqual(sum(int(x["count"]) for x in records("scope.csv")), 2876)
        self.assertEqual(sum(r["prior_hash"] == "match" for r in rows), 842)
        seen = {}
        for r in rows:
            h = r["sha256"]
            self.assertRegex(h, r"^[a-f0-9]{64}$")
            self.assertIn(r["prior_hash"], {"match", "new"})
            self.assertEqual(r["same_bytes_as"], seen.get(h, ""))
            seen.setdefault(h, r["project"] + "/" + r["artifact"])
        self.assertEqual(len(seen), 864)
        season = [r for r in rows if r["role"].startswith("season ")]
        self.assertEqual(len(season), 30)
        for lang in ("eng", "ara"):
            self.assertEqual(sum(float(r["seconds"]) == 1800 and
                                 f"a:aac:{lang},s:mov_text:{lang}" in r["streams"]
                                 for r in season), 15)

    def test_batch(self):
        expected = {f"M{i:04}-{lang}" for i in range(1,201) for lang in ("EN","FR")}
        caps = records("captions.csv")
        self.assertCountEqual([c["track"] for c in caps], expected)
        for c in caps:
            self.assertTrue(0 <= int(c["first_ms"]) < int(c["last_ms"]) <= 300000)
            self.assertGreater(int(c["cues"]), 0)
        batch = [r for r in records("media.csv") if r["role"] == "batch release"]
        for layout in ("YouTube", "Reels-TikTok"):
            files = [r for r in batch if Path(r["artifact"]).parent.name == layout]
            self.assertCountEqual([Path(r["artifact"]).stem for r in files], expected)
            for r in files:
                lang = "fra" if r["artifact"].endswith("-FR.mp4") else "eng"
                self.assertIn("a:aac:" + lang, r["streams"])
                self.assertEqual(float(r["seconds"]), 300)
                self.assertEqual(r["prior_hash"], "match")

    def test_docs(self):
        for file in [ROOT/"README.md", ROOT/"CHANGELOG.md", *DOC.rglob("*.md"),
                     *ROOT.glob("versions/*/README.md"), ROOT/"automation/README.md",
                     ROOT/"publishing/README.md"]:
            text = file.read_text(encoding="utf-8")
            self.assertTrue(text.startswith("# "), file)
            self.assertEqual(text.count("~~~") % 2, 0)
            for dest in re.findall(r"\]\(([^)]+)\)", text):
                if not dest.startswith(("https://", "http://", "#")):
                    path = (file.parent / dest.split("#")[0]).resolve()
                    self.assertTrue(path.is_relative_to(ROOT) and path.exists(), path)
        images = list((DOC/"infographics").glob("*.svg"))
        self.assertEqual(len(images), 9)
        for image in images:
            svg = ElementTree.parse(image).getroot()
            self.assertIsNotNone(svg.find("{*}title"))

    def test_no_live_workflows(self):
        flows = [f for p in ROOT.glob("automation/linkedin/flows/*.json")
                 for f in json.loads(p.read_bytes())]
        self.assertEqual(len(flows), 23)
        for f in flows:
            self.assertIs(f["active"], False)
            for n in f["nodes"]:
                self.assertNotIn("credentials", n)
        tracked = subprocess.check_output(["git", "ls-files", "-z"], cwd=ROOT).decode()
        for name in tracked.split("\0"):
            self.assertNotRegex(name, r"(?i)(^|/)(\.env|token\.json|client_secret\.json)$|\.(mp4|wav|mp3|sqlite3?|db|log|onnx|gguf|pem|key|zip)$")


if __name__ == "__main__":
    unittest.main()
