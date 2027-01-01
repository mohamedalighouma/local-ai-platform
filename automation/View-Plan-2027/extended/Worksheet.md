# Viewer lab sheet · Can you defend that page?

**Mohamed Ali Ghouma | DevOps Engineer**  
Choose a page or write HOLD. A good hold names the next piece of evidence you would need. No live system access is involved.

## 1 · An incident board

Draw four columns headed **source**, **delivery**, **running process**, **response**. Put “coral” under source and “blue” under response. Leave both middle columns unknown until a specific trace fills them.

Read the eight page summaries with `python -B clinic.py pages`. For each ticket, run `python -B clinic.py show 01` with its ID. First predict what a keyword search will choose, then which page actually applies. Compare with `python -B clinic.py solve 01` after you commit your answer.

| Ticket | Observation to focus on | Guess | Page or hold | Next check |
|---|---|---|---|---|
| 01 | Environment reference | | | |
| 02 | File changed, screen unchanged | | | |
| 03 | One observation after an edit | | | |
| 04 | Single file | | | |
| 05 | Two different start times | | | |
| 06 | Fixed deadline | | | |
| 07 | Incomplete excerpt | | | |
| 08 | Two routes | | | |
| 09 | Two containers | | | |
| 10 | Source name | | | |
| 11 | A path inside the mount | | | |
| 12 | Process value unobserved | | | |

## 2 · Build four small functions

Write these in `starter.py`. Read the named scenarios in `drills.py` if a check fails.

1. `mode(routes)` receives a list of pairs. Return the mode from exactly one pair. Refuse to guess with zero or multiple routes. Try the test with two routes in reverse order.
2. `eligible(pages, scope, topic)` requires a known mode and precisely one page with both matching fields. A tie should be visible. Do not silently use page order.
3. `accept(candidate, pages, scope, topic)` accepts just a dictionary containing the integer page number and the exact full quote. Reject extra claims, truncated evidence and booleans masquerading as numbers. Try a genuine sentence from the wrong page.
4. `summary(rows, key)` receives rows with a target and the supplied result field. Count right pages, right holds, wrong pages and missed answers. Check that the four outputs sum to the row count.

## 3 · Earn the handoff

Write a two-sentence operator reply to case 05. Mark one fact, one possible explanation, and the observation that could distinguish it from another explanation. A person should be able to read it without believing a repair has already occurred.

## 4 · Break your own rule

Compare tickets 02 and 03. If the operator accidentally swapped their topic labels, would your code detect it? Design a check using structured evidence that would catch the conflict, and name a circumstance in which that extra check could give the wrong answer.

## 5 · Independent extension

Invent a thirteenth incident with a short question, observed facts, a matching existing workload, and an expected page or hold. Record that expectation before running either method. Keep your draft in a separate file. Explain which result would make you revise a page, a topic label or a code rule.
