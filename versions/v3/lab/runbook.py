"""Offline runbook retrieval demo. An operator supplies the mode and question topic."""
from pathlib import Path
import argparse
import json
import re
import textwrap

ROOT = Path(__file__).resolve().parent
MODES = {"volume", "env", "subPath"}
SKIP = set("a the an up will for does to with it how many is of on".split())


def load(name):
    return json.loads((ROOT / name).read_text(encoding="utf-8"))


def terms(text):
    return set(re.findall(r"[a-z0-9]+", text.casefold())) - SKIP


def valid(pages):
    numbers = set()
    for p in pages:
        if type(p["page"]) is not int or p["page"] <= 0 or p["page"] in numbers:
            raise ValueError("Page numbers must be unique positive integers.")
        numbers.add(p["page"])
        if not isinstance(p["passage"], str) or not p["passage"].strip():
            raise ValueError("Empty page. Check extraction before indexing.")
        if p["mode"] not in MODES or not p["topic"]:
            raise ValueError("Inspect page metadata before indexing.")


def rank(pages, case):
    valid(pages)
    # Both approaches see the question, mode and topic. The first treats them as text.
    query = terms(" ".join([case["question"], case["mode"] or "", case["topic"]]))
    pool = []
    for p in pages:
        tokens = terms(" ".join([p["passage"], p["mode"], p["topic"]]))
        hits = sorted(query & tokens)
        if hits:
            pool.append({"page": p["page"], "quote": p["passage"], "hits": hits})
    return sorted(pool, key=lambda x: (-len(x["hits"]), x["page"]))


def matches(citation, pages):
    """Check verbatim source, including the condition on the same page."""
    return any(citation["page"] == p["page"] and citation["quote"] == p["passage"]
               for p in pages)


def scoped(citation, pages, case):
    return (matches(citation, pages) and case["mode"] in MODES and
            any(p["page"] == citation["page"] and p["mode"] == case["mode"]
                and p["topic"] == case["topic"] for p in pages))


def pick(pool, pages, case, guarded):
    if not guarded:
        return pool[0] if pool else None
    candidates = [p for p in pool if scoped(p, pages, case)]
    # For this tiny manual a (mode, topic) key must resolve to one full passage.
    return candidates[0] if len(candidates) == 1 else None


def label(citation):
    return "p.%d" % citation["page"] if citation else "HOLD"


def trace(case, pages):
    pool = rank(pages, case)
    print("CASE %s    consumption = %s    topic = %s" %
          (case["case"], case["mode"] or "unknown", case["topic"]))
    print(case["question"])
    for item in pool:
        print("  %-5s  %d shared terms   %s" %
              (label(item), len(item["hits"]), ", ".join(item["hits"])))
    for guarded, title in ((False, "KEYWORDS"), (True, "SCOPED")):
        result = pick(pool, pages, case, guarded)
        print("\n%-9s %s" % (title, label(result)))
        if result is None:
            print("  No single supported page. Inspect the missing context or evidence.")
        else:
            print(textwrap.fill(result["quote"], width=70,
                                initial_indent="  ", subsequent_indent="  "))
            print("  Exact page text = %s    Context matches = %s" %
                  (matches(result, pages), scoped(result, pages, case)))


def compare(cases, pages, expected):
    if len(cases) != len(expected) or {c["case"] for c in cases} != set(expected):
        raise ValueError("Expected answers must cover exactly one of each case.")
    scores = []
    for case in cases:
        pool = rank(pages, case)
        row = {"case": case["case"]}
        for guarded, key in ((False, "keywords"), (True, "scoped")):
            citation = pick(pool, pages, case, guarded)
            row[key] = citation["page"] if citation else None
        row["expected"] = expected[row["case"]]
        scores.append(row)
    return scores


def report(rows):
    print("CASE    KEYWORDS    SCOPED    EXPECTED")
    for row in rows:
        names = ["p.%d" % row[k] if row[k] else "HOLD"
                 for k in ("keywords", "scoped", "expected")]
        print("%-8s%-12s%-10s%s" % (row["case"], *names))
    print()
    for key in ("keywords", "scoped"):
        good = sum(r[key] == r["expected"] and r[key] is not None for r in rows)
        holds = sum(r[key] is None and r["expected"] is None for r in rows)
        bad = sum(r[key] is not None and r[key] != r["expected"] for r in rows)
        skipped = len(rows) - good - holds - bad
        print("%-9s %d/%d matched   %d correct pages   %d correct holds" %
              (key.upper(), good+holds, len(rows), good, holds))
        print("          %d wrong pages   %d missed answers" % (bad, skipped))


def main():
    cases, pages = load("cases.json"), load("pages.json")
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("case", nargs="?", default="B",
                        choices=[c["case"] for c in cases] + ["all", "pages"])
    choice = parser.parse_args().case
    print("RUNBOOK / Synthetic lab    |    Python only    |    No model calls\n")
    if choice == "pages":
        valid(pages)
        for p in pages:
            print("p.%(page)d   %(mode)s   %(topic)s" % p)
            print(textwrap.fill(p["passage"], width=70), "\n")
    elif choice == "all":
        report(compare(cases, pages, load("expected.json")))
    else:
        trace(next(c for c in cases if c["case"] == choice), pages)


if __name__ == "__main__":
    main()
