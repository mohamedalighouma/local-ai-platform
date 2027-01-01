"""Run practical checks against either your starter functions or the worked implementation."""
import argparse
from copy import deepcopy
import sys
import clinic


def groups():
    pages = clinic.manual()
    ticket = clinic.read("tickets.json")[0]
    workloads = clinic.read("workloads.json")
    r = clinic.evidence
    p2 = pages[1]
    good = clinic.make(p2)
    extra = pages + [dict(p2, page=20)]
    bad = [dict(pages[0], mode="invalid")]
    rows = [{"target": t, "response": p} for t, p in
            [(2, 2), (None, None), (2, 4), (None, 4), (8, None), (1, 1)]]
    return [
        ("mode", [
            ("one route", (r(workloads[ticket["workload"]]),), "env"),
            ("unknown", ([],), None),
            ("two routes", (r(workloads["store-double"]),), None),
            ("the selected container", (r(workloads["store-helper"]),), "volume")
        ]),
        ("eligible", [
            ("current process", (pages,"env","update"), p2),
            ("unavailable deadline", (pages,"volume","deadline"), None),
            ("two valid pages", (extra,"env","update"), None),
            ("unsupported mode", (bad,"invalid","update"), None),
            ("single file", (pages,"subPath","stale-file"), pages[6])
        ]),
        ("accept", [
            ("clean", (good,pages,"env","update"), True),
            ("incomplete", (dict(good, quote=good["quote"][:-1]),pages,"env","update"), False),
            ("wrong scope", (clinic.make(pages[0]),pages,"env","update"), False),
            ("unapproved field", (dict(good, claim="always"),pages,"env","update"), False),
            ("missing", (None,pages,"env","update"), False),
            ("ambiguous", (good,extra,"env","update"), False),
            ("boolean page", (dict(clinic.make(pages[0]),page=True),pages,"volume","update"), False)
        ]),
        ("summary", [
            ("six returns", (rows, "response"), dict(correct=2,correct_hold=1,wrong_page=2,missed=1)),
            ("empty", ([], "response"), dict(correct=0,correct_hold=0,wrong_page=0,missed=0))
        ])
    ]


def run(module, block=None):
    total = passed = 0
    for i, (name, scenarios) in enumerate(groups(), 1):
        if block and i != block:
            continue
        print("BUILD %d    %s" % (i, name))
        for label, args, expected in scenarios:
            total += 1
            try:
                result = getattr(module, name)(*deepcopy(args))
                if result == expected and type(result) is type(expected):
                    print("  OK      " + label)
                    passed += 1
                else:
                    print("  REVISE  %s   got %r   expected %r" % (label, result, expected))
            except NotImplementedError:
                print("  TODO    " + label)
            except Exception as exc:
                print("  ERROR   %s   %s" % (label, type(exc).__name__))
    print("\n%d/%d checks passed." % (passed, total))
    return passed == total


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("version", choices=["starter", "reference"])
    parser.add_argument("block", nargs="?", type=int, choices=range(1,5))
    opts = parser.parse_args()
    if opts.version == "starter":
        import starter as target
    else:
        target = clinic
    sys.exit(0 if run(target, opts.block) else 1)
