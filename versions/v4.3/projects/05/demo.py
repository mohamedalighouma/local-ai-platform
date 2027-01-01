"""Fictional, in-memory read-only incident desk. No customer files or external services."""
from pathlib import PurePosixPath
from dataclasses import dataclass,replace
from types import MappingProxyType
import json
@dataclass(frozen=True)
class Record:
    case: str
    folder: str
    event: str
    share: bool = True
    filename: str = 'report.log'

records=(
    Record('R14','amber','queue growing'),
    Record('R27','birch','catalog slow'),
    Record('R32','cedar','checkout late'),
    Record('R46','delta','cache miss'),
    Record('R58','elm','disk almost full',False),
)
def path(r):
    return PurePosixPath(r.folder,r.filename)
bundle=MappingProxyType({path(r): (r.event+'\nOperator notes stay local').encode('utf-8') for r in records})
def preview(query,rows=records,store=bundle):
    trace=[]
    def finish(state,payload=None):
        return dict(state=state,trace=trace,visible=payload)
    if type(query) is not str or len(query)!=3 or query[0]!='R' or not query[1:].isascii() or not query[1:].isdigit():
        return finish('BAD_ID')
    hits=[r for r in rows if r.case==query]
    trace.append(['matches',len(hits)])
    if len(hits)!=1:
        return finish('MISSING' if not hits else 'AMBIGUOUS')
    item=hits[0]
    if item.share is not True:
        return finish('RESTRICTED')
    key=path(item)
    if key not in store:
        return finish('NO_BUNDLE')
    raw=store[key]
    trace.append(['read',item.case])
    first=raw.split(b'\n',1)[0]
    if len(first)>24:
        return finish('OVER_LIMIT')
    if not first or first!=item.event.encode('utf-8'):
        return finish('UNAPPROVED')
    return finish('READY',dict(case=item.case,excerpt=item.event))
def run():
    names=[path(r).name for r in records]
    target=records[2]
    selected=path(target)
    bad=records+(replace(records[1],case='R32'),)
    tests={'valid':preview('R32'),'reversed':preview('R32',records[::-1]),'duplicate':preview('R32',bad),
           'unknown':preview('R99'),'name':preview('report.log'),'restricted':preview('R58'),
           'absent':preview('R32',store={}),'long':preview('R32',store={selected:b'x'*25}),
           'changed':preview('R32',store={selected:b'checkout soon\nnotes'}),
           'notes':preview('R32',store={selected:b'checkout late\nOther private notes'})}
    fresh=tests['valid']
    assert fresh==tests['reversed']==tests['notes']
    assert fresh['visible']=={'case':'R32','excerpt':'checkout late'}
    assert tests['duplicate']['trace']==[['matches',2]]
    assert [row['state'] for row in tests.values()]==['READY','READY','AMBIGUOUS','MISSING','BAD_ID','RESTRICTED','NO_BUNDLE','OVER_LIMIT','UNAPPROVED','READY']
    assert all(t['visible'] is None for t in tests.values() if t['state']!='READY')
    assert all(['read','R58'] not in t['trace'] for t in tests.values())
    rotated=records[2:]+records[:2]
    shift=records[3:]+records[:3]
    assert preview('R32',rotated)==fresh
    assert preview('R46',shift)['visible']=={'case':'R46','excerpt':'cache miss'}
    ids=[r.case for r in records]
    return dict(records=len(records),unique_names=len(set(names)),unique_ids=len(set(ids)),
                statuses={case:preview(case)['state'] for case in ids},tests=tests,
                ready=sum(t['state']=='READY' for t in tests.values()),
                reads=sum(k=='read' for t in tests.values() for k,v in t['trace']))
if __name__=='__main__':print(json.dumps(run(),sort_keys=True))
