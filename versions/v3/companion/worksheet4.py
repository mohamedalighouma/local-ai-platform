"""Worksheet 4. A bad topic label can fool a correct comparison. Synthetic data only."""
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "extended"))
import clinic


def replay():
    specs = clinic.read("workloads.json")
    pages = clinic.manual()
    ticket = next(t for t in clinic.read("tickets.json") if t["id"] == "02")
    mislabeled = dict(ticket, topic="stale-file")
    return [clinic.page_id(clinic.analyze(t, specs, pages)["result"])
            for t in (ticket, mislabeled)]


def check_topic(topic, source, observed_file, aligned):
    """Apply to structured samples only. The caller must establish comparability."""
    if not aligned or source is None or observed_file is None:
        return "REVIEW"
    expected_topic = "fresh-file" if source == observed_file else "stale-file"
    return "CONSISTENT" if expected_topic == topic else "REVIEW"


if __name__ == "__main__":
    print("Page chosen before and after the label swap / Pages choisies", replay())
    print("New check / Vérification proposée")
    for topic in ("fresh-file", "stale-file"):
        print(topic, check_topic(topic, "coral", "coral", aligned=True))
    print("Mixed replicas / Répliques différentes",
          check_topic("fresh-file", "coral", "coral", aligned=False))
