# Worked solutions · The quote was real

**Mohamed Ali Ghouma | DevOps Engineer**

## The twelve tickets

Suggestions are observations to seek in this exercise. They do not authorize any operation on a cluster.

| ID | Keyword pick | Decision | Evidence and follow-up |
|---|---:|---|---|
| 01 | 1 | **2** | The web process gets COLOR through its environment. A later source edit leaves that environment unchanged. Compare the process start with the actual change. |
| 02 | 4 | **4** | In this directory mount the file is already coral. Look at when the app reads it again and verify the screen came from that replica. |
| 03 | 4 | **5** | The directory file was still blue at a single observation. Check which key, Pod and instant were inspected. That observation alone cannot establish a lasting projection problem. |
| 04 | 7 | **7** | The target path ends in COLOR and the mount specifies subPath. That mount will not receive the source edit in place. Check the mount details before promising a reread will help. |
| 05 | 6 | **6** | Pod A and B started on opposite sides of the edit. The evidence supports a possible mixed fleet. Correlate actual response and replica identities to test the explanation. |
| 06 | 1 | **HOLD** | The manual gives no fixed propagation or application deadline. State what is unknown and seek measured end-to-end timing. |
| 07 | 1 | **HOLD** | The excerpt lacks a source route. Ask for the web container's setting reference and mount definitions. |
| 08 | 1 | **HOLD** | The environment and the file are both configured. Ask which one the application reads first, including any precedence rule. |
| 09 | 1 | **1** | Only the helper uses an environment reference. The web container consumes the directory. Retest against the web process. |
| 10 | 1 | **HOLD** | The mounted ConfigMap is other-theme. There is no supported path from the edited theme to web in this excerpt. Confirm source identity. |
| 11 | 3 | **3** | The single-file mount identifies subPath, and the topic is the update rule. Case 04 used the same route but a narrower question about an observed stale file. |
| 12 | 7 | **8** | A stale screen alone does not establish the process value. Compare the observed variable against the correct source key. |

**Example reply for 05**  
“Pod A started with blue before the edit and Pod B started with coral afterward. Mixed process environments could explain the two responses, so I would map each response to a replica and its observed value before deciding what to change.”

## Four builds

These complete the corresponding functions in `starter.py`. Replace each function body or paste the four definitions below the supplied imports. The files always remain local. The supplied `MODES` comes from the original three-page demonstration.

### Build 1 · Require a single route

```python
def mode(routes):
    if len(routes) != 1:
        return None
    return routes[0][0]
```

The first index selects the one pair. The second selects its first field. Choosing the first route too early would turn case 08 into an assumption about application precedence. Check with `python -B drills.py starter 1`.

### Build 2 · Select evidence for a question

```python
def eligible(pages, scope, topic):
    if scope not in MODES:
        return None
    matches = [
        p for p in pages
        if p["mode"] == scope and p["topic"] == topic
    ]
    return matches[0] if len(matches) == 1 else None
```

This small manual was designed around a unique pair of labels. If two pages match, the answer needs a narrower question or a policy for handling multiple sources. Test with `python -B drills.py starter 2`.

### Build 3 · Decline unsupported claims

```python
def accept(candidate, pages, scope, topic):
    if not isinstance(candidate, dict) or set(candidate) != {"page", "quote"}:
        return False
    if type(candidate["page"]) is not int or type(candidate["quote"]) is not str:
        return False
    chosen = eligible(pages, scope, topic)
    if chosen is None:
        return False
    return (candidate["page"] == chosen["page"] and
            candidate["quote"] == chosen["passage"])
```

Python compares True and 1 as equal. An exact integer type check blocks a malformed response that could otherwise pass a simple equality test. A verbatim extract with an extra free-form conclusion fails the two-field contract. This check can reject a mismatched quote, but it trusts the supplied page and topic metadata. Run `python -B drills.py starter 3`.

### Build 4 · Make abstentions visible

```python
def summary(rows, key):
    counts = dict(correct=0, correct_hold=0, wrong_page=0, missed=0)
    for row in rows:
        wanted = row["target"]
        got = row[key]
        if got is None:
            label = "correct_hold" if wanted is None else "missed"
        else:
            label = "correct" if got == wanted else "wrong_page"
        counts[label] += 1
    return counts
```

Run `python -B drills.py starter 4`, followed by `python -B drills.py starter`. On the supplied six practice returns the function counts two right pages, one right hold, two wrong pages and one missed answer. The empty list has all zeros. A percentage is undefined on that empty list.

## Verify the comparison

Use `python -B clinic.py score`. The 12 designed cases give keyword selection five correct page choices and seven wrong pages. Requiring scope produces eight correct pages and four appropriate holds. Both methods have access to the labels. The first uses them in a bag of words, while the second enforces them as criteria. The rule was built for these cases, which rules out treating the result as an estimate for unseen tickets.

## A case the better rule fails

Run `python -B -m unittest -v test_clinic.Clinic.test_operator_label_error_exposed`. The test copies 02, sets its topic to the stale-file label and retains an observation showing a current file. Selection now returns page 5 even though the expected answer is page 4. A passing test reproduces this known failure. The original tickets are unchanged.

To catch a subset of these errors, require a structured source value and an observed file value measured on the same Pod and key within a documented interval. If the values differ but a human selected the fresh-file topic, route it to a person. Samples across two replicas or across another change could produce a false alarm. Do not infer this from unstructured prose automatically.

## A sample thirteenth ticket

Save the following in a fresh file next to the workshop scripts if you want to run the extension. The editorial expectation is a hold for a deadline the manual cannot establish. This is a new rehearsal example, not a blind test.

```python
import clinic
ticket = {
    "id": "13",
    "workload": "store-single",
    "topic": "deadline",
    "ask": "Can I promise a color update before the lunch rush?",
    "observations": ["the single-file mount is still blue"]
}
analysis = clinic.analyze(ticket, clinic.read("workloads.json"), clinic.manual())
print(analysis["scope"], analysis["result"])
assert analysis["scope"] == "subPath"
assert analysis["result"] is None
```

The exact pair has no deadline entry. A human can separately explain why waiting for an automatic in-place update on the subPath mount is a poor plan. This illustrates both the value and the limits of a conservative selector.
