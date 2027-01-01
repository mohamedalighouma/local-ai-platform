"""Two blind tickets. Pure functions and synthetic data. No access to files or clusters."""
import json
from dataclasses import dataclass,replace

@dataclass(frozen=True)
class PathTest:
    trace:str='P17'
    customer_route:str='/pay'
    edge_target:int=81
    service_port:int=80
    listener:int=8080
    destination:int=8080
    desired:str='v7'
    synced:str='v7'

def probe(c):
    inside=200 if c.destination==c.listener else 503
    outside=404 if c.customer_route!='/pay' else (504 if c.edge_target!=c.service_port else inside)
    return dict(sync=c.desired==c.synced,inside=inside,outside=outside,
                edge=(c.trace,c.edge_target),service=c.service_port,route=c.customer_route)
def diagnose(t,requested):
    if t['edge'][0]!=requested or t['edge'][1] is None:return 'HOLD'
    if t['inside']!=200:return 'CHECK_BACKEND'
    if t['route']!='/pay':return 'CHECK_ROUTE'
    if t['edge'][1]!=t['service'] and t['outside']==504:return 'COMPARE_PORTS'
    if t['edge'][1]==t['service'] and t['outside']==200:return 'PASS'
    return 'HOLD'

@dataclass(frozen=True)
class Record:
    ticket:str
    evidence:str
    visible:bool
    file:str='incident.txt'

PACK=(Record('T2','cold',True),Record('T6','stale',False),
      Record('T8','late',True),Record('T9','held',True),Record('T4','warm',True))
def choose(rows,wanted):
    hits=[r for r in rows if r.ticket==wanted]
    if len(hits)!=1:return {'status':'HOLD'}
    row=hits[0]
    if not row.visible:return {'status':'REVIEW'}
    return dict(status='READY',ticket=row.ticket,evidence=row.evidence)
def run():
    base=PathTest()
    broken=probe(base)
    fixed=replace(base,edge_target=80)
    cases=[broken,probe(fixed),dict(broken,edge=('P17',None)),dict(broken,edge=('P18',81)),
           probe(replace(fixed,customer_route='/cash')),probe(replace(fixed,destination=8081))]
    actions=[diagnose(c,'P17') for c in cases]
    assert actions==['COMPARE_PORTS','PASS','HOLD','HOLD','CHECK_ROUTE','CHECK_BACKEND']
    assert all(c['sync'] for c in cases)
    assert sum(c['inside']==200 for c in cases)==5
    assert sum(c['outside']==200 for c in cases)==1
    assert len({r.file for r in PACK})==1
    selections=[choose(PACK,'T8'),choose(PACK[::-1],'T8'),choose(PACK+(PACK[2],),'T8'),
                choose(PACK,'T6'),choose(PACK,'T7'),choose(PACK,'incident.txt')]
    assert selections[0]==selections[1]==dict(status='READY',ticket='T8',evidence='late')
    assert [r['status'] for r in selections]==['READY','READY','HOLD','REVIEW','HOLD','HOLD']
    assert all(set(r)=={'status'} for r in selections[2:])
    return {'path_cases':cases,'path_actions':actions,'file_results':selections,
            'name_count':len(set(r.file for r in PACK)),'first_guesses':[PACK[0].ticket,PACK[-1].ticket]}
if __name__=='__main__':print(json.dumps(run(),sort_keys=True))

