"""Episode 011. Offline replay only. No cluster, traffic or deployment."""
import argparse
import json
from pathlib import Path

FIXTURE = Path(__file__).with_name("replay.json")
SAMPLES = {"early": "run17-t05", "late": "run17-t20"}
REVISION = "r42"  # Trusted target, independent of the recorded response.
REQUEST = {"method": "GET", "path": "/checkout/preview", "cart": "cart-17"}
EXPECTED = {"cart": "cart-17", "currency": "EUR", "total_cents": 1299}
CASES = ("early", "late", "delayed", "bad-checkout", "missing-probe",
         "wrong-revision", "wrong-backend", "stale-probe")
MESSAGES = {
    "invalid": ("Missing or invalid evidence", "Preuve absente ou invalide"),
    "scope": ("Unexpected sample or Service", "Instantané ou Service inattendu"),
    "not-ready": ("No ready backend", "Aucune destination prête"),
    "missing": ("No checkout evidence", "Preuve de commande absente"),
    "stale": ("Probe belongs to another sample", "Test issu d’un autre instantané"),
    "request": ("Unexpected request", "Requête inattendue"),
    "backend": ("Unmatched Pod UID", "UID du Pod incorrect"),
    "revision": ("Wrong revision", "Mauvaise version"),
    "checkout": ("Checkout response failed", "Réponse de commande incorrecte"),
    "ok": ("Checkout verified for r42", "Commande vérifiée pour r42"),
}


def scenario(data, case):
    """Apply one controlled change to a fresh in-memory copy of the recording."""
    key = "early" if case == "early" else "late"
    frame = data[key]
    if case == "delayed":
        frame["slice"]["endpoints"][0]["conditions"]["ready"] = False
    elif case == "bad-checkout":
        frame["canary"]["response"]["body"]["total_cents"] = 0
    elif case == "missing-probe":
        frame.pop("canary", None)
    elif case == "wrong-revision":
        frame["canary"]["response"]["revision"] = "r41"
    elif case == "wrong-backend":
        frame["canary"]["response"]["pod_uid"] = "pod-2"
    elif case == "stale-probe":
        frame["canary"]["sample"] = SAMPLES["early"]
    elif case not in SAMPLES:
        raise ValueError("unknown scenario")
    return frame, SAMPLES[key]


def inspect_frame(frame, sample):
    """Return a reason code and whether we reached the offline checkout step."""
    sl = frame["slice"]
    meta = sl["metadata"]
    if (frame["sample"] != sample or frame["phase"] != "Running"
            or sl["apiVersion"] != "discovery.k8s.io/v1" or sl["kind"] != "EndpointSlice"
            or meta["namespace"] != "shop"
            or meta["labels"]["kubernetes.io/service-name"] != "checkout"):
        return "scope", False
    # Deliberately narrow teaching fixture. Do not silently select one of many Pods.
    endpoints = sl["endpoints"]
    if not isinstance(endpoints, list) or len(endpoints) != 1:
        return "not-ready" if endpoints == [] else "invalid", False
    ep = endpoints[0]
    ref = ep["targetRef"]
    if (ref["kind"] != "Pod" or ref["namespace"] != "shop"
            or not isinstance(ref["uid"], str) or not ref["uid"].strip()
            or ep["addresses"] != ["192.0.2.7"]):
        return "invalid", False
    flags = ep["conditions"]
    if flags.get("ready") is not True or flags.get("terminating") is not False:
        return "not-ready", False

    # Synthetic request matched against a recording. No HTTP client is involved.
    if not frame.get("canary"):
        return "missing", False
    probe = frame["canary"]
    if probe["sample"] != sample:
        return "stale", False
    if probe["request"] != REQUEST:
        return "request", False
    reply = probe["response"]
    if reply["pod_uid"] != ref["uid"]:
        return "backend", True
    if reply["revision"] != REVISION:
        return "revision", True
    if (type(reply["status"]) is not int or reply["status"] != 200
            or reply["body"] != EXPECTED or type(reply["body"]["total_cents"]) is not int):
        return "checkout", True
    return "ok", True


def evaluate(case, path=FIXTURE):
    try:
        data = json.loads(path.read_text(encoding="utf-8"))
        return inspect_frame(*scenario(data, case))
    except (OSError, ValueError, KeyError, TypeError, IndexError, AttributeError):
        return "invalid", False


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("case", choices=CASES)
    parser.add_argument("--lang", choices=("en", "fr"), default="en")
    args = parser.parse_args()
    reason, replayed = evaluate(args.case)
    lang = int(args.lang == "fr")
    status = ("PASS", "FEU VERT") if reason == "ok" else ("HOLD", "BLOCAGE")
    probe = ("probe replayed", "test rejoué") if replayed else ("no replay", "test non rejoué")
    print(" | ".join([args.case, status[lang], MESSAGES[reason][lang], probe[lang]]))
    return 0 if reason == "ok" else 1


if __name__ == "__main__":
    raise SystemExit(main())
