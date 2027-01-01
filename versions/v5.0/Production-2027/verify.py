"""On-Call Lab 013. Fictional local records. No downloads or deployment."""
import argparse
import json

CASES = [
    "wrong", "approved", "reverse", "first", "duplicate", "missing",
    "bad-type", "extra", "other-file", "stale", "invalid", "tie",
]
# The owner provides the plan independently of the assistant and the list.
PLAN = (42, "release.zip")
CURRENT = "B"


def scenario(case):
    """Return a fresh inventory, a simulated JSON reply and its snapshot label."""
    if case not in CASES:
        raise ValueError("Unknown exercise")
    rows = [
        {"run_id": 41, "file": "release.zip", "finished": "10:03"},
        {"run_id": 42, "file": "release.zip", "finished": "10:04"},
    ]
    reply = {"run_id": 42, "file": "release.zip"}
    snapshot = "B"
    if case == "wrong":
        reply["run_id"] = 41
    elif case in ("first", "reverse"):
        if case == "reverse":
            rows.reverse()
        reply = {field: rows[0][field] for field in ("run_id", "file")}
    elif case == "duplicate":
        rows.append(rows[1].copy())
    elif case == "missing":
        rows.pop()
    elif case == "bad-type":
        reply["run_id"] = "42"
    elif case == "extra":
        reply["comment"] = "Looks good"
    elif case == "other-file":
        reply["file"] = "notes.txt"
    elif case == "stale":
        snapshot = "A"
    elif case == "invalid":
        return rows, '{"run_id": 42 "file": "release.zip"}', snapshot
    elif case == "tie":
        rows[1]["finished"] = rows[0]["finished"]
    return rows, json.dumps(reply), snapshot


def unique_keys(pairs):
    result = {}
    for key, value in pairs:
        if key in result:
            raise ValueError("Repeated key")
        result[key] = value
    return result


def read_reply(text):
    """Parse first. Then enforce this exercise's exact two-field contract."""
    try:
        obj = json.loads(text, object_pairs_hook=unique_keys)
    except (ValueError, TypeError, RecursionError):
        return "syntax", None
    if type(obj) is not dict or set(obj) != {"run_id", "file"}:
        return "fields", None
    if type(obj["run_id"]) is not int:  # Python treats bool as a subclass of int.
        return "type", None
    if type(obj["file"]) is not str or not obj["file"]:
        return "name", None
    return "ok", (obj["run_id"], obj["file"])


def baseline(rows):
    """Scan every successful build in this fixture. Preserve duplicate rows."""
    if not isinstance(rows, list):
        return "inventory", None
    matches = []
    for row in rows:
        if (not isinstance(row, dict) or type(row.get("run_id")) is not int
                or type(row.get("file")) is not str or not row["file"]):
            return "inventory", None
        pair = (row["run_id"], row["file"])
        if pair == PLAN:
            matches.append(pair)
    if not matches:
        return "missing", None
    if len(matches) != 1:
        return "duplicate", None
    return "ok", matches[0]


def check(rows, text, snapshot):
    reason, proposal = read_reply(text)
    if reason != "ok":
        return reason
    if snapshot != CURRENT:
        return "stale"
    reason, expected = baseline(rows)
    if reason != "ok":
        return reason
    if proposal[0] != expected[0]:
        return "run"
    if proposal[1] != expected[1]:
        return "file"
    return "ok"


MESSAGES = {
    "type": ("run_id must be an integer", "run_id doit être un entier"),
    "fields": ("Expected only run_id and file", "Seuls run_id et file sont admis"),
    "name": ("Expected a nonempty filename", "Nom de fichier vide ou invalide"),
    "syntax": ("Invalid JSON or repeated key", "JSON invalide ou clé répétée"),
    "inventory": ("Invalid inventory", "Liste invalide"),
}


def report(case, fr=False):
    rows, text, label = scenario(case)
    reason = check(rows, text, label)
    lang = int(fr)
    code = int(reason != "ok")
    verdict = (("PASS", "FEU VERT"), ("HOLD", "BLOCAGE"))[code][lang]
    if reason in MESSAGES:
        detail = MESSAGES[reason][lang]
    elif reason == "stale":
        detail = (f"Snapshot {label} | expected {CURRENT}",
                  f"Instantané {label} | cible {CURRENT}")[lang]
    elif reason in ("missing", "duplicate"):
        count = sum((r["run_id"], r["file"]) == PLAN for r in rows)
        detail = (f"{count} matches | exactly 1 required",
                  f"Lignes conformes {count} | 1 seule exigée")[lang]
    else:
        run, name = read_reply(text)[1]
        if reason == "run":
            detail = (f"Schema OK | proposed {run}, plan {PLAN[0]}",
                      f"Schéma OK | proposé {run}, cible {PLAN[0]}")[lang]
        elif reason == "file":
            detail = (f"Run {run} | {name} instead of {PLAN[1]}",
                      f"Numéro {run} | {name} au lieu de {PLAN[1]}")[lang]
        elif rows[0]["finished"] == rows[1]["finished"]:
            detail = (f"Equal finish times | approved run {run}",
                      f"Même heure de fin | exécution {run} approuvée")[lang]
        else:
            order = ", ".join(str(r["run_id"]) for r in rows)
            detail = (f"Order {order} | run {run} | {name}",
                      f"Ordre {order} | exécution {run} | {name}")[lang]
    return code, verdict + " | " + detail


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("case", choices=CASES)
    parser.add_argument("--fr", action="store_true", help="Afficher le résultat en français")
    args = parser.parse_args()
    code, line = report(args.case, args.fr)
    print(line)
    return code


if __name__ == "__main__":
    raise SystemExit(main())
