"""Episode 11. Extract real lab lines without reformatting the code."""
from functools import lru_cache
from pathlib import Path
from textwrap import dedent

_LAB = Path(__file__).parent / "lab"
_GATE, _REPLAY, _TEST = "gate.py", "replay.json", "test_gate.py"
# 1-based inclusive source ranges and highlighted source lines.
_CUTS = {
    5: (_GATE, 6, 8, (6, 7)),
    8: (_REPLAY, 16, 18, (17,)),
    10: (_REPLAY, 38, 42, (38,)),
    13: (_GATE, 67, 69, (68,)),
    18: (_REPLAY, 41, 45, (42, 43, 44)),
    22: (_GATE, 84, 87, (85,)),
    27: (_GATE, 29, 32, (29, 32)),
    33: (_GATE, 31, 34, (33, 34)),
    37: (_TEST, 40, 43, (42,)),
    41: (_GATE, 6, 8, (8,)),
    49: (_GATE, 41, 45, (42, 45)),
    52: (_REPLAY, 36, 38, (37,)),
    59: (_REPLAY, 45, 48, (48,)),
    63: (_GATE, 82, 87, (85, 86)),
    68: (_TEST, 18, 23, (19, 22)),
    70: (_TEST, 55, 59, (56, 57, 59)),
}


@lru_cache(maxsize=3)
def _read(name):
    return (_LAB / name).read_text(encoding="utf-8").splitlines()


def get(n):
    """Return filename, first line, dedented source, zero-based highlight offsets."""
    name, start, end, marks = _CUTS[n]
    raw = _read(name)[start - 1:end]
    if len(raw) != end - start + 1 or any(m < start or m > end for m in marks):
        raise ValueError(f"Invalid excerpt for scene {n} in {name}")
    return name, start, dedent("\n".join(raw)).splitlines(), [m - start for m in marks]
