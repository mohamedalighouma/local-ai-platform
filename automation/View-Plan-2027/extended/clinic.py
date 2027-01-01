"""Small, offline, extractive runbook clinic. Only the supplied synthetic subset is in scope."""
from pathlib import Path
import argparse
import json
import sys
import textwrap

HERE = Path(__file__).resolve().parent
LAB = HERE.parent / "lab"
sys.path.insert(0, str(LAB))
import runbook as base

def read(name):
    return json.loads((HERE / name).read_text(encoding="utf-8"))

def manual():
    pages = base.load("pages.json") + read("pages-extra.json")
    base.valid(pages)
    return pages

def evidence(spec):
    """Trace supported direct inputs of web for theme.COLOR. Keep multiple routes visible."""
    apps = [c for c in spec.get("containers", []) if c["name"] == "web"]
    if len(apps) != 1:
        return []
    app = apps[0]
    routes = []
    for item in app.get("env", []):
        key = item.get("valueFrom", {}).get("configMapKeyRef", {})
        if item.get("name") == "COLOR" and (key.get("name"), key.get("key")) == ("theme", "COLOR"):
            routes.append(("env", "web.env.COLOR -> theme.COLOR"))
    for mount in app.get("volumeMounts", []):
        volumes = [v for v in spec.get("volumes", []) if v["name"] == mount["name"]]
        if len(volumes) != 1:
            continue
        source = volumes[0].get("configMap", {})
        if source.get("name") != "theme" or "items" in source or "subPathExpr" in mount:
            continue
        path = mount.get("mountPath")
        if "subPath" not in mount and path == "/etc/palette":
            routes.append(("volume", "web directory -> %s -> theme" % mount["name"]))
        elif mount.get("subPath") == "COLOR" and path == "/etc/palette/COLOR":
            routes.append(("subPath", "web single file -> %s -> theme.COLOR" % mount["name"]))
    return routes

def mode(routes):
    """Exactly one route must be evidenced before the exercise may continue."""
    return routes[0][0] if len(routes) == 1 else None

def eligible(pages, scope, topic):
    """A narrowly scoped manual may license only one page for the pair."""
    if scope not in base.MODES:
        return None
    options = [p for p in pages if (p["mode"], p["topic"]) == (scope, topic)]
    return options[0] if len(options) == 1 else None

def make(page):
    return {"page": page["page"], "quote": page["passage"]} if page else None

def accept(candidate, pages, scope, topic):
    """A two-field extract is the only supported output. No free-form claim is accepted."""
    if not isinstance(candidate, dict) or set(candidate) != {"page", "quote"}:
        return False
    if type(candidate["page"]) is not int or type(candidate["quote"]) is not str:
        return False
    selected = eligible(pages, scope, topic)
    return bool(selected and candidate == make(selected))

def analyze(ticket, specs, pages):
    base.valid(pages)
    routes = evidence(specs[ticket["workload"]])
    scope = mode(routes)
    case = {"question": ticket["ask"], "topic": ticket["topic"], "mode": scope}
    pool = base.rank(pages, case)
    first = base.pick(pool, pages, case, False)
    exact = make(eligible(pages, scope, ticket["topic"]))
    return {"routes":routes, "scope":scope, "raw":first, "result":exact}

def summary(rows, key):
    counts = dict(correct=0, correct_hold=0, wrong_page=0, missed=0)
    for row in rows:
        got, wanted = row[key], row["target"]
        if got == wanted:
            counts["correct" if got is not None else "correct_hold"] += 1
        else:
            counts["missed" if got is None else "wrong_page"] += 1
    return counts

def page_id(item):
    return item["page"] if item else None

def evaluate(tickets, specs, pages, labels):
    ids = {x["id"] for x in tickets}
    if ids != set(labels) or len(tickets) != len(labels):
        raise ValueError("Check tickets and the answer key for duplicate or missing IDs.")
    rows = []
    for t in tickets:
        a = analyze(t, specs, pages)
        rows.append(dict(ticket=t["id"], target=labels[t["id"]],
                         keywords=page_id(a["raw"]), checked=page_id(a["result"])))
    return rows

def show_table(rows):
    print("CASE    WORDS    SCOPE    KEY")
    for item in rows:
        cols = ["p.%d" % item[k] if item[k] is not None else "HOLD"
                for k in ("keywords", "checked", "target")]
        print("%-8s%-9s%-9s%s" % (item["ticket"], *cols))
    for key in ["keywords", "checked"]:
        counts = summary(rows, key)
        print("\n%s  %d/%d matched" % (key.upper(), counts["correct"]+counts["correct_hold"], len(rows)))
        print("  {correct} right pages   {correct_hold} right holds   "
              "{wrong_page} wrong pages   {missed} missed answers".format(**counts))

def show_ticket(ticket, spec):
    print("CASE {id}    {workload}    topic = {topic}".format(**ticket))
    print(ticket["ask"])
    for line in ticket["observations"]:
        print("  -", line)
    print("Target    web / theme.COLOR")
    print(json.dumps(spec, indent=2))

def faults(ticket, specs, pages):
    a = analyze(ticket, specs, pages)
    q = a["result"]
    if q is None:
        raise ValueError("Select an answerable ticket such as 01.")
    other = next(p for p in pages if p["page"] != q["page"])
    cases = [
        ("faithful", q),
        ("wrong page", dict(q, page=other["page"])),
        ("trim condition", dict(q, quote=q["quote"][:-10])),
        ("genuine unrelated text", make(other)),
        ("invented time", dict(q, conclusion="It will refresh in 30 seconds.")),
        ("missing response", None),
    ]
    for name, proposal in cases:
        yield name, accept(proposal, pages, a["scope"], ticket["topic"])

def solve(ticket, specs, pages):
    a = analyze(ticket, specs, pages)
    print(ticket["ask"])
    for _, detail in a["routes"]:
        print("   ", detail)
    print("SCOPE    %s    TOPIC    %s" % (a["scope"] or "unresolved", ticket["topic"]))
    print("Ranking only   ", base.label(a["raw"]))
    print("Scope required ", base.label(a["result"]))
    if a["result"]:
        print(textwrap.fill(a["result"]["quote"], 72))
    elif not a["routes"]:
        print("Request a supported source link for theme.COLOR in web.")
    elif len(a["routes"]) > 1:
        print("Identify the input that actually controls the display.")
    else:
        print("No unique page covers this question. Seek additional evidence.")

def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("action", choices=["list","pages","show","solve","faults","score"])
    parser.add_argument("case", nargs="?")
    args = parser.parse_args()
    tickets = read("tickets.json")
    specs = read("workloads.json")
    pages = manual()
    print("SYNTHETIC INCIDENTS   /   OFFLINE RETRIEVAL   /   ZERO MODEL CALLS\n")
    if args.action == "list":
        for t in tickets:
            print(t["id"], t["ask"])
    elif args.action == "pages":
        for p in pages:
            print("p.%(page)d    %(mode)s    %(topic)s" % p)
            print(textwrap.fill(p["passage"], 72), "\n")
    elif args.action == "score":
        show_table(evaluate(tickets, specs, pages, read("answers.json")))
    else:
        t = next((t for t in tickets if t["id"] == (args.case or "").zfill(2)), None)
        if not t:
            parser.error("Choose an incident ID from 01 through 12.")
        if args.action == "show":
            show_ticket(t, specs[t["workload"]])
        elif args.action == "solve":
            solve(t, specs, pages)
        else:
            try:
                for name, ok in faults(t, specs, pages):
                    print("%-25s %s" % (name, "ACCEPT" if ok else "HOLD"))
            except ValueError as exc:
                parser.error(str(exc))

if __name__ == "__main__":
    main()
