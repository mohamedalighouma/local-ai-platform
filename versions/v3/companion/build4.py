"""Build 4. Score a batch of decisions. Exercice 4. Évaluer une série de décisions."""

from pathlib import Path
import sys


def summary(rows, key):
    """Count each decision exactly once. None is the exercise's HOLD value."""
    totals = {"correct": 0, "correct_hold": 0, "wrong_page": 0, "missed": 0}
    for row in rows:
        wanted, got = row["target"], row[key]
        if got is None:
            label = "correct_hold" if wanted is None else "missed"
        else:
            label = "correct" if got == wanted else "wrong_page"
        totals[label] += 1
    return totals


if __name__ == "__main__":
    sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "extended"))
    import drills
    raise SystemExit(0 if drills.run(sys.modules[__name__], block=4) else 1)
