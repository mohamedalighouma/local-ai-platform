"""One local build. Called by the Motion Studio CommonJS entry point or directly."""

import os

for name in [
    "OPENBLAS_NUM_THREADS",
    "MKL_NUM_THREADS",
    "NUMEXPR_NUM_THREADS",
    "OMP_NUM_THREADS",
    "VECLIB_MAXIMUM_THREADS",
]:
    os.environ[name] = "1"
import argparse
import datetime
import json
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

from mix import mux, render_audio
from verify import check

HERE = Path(__file__).resolve().parent


def main():
    parser = argparse.ArgumentParser(description="Motion Studio V6.0 | Signal Flight")
    parser.add_argument("--out", type=Path, help="Fresh directory, never overwritten")
    modes = parser.add_mutually_exclusive_group()
    modes.add_argument("--audio-only", action="store_true")
    modes.add_argument(
        "--picture",
        type=Path,
        help="Keep an existing 25-second picture stream, replace soundtrack and captions",
    )
    modes.add_argument(
        "--check", type=Path, help="Recheck an existing export without changing it"
    )
    args = parser.parse_args()
    if args.check:
        result = check(args.check, (args.check / "Signal-Flight-Opening.mp4").is_file())
        print(json.dumps(result, indent=2))
        return
    if not all(shutil.which(x) for x in ("ffmpeg", "ffprobe")):
        raise SystemExit("Install FFmpeg and ffprobe on PATH.")
    if args.picture and not args.picture.is_file():
        raise SystemExit("Picture missing")
    dest = (
        args.out or HERE / "exports" / datetime.datetime.now().strftime("%Y%m%d-%H%M%S")
    ).resolve()
    if dest.exists():
        raise SystemExit(
            "Select a new output directory. Existing exports are protected."
        )
    dest.parent.mkdir(parents=True, exist_ok=True)
    if shutil.disk_usage(dest.parent).free < 600 * 1024**2:
        raise SystemExit("Not enough working space")
    print(f"Building {dest}", flush=True)
    # Work in a sibling temporary directory. Only passed builds become visible to V6.
    with tempfile.TemporaryDirectory(dir=dest.parent, prefix=".flight-") as w:
        tmp = Path(w)
        folder = tmp / "release"
        folder.mkdir()
        render_audio(folder)
        if not args.audio_only:
            video = args.picture
            if not video:
                video = tmp / "picture.mp4"
                subprocess.run(
                    [
                        sys.executable,
                        "-u",
                        str(HERE / "visual" / "opening.py"),
                        "--out",
                        str(video),
                    ],
                    check=True,
                )
            mux(folder, video)
        stats = check(folder, not args.audio_only)
        (folder / "QC.json").write_text(json.dumps(stats, indent=2), encoding="utf-8")
        dest.mkdir(exist_ok=False)
        try:
            for f in folder.iterdir():
                if f.name != "QC.json":
                    f.rename(dest / f.name)
            (folder / "QC.json").rename(dest / "QC.json")
        except OSError:
            print("Interrupted export. Ignore builds without QC.json.", file=sys.stderr)
            raise
    print(f"PASS | {dest}", flush=True)


if __name__ == "__main__":
    main()
