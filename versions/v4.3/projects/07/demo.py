"""Fictional support records. Nothing is sent outside this process."""
from dataclasses import dataclass,asdict,replace
from pathlib import PurePosixPath
from time import perf_counter_ns
import json,sys
@dataclass(frozen=True)
class Case:
    key:str
    path:str
    snippet:str
data=(Case('K2','/demo/amber/report.log','card timeout'),
      Case('V9','/demo/jade/report.log','index behind'),
      Case('T4','/demo/indigo/report.log','quota reached'),
      Case('A7','/demo/ivory/report.log','card declined'),
      Case('M8','/demo/gold/report.log','page slow'),
      Case('Z1','/demo/silver/report.log','see /private/name'))
truth={'K2':'payments','V9':'search','T4':'storage','A7':'payments','M8':'identity','Z1':'search'}
permitted={c.key:c.snippet for c in data[:5]}
routes={'card timeout':'payments','index behind':'search','quota reached':'storage','card declined':'payments'}
# Fictional local context. No customer information is sent to any consultant.
local_check={'M8':'login delay confirmed'}
choices=('payments','search','storage','identity','hold')
def project(c):
    name=PurePosixPath(c.path).name
    if name!='report.log':return 'NAME',None
    if '/' in c.snippet or chr(92) in c.snippet:return 'PATH',None
    if len(c.snippet.encode('utf-8'))>24:return 'SIZE',None
    if permitted.get(c.key)!=c.snippet:return 'REVIEW',None
    return 'OK',{'case':c.key,'excerpt':c.snippet}
def route(view):
    return routes.get(view['excerpt'],'hold') if view else 'hold'
def local_example(view):
    if view and route(view)=='hold' and local_check.get(view['case'])=='login delay confirmed':
        return 'identity'
    return route(view)
def score(decisions):
    assert set(decisions)==set(truth)
    correct=sum(d==truth[k] for k,d in decisions.items())
    held=sum(d=='hold' for d in decisions.values())
    return dict(correct=correct,wrong=len(truth)-correct-held,held=held)
def frozen():
    return json.dumps([asdict(c) for c in data],sort_keys=True)
def run():
    initial=frozen()
    snap={c.key:project(c) for c in data}
    states={k:res[0] for k,res in snap.items()}
    visible={k:res[1] for k,res in snap.items()}
    assert visible['Z1'] is None and states['Z1']=='PATH'
    assert all(v is None or v==dict(case=k,excerpt=permitted[k]) for k,v in visible.items())
    assert all(c.path not in json.dumps(visible) for c in data)
    assert project(replace(data[0],snippet='card timeout!'))==('REVIEW',None)
    assert project(replace(data[0],snippet='x'*25))==('SIZE',None)
    assert project(replace(data[0],path='/demo/amber/other.log'))==('NAME',None)
    assert project(replace(data[0],snippet='a'+chr(92)+'b'))==('PATH',None)
    assert {c.key:project(c) for c in data[::-1]}==snap
    names={c.key:PurePosixPath(c.path).name for c in data}
    assert len(set(names.values()))==1
    decisions={'name_hold':{k:'hold' for k in names},
               'name_guess':{k:'payments' for k in names},
               'excerpt':{k:route(v) for k,v in visible.items()},
               'local_rule':{k:local_example(v) for k,v in visible.items()}}
    scores={k:score(v) for k,v in decisions.items()}
    assert [(s['correct'],s['wrong'],s['held']) for s in scores.values()]==[(0,0,6),(2,4,0),(4,0,2),(5,0,1)]
    assert initial==frozen()
    return dict(names=names,states=states,visible=visible,decisions=decisions,scores=scores,
                human_timing='Run --practice name, --practice excerpt or --practice local separately.')
def practice(mode):
    if mode not in ('name','excerpt','local'):raise ValueError('choose name, excerpt or local')
    print('Fictional practice only. Use one of these choices:',*choices)
    print('Unclear or withheld evidence? Choose hold. Enter no personal data.')
    input('Press Enter to start the timer. ')
    start=perf_counter_ns()
    answers={}
    for c in data:
        if mode=='name':
            card={'case':c.key,'name':PurePosixPath(c.path).name}
        else:
            _,view=project(c)
            card=dict(view) if view else {'case':c.key,'state':'WITHHELD'}
            if mode=='local' and view and c.key in local_check:card['local_check']=local_check[c.key]
        print(json.dumps(card))
        decision=input('Team or hold? ').strip().lower()
        while decision not in choices:decision=input('Use a listed choice. ').strip().lower()
        answers[c.key]=decision
    end=perf_counter_ns()
    print(json.dumps({'mode':mode,'elapsed_seconds':round((end-start)/1e9,3),
                      'decisions':answers,'scores':score(answers)}))
if __name__=='__main__':
    if len(sys.argv)==1:print(json.dumps(run(),sort_keys=True))
    elif len(sys.argv)==3 and sys.argv[1]=='--practice':practice(sys.argv[2])
    else:raise SystemExit('demo.py [--practice name|excerpt|local]')
