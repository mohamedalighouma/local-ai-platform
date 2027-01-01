"""One more ticket. Un dernier ticket. The original workshop files are read only."""

from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "extended"))
import clinic


# Predict a page number or None for HOLD. Change the name and predict again.
# Prévoyez un numéro de page ou None pour une mise en attente. Changez le nom.
SOURCE = "theme-preview"
EXPECTED_PAGE = None


def run(source):
    """Read fresh fixtures on each run. Change only the source name in memory."""
    specs = clinic.read("workloads.json")
    web = specs["store-env"]["containers"][0]
    reference = web["env"][0]["valueFrom"]["configMapKeyRef"]
    reference["name"] = source
    ticket = {
        "id": "14",
        "workload": "store-env",
        "topic": "update",
        "ask": "Will editing theme update the running web process?",
        "observations": ["theme.COLOR is coral", "the screen is still blue"],
    }
    return clinic.analyze(ticket, specs, clinic.manual())


if __name__ == "__main__":
    reply = run(SOURCE)
    selected = clinic.page_id(reply["result"])
    print("Source     ", SOURCE)
    print("Route      ", reply["scope"] or "unresolved / indéterminé")
    print("Prediction ", EXPECTED_PAGE if EXPECTED_PAGE is not None else "HOLD")
    print("Decision   ", selected if selected is not None else "HOLD")
    if selected != EXPECTED_PAGE:
        raise SystemExit("Check your prediction. Vérifiez votre prédiction.")
    print("Matched. Prédiction correcte.")
