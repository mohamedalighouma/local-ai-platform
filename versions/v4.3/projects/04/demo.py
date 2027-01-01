"""Fictional library exercise. Test separate internal and kiosk routes offline."""
import json
from dataclasses import dataclass,asdict,replace

@dataclass(frozen=True)
class Case:
    query: str = 'catalog.library'
    selector: str = 'catalog'
    target: int = 8080

BASE=Case()
CASES={'Atlas':replace(BASE,query='catalog.libray'),
       'Birch':replace(BASE,selector='catalog-v2'),
       'Cedar':replace(BASE,target=8081)}
LABELS={'book-1':'catalog','book-2':'catalog'}
LISTENERS={'book-1':8080,'book-2':8080}

def inspect(case):
    # One replay per branch. No hidden or inferred downstream successes.
    obs=dict(name='UNKNOWN',addresses='UNKNOWN',connection='UNKNOWN',body='UNKNOWN')
    obs['name']='OK' if case.query=='catalog.library' else 'MISS'
    if obs['name']=='MISS':return obs
    selected=sorted(k for k,v in LABELS.items() if v==case.selector)
    obs['addresses']=len(selected)
    if not selected:return obs
    connected=all(LISTENERS[k]==case.target for k in selected)
    obs['connection']='OK' if connected else 'REFUSED'
    if connected:obs['body']='FOUND'
    return obs

def verdict(obs):
    for k,target in [('name','OK'),('addresses',2),('connection','OK'),('body','FOUND')]:
        if obs[k]=='UNKNOWN':return 'HOLD'
        if k=='addresses':
            if obs[k]==0:return k
        elif obs[k]!=target:return k
    return 'PASS'

def smoke(kiosk_route,external_attempt=True):
    # The staff client enters at the upstream service.
    internal=verdict(inspect(BASE))
    external='UNKNOWN' if not external_attempt else ('FAIL' if kiosk_route!='/find' else verdict(inspect(BASE)))
    return {'internal':internal,'external':external}

def run():
    control=inspect(BASE)
    assert verdict(control)=='PASS'
    tickets={}
    for name,c in CASES.items():
        seen=inspect(c)
        changed=[k for k in asdict(BASE) if getattr(c,k)!=getattr(BASE,k)]
        assert len(changed)==1
        fixed=replace(c,**{changed[0]:getattr(BASE,changed[0])})
        tickets[name]=dict(display='TIMEOUT',changed=changed[0],observed=seen,first=verdict(seen),replay=verdict(inspect(fixed)))
    assert [v['first'] for v in tickets.values()]==['name','addresses','connection']
    assert all(v['replay']=='PASS' for v in tickets.values())
    masked=dict(tickets['Birch']['observed'],addresses='UNKNOWN')
    assert verdict(masked)=='HOLD'
    routes=[smoke('/search',False),smoke('/search'),smoke('/find')]
    assert [r['external'] for r in routes]==['UNKNOWN','FAIL','PASS']
    return dict(control=control,tickets=tickets,masked=verdict(masked),routes=routes)
if __name__=='__main__':print(json.dumps(run(),sort_keys=True))

