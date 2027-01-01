"""Replay a selected record from a fresh run of the isolated checkout experiment."""
import json,sys,runpy
from pathlib import Path
here=Path(__file__).resolve().parent
def report(data,mode):
    records={r['case']:r for r in data['records']}
    if mode=='summary':
        yield f"cart cases      {len(records)}"
        yield f"attempts        {data['calls']}"
        yield f"handler visits  {len(data['hits'])}"
        yield "gateway replay  separate run"
        return
    if mode=='ledger':
        for i,path in enumerate(data['hits'],1):
            yield f"visit {i}     GET {path}"
        yield f"attempts    {data['calls']}"
        yield f"visits      {len(data['hits'])}"
        return
    if mode=='gateway':
        for k in ['direct','failed','fixed']:
            a,b=data['gateway'][k]
            yield f"{k:<11} {a}  {b}"
        yield "cart hits    "+' -> '.join(map(str,data['gateway']['cart_counts']))
        return
    if mode not in records:raise SystemExit('Choose summary, ledger, gateway, or a case in expected.json.')
    r=records[mode]
    for k in ['namespace','path','target','calls','status','body','verdict']:
        if k in r:yield f"{k:<11} {r[k]}"
if __name__=='__main__':
    data=runpy.run_path(str(here/'demo.py'))['run']()
    if json.loads(json.dumps(data))!=json.loads((here/'expected.json').read_bytes()):raise SystemExit('Unexpected lab result')
    print(*report(data,sys.argv[1] if len(sys.argv)>1 else 'summary'),sep='\n')
