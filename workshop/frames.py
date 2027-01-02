"""Render a silent excerpt with a synthetic cue sheet in the archive test image."""
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path.cwd()))
version = sys.argv[1]


def read(name):
    return json.loads(Path(name).read_text(encoding="utf-8-sig"))


j = 0
if version == "v4":
    case = read("case.json")
    config, rows = case["course"], case["scenes"]
elif version.startswith("v4."):
    from project import prepare
    config, rows, proof = prepare("01")
    if version == "v4.7":
        j = 74
else:
    config, rows = read("course.json"), read("lesson.json")

span = config["duration"] / len(rows)
times = [dict(begin=n*span, end=(n+1)*span, en=[], fr=[]) for n in range(len(rows))]
if version == "v5.0":
    import evidence
    from picture import Shot
    scene = Shot(1, rows[0], times[0], config, evidence.collect())
else:
    if version == "v3":
        from animate import Scene
    else:
        from motifs import MotionScene as Scene
    scene = Scene(j, config, rows, times)

print(version, rows[j]["title"], flush=True)
for i in range(int(sys.argv[2])):
    image = scene.frame(i / 12).convert("RGB")
    image.resize((1280, 720)).save(f"/frames/{i:04}.jpg", quality=94)
