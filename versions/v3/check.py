"""V3 offline storyboard checks. With --clinic, reproduce the supplied lesson.
No storyboard text is executed. No network, third-party packages or file writes.
"""
import argparse
import ast
import contextlib
import hashlib
import inspect
import io
import json
from pathlib import Path
import re
import sys
import unicodedata
import unittest

ROOT = Path(__file__).resolve().parent
LIMITS = {
    # minimum rows, maximum rows, character limits per column
    'detective': (1, 1, (36,)), 'steps': (3, 3, (56,)),
    'quiz': (3, 3, (36,)), 'code': (3, 6, (60,)),
    'compare': (2, 2, (24, 58)), 'trace': (3, 3, (22, 22)),
    'bars': (2, 3, (28, 8))
}
MODES = {'env', 'volume', 'subPath'}


def need(ok, explanation):
    if not ok:
        raise ValueError(explanation)


def unique(pairs):
    out = {}
    for k, v in pairs:
        need(k not in out, 'Repeated field in JSON')
        out[k] = v
    return out


def digest(obj):
    raw = json.dumps(obj, sort_keys=True, ensure_ascii=True, separators=(',', ':'))
    return hashlib.sha256(raw.encode('ascii')).hexdigest()


def validate(rows):
    need(type(rows) is list and rows, 'Expected a nonempty array of scenes')
    seen = {'en': set(), 'fr': set(), 'title': set()}
    for n, row in enumerate(rows, 1):
        err = 'Scene %d: ' % n
        need(type(row) is dict and set(row) == {'kind','items','title','take','en','fr'},
             err + 'expected kind, items, title, take, en, fr')
        kind, items = row['kind'], row['items']
        need(isinstance(kind, str) and kind in LIMITS, err + 'unsupported layout')
        low, high, widths = LIMITS[kind]
        need(type(items) is list and low <= len(items) <= high, err + 'wrong item count')
        for k, width in [('title', 56), ('take', 80), ('en', 2400), ('fr', 2400)]:
            v = row[k]
            need(isinstance(v, str) and v.strip() and len(v) <= width and v.isprintable(),
                 err + 'check ' + k)
            value = ' '.join(unicodedata.normalize('NFKC', v).casefold().split())
            if k in seen:
                need(value not in seen[k], err + 'duplicate ' + k)
                seen[k].add(value)
        need(row['en'].strip().casefold() != row['fr'].strip().casefold(),
             err + 'identical English and French narration')
        for text in items:
            need(isinstance(text, str) and text.isprintable(), err + 'invalid item')
            cols = text.split(' | ') if len(widths) == 2 else [text]
            need(len(cols) == len(widths) and all(c.strip() and len(c) <= w for c, w in zip(cols, widths)),
                 err + 'check item length or column separator')
            if kind == 'bars':
                need(re.fullmatch(r'[0-9]+', cols[1]) is not None, err + 'expected count')
        if kind == 'bars':
            need(any(int(v.split(' | ')[1]) for v in items), err + 'empty bar chart')
    return rows


# These trusted definitions are the on-screen teaching example. Its syntax
# tree is checked against the pinned display lines, never loaded from JSON.
def mode(routes):
    if len(routes) != 1:
        return None
    return routes[0][0]


def eligible(pages, scope, topic):
    if scope not in MODES:
        return None
    hits = [p for p in pages
            if p["mode"] == scope
            and p["topic"] == topic]
    if len(hits) != 1:
        return None
    return hits[0]


def make(page):
    if not page:
        return None
    return {"page": page["page"],
            "quote": page["passage"]}


def accept(c, pages, scope, topic):
    if not isinstance(c, dict):
        return False
    if set(c) != {"page", "quote"}:
        return False
    return verify(c, pages, scope, topic)


def verify(c, pages, s, t):
    if type(c["page"]) is not int:
        return False
    if type(c["quote"]) is not str:
        return False
    return c == make(eligible(pages, s, t))


def check_lesson(rows):
    need(len(rows) == 90, 'Expected all 90 scenes for this workshop')
    groups = [
        ((51,54,55,56,57,59), 'ae89827cf399ffc017ed80d47220c8f2a7710131ee6c1a449b58577c4d2f2b42'),
        ((81,86,87), 'c74c7fa7976f7f6cbe275a868e516c7c943a46629174f8037964e99322c30b2c'),
        ((8,16,27,69,77,79), '2c6716f3869b221a4a3d401d669648b7eb68aee04770cae7ca3c951fa9487644')
    ]
    for indices, pin in groups:
        need(digest([rows[i-1]['items'] for i in indices]) == pin,
             'Review changed teaching examples in scenes ' + str(indices))
    shown = '\n'.join(line for i in groups[0][0] for line in rows[i-1]['items'])
    trusted = '\n'.join(inspect.getsource(f) for f in (mode, eligible, make, accept, verify))
    need(ast.dump(ast.parse(shown)) == ast.dump(ast.parse(trusted)), 'Teaching code mismatch')
    paths = ('lab/runbook.py lab/test_runbook.py lab/cases.json lab/expected.json lab/pages.json '
             'extended/clinic.py extended/drills.py extended/test_clinic.py extended/workloads.json '
             'extended/tickets.json extended/answers.json extended/pages-extra.json').split()
    need(digest({p:(ROOT/p).read_text(encoding='utf-8-sig') for p in paths}) ==
         '2231dd01c35237496259b40a3af6b65de9e27b85ad31ce43e8bd488ffec5315b',
         'Review changed exercise files before using the clinic')
    sys.path[:0] = [str(ROOT/'lab'), str(ROOT/'extended')]
    import test_runbook
    import clinic
    import drills
    import test_clinic

    for module, count in [(test_runbook,11), (test_clinic,14)]:
        suite = unittest.defaultTestLoader.loadTestsFromModule(module)
        result = unittest.TextTestRunner(verbosity=0, stream=sys.stdout).run(suite)
        need(result.wasSuccessful() and not result.skipped and result.testsRun == count,
             'Failed or incomplete tests in ' + module.__name__)
    with contextlib.redirect_stdout(io.StringIO()) as checks:
        need(drills.run(clinic), 'Reference drills failed')
        for block in (1,2,3):
            need(drills.run(sys.modules[__name__], block), 'Displayed build failed')
    for score in ['18/18','4/4','5/5','7/7']:
        need(score + ' checks passed.' in checks.getvalue(), 'Missing drill group ' + score)

    tickets = clinic.read('tickets.json')
    specs = clinic.read('workloads.json')
    pages = clinic.manual()
    labels = clinic.read('answers.json')
    actual = clinic.evaluate(tickets,specs,pages,labels)
    need([r['keywords'] for r in actual] == [1,4,4,7,6,1,1,1,1,1,3,7], 'Ranking mismatch')
    need([r['checked'] for r in actual] == [2,4,5,7,6,None,None,None,1,None,3,8], 'Selector mismatch')
    need(all(r['target']==r['checked'] for r in actual), 'Answer key mismatch')
    for ticket in tickets:
        a = clinic.analyze(ticket,specs,pages)
        scope = mode(a['routes'])
        reply = make(eligible(pages,scope,ticket['topic']))
        need(scope==a['scope'] and reply==a['result'] and
             accept(reply,pages,scope,ticket['topic']) == (reply is not None), 'Demo decision mismatch')
    for n, scene, ids in [(1,8,[1,2,8]), (3,16,[4,5]), (12,27,[7,8])]:
        t = tickets[n-1]
        scope = mode(clinic.evidence(specs[t['workload']]))
        ranked = clinic.base.rank(pages, dict(question=t['ask'],topic=t['topic'],mode=scope))
        hits = {p['page']:len(p['hits']) for p in ranked}
        need([hits[i] for i in ids] == [int(x.split(' | ')[1]) for x in rows[scene-1]['items']],
             'Ranking bars disagree with exercise')
    for ticket in (tickets[0],tickets[3]):
        faults = list(clinic.faults(ticket,specs,pages))
        need([v for _,v in faults] == [True,False,False,False,False,False], 'Fault exercise mismatch')
    wrong = dict(tickets[1], topic="stale-file")
    a = clinic.analyze(wrong,specs,pages)
    need(labels['02']==4 and a['result']['page']==5 and accept(a['result'],pages,a['scope'],wrong['topic']),
         'Known labeling error failed to reproduce')
    ticket = {"id":"13", "workload":"store-single", "topic":"deadline",
              "ask":"Can I promise a color update before the lunch rush?",
              "observations":["the single-file mount is still blue"]}
    a = clinic.analyze(ticket,specs,clinic.manual())
    need(a['scope']=='subPath' and a['result'] is None, 'Ticket 13 mismatch')
    print('Reference 18/18. Displayed Python 16/16. Keywords 5/12. Scoped 8 pages + 4 holds.')
    print('Fault sets 01 and 04 each accept one and hold five. Bad label reproduced. Ticket 13 held.')


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('story', type=Path)
    parser.add_argument('--clinic', action='store_true', help='Reproduce the included workshop exercises')
    args = parser.parse_args()
    raw = args.story.read_bytes()
    rows = validate(json.loads(raw.decode('utf-8-sig'), object_pairs_hook=unique))
    if args.clinic:
        check_lesson(rows)
    print('OK', len(rows), 'scenes. Story SHA256', hashlib.sha256(raw).hexdigest())


if __name__ == '__main__':
    try:
        main()
    except (ValueError, KeyError, TypeError, OSError, SyntaxError, ImportError) as exc:
        sys.exit('HOLD ' + str(exc))
