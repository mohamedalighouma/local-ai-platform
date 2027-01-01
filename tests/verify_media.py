"""Read-only, sequential verification of the private files named in media.csv."""
import argparse
import csv
import hashlib
from pathlib import Path


def check(root, row):
    root = root.resolve(strict=True)
    file = (root / row["artifact"]).resolve()
    if not file.is_relative_to(root):
        raise ValueError("Artifact outside project")
    if not file.is_file():
        return "missing"
    if file.stat().st_size != int(row["bytes"]):
        return "size"
    with file.open("rb") as stream:
        return "match" if hashlib.file_digest(stream, "sha256").hexdigest() == row["sha256"] else "digest"


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("project", help="Exact project column from media.csv")
    parser.add_argument("directory", type=Path, help="Local root of this project")
    args = parser.parse_args()
    catalog = Path(__file__).resolve().parents[1] / "docs/multilingual-production/media.csv"
    with catalog.open(encoding="utf-8", newline="") as stream:
        rows = [r for r in csv.DictReader(stream) if r["project"] == args.project]
    if not rows:
        parser.error("Unknown project")
    failed = 0
    for row in rows:
        status = check(args.directory, row)
        if status != "match":
            failed += 1
            print(status, row["artifact"])
    print(f"{len(rows)-failed}/{len(rows)} hashes matched")
    return int(bool(failed))


if __name__ == "__main__":
    raise SystemExit(main())
