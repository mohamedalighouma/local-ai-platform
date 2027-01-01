"""V4 storyboard checks with no evaluation of user inputs."""
import json,re,hashlib,unicodedata
from pathlib import Path
ROOT = Path(__file__).resolve().parent
LIMITS = {
    # minimum rows, maximum rows, character limits per column
    'detective': (1, 1, (36,)), 'steps': (3, 3, (56,)),
    'quiz': (3, 3, (36,)), 'code': (3, 6, (60,)),
    'compare': (2, 2, (24, 58)), 'trace': (3, 3, (22, 22)),
    'bars': (2, 3, (28, 8)), 'timeline':(3,3,(16,56)),
    'terminal':(3,6,(60,)), 'route':(3,3,(20,24))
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


