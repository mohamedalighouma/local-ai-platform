"""Edit these functions while following the workshop. Run python -B drills.py starter."""
from clinic import base
MODES = base.MODES


def mode(routes):
    """Return one observed mode from a list of (mode, detail) pairs, or None."""
    raise NotImplementedError("Build 1")


def eligible(pages, scope, topic):
    """Find one full page dict matching a recognized scope and exact topic, else None."""
    raise NotImplementedError("Build 2")


def accept(candidate, pages, scope, topic):
    """Accept only a two-field object with a genuine page and its complete passage."""
    raise NotImplementedError("Build 3")


def summary(rows, key):
    """Count correct, correct_hold, wrong_page and missed for the named method."""
    raise NotImplementedError("Build 4")
