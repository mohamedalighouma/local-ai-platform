"""Local deterministic reviewer. No language model, identities or network calls."""
import json
from pathlib import PurePosixPath
LIMIT=160
labels={'P17':'payments','P28':'search','P34':'storage','P45':'identity','P51':'payments'}
signals={'P17':'card timeout','P28':'index behind','P34':'quota reached','P45':'page slow'}
routes={'card timeout':'payments','index behind':'search','quota reached':'storage'}
def encode(signal,key):
    return json.dumps({'signal':signal,'meta':{'owner':key}},separators=(',',':')).encode('utf-8')
def fixtures(keys):
    return {**{k:encode(v,keys[k]) for k,v in signals.items()},'P51':b'{"signal":'}
def unique(pairs):
    out={}
    for k,v in pairs:
        if k in out: raise ValueError('duplicate field')
        out[k]=v
    return out
def read(raw):
    if not isinstance(raw,bytes):return 'TYPE',None
    if len(raw)>LIMIT:return 'SIZE',None
    try:
        row=json.loads(raw.decode('utf-8'),object_pairs_hook=unique)
    except ValueError:return 'UNREADABLE',None
    if type(row) is not dict or set(row)!={'signal','meta'}:return 'SHAPE',None
    if type(row['signal']) is not str or row['signal'] not in signals.values():return 'SIGNAL',None
    meta=row['meta']
    if type(meta) is not dict or set(meta)!={'owner'} or type(meta['owner']) is not str:return 'SHAPE',None
    return 'OK',row
def reviewer(fields):
    if 'meta' in fields: return fields['meta']['owner']
    return routes.get(fields['signal'],'REVIEW')
def run_batch(batch,leak):
    out={}
    for case,raw in batch.items():
        state,row=read(raw)
        visible=None if row is None else row if leak else {'signal':row['signal']}
        out[case]={'state':state,'input':visible,'fields':sorted(visible or {}),
                   'prediction':reviewer(visible) if visible else None}
    return out
def summary(results):
    assert set(labels)==set(results)
    assigned={k:v['prediction'] for k,v in results.items() if v['prediction'] not in (None,'REVIEW')}
    return {'correct':sum(labels[k]==v for k,v in assigned.items()),'assigned':len(assigned),
            'review':sum(x['prediction']=='REVIEW' for x in results.values()),
            'unreadable':sum(x['state']=='UNREADABLE' for x in results.values())}
def run():
    names=[PurePosixPath(k,'report.log').name for k in labels]
    orig=fixtures(labels)
    keys=list(signals)
    rotated=dict(labels)
    for k,other in zip(keys,keys[1:]+keys[:1]):rotated[k]=labels[other]
    alt=fixtures(rotated)
    assert all(read(orig[k])[1]['signal']==read(alt[k])[1]['signal'] for k in keys)
    rows={'leak':run_batch(orig,True),'projected':run_batch(orig,False),
          'leak_shift':run_batch(alt,True),'projected_shift':run_batch(alt,False)}
    def delta(a,b):
        return [k for k in labels if rows[a][k]['prediction']!=rows[b][k]['prediction']]
    changes={'leak':delta('leak','leak_shift'),'projected':delta('projected','projected_shift')}
    assert changes=={'leak':keys,'projected':[]}
    assert rows['projected']==rows['projected_shift']
    assert run_batch(dict(reversed(list(orig.items()))),False)==rows['projected']
    assert all(r['P51']['input'] is None and r['P51']['prediction'] is None for r in rows.values())
    assert all(r['P51']['state']=='UNREADABLE' for r in rows.values())
    assert all(rows['projected'][k]['fields']==['signal'] for k in keys)
    trial=dict(orig)
    trial['P28']=encode('index behind','storage')
    assert run_batch(trial,False)==rows['projected']
    changed=run_batch(trial,True)
    assert [k for k in labels if rows['leak'][k]['prediction']!=changed[k]['prediction']]==['P28']
    assert changed['P28']['prediction']=='storage'
    tests={'big':b'x'*161,'duplicate':b'{"signal":"page slow","signal":"index behind"}',
           'new_field':b'{"signal":"page slow","meta":{"owner":"identity"},"extra":1}',
           'changed_signal':encode('page slow identity','identity'),'wrong_type':'under review'}
    denials={k:read(v)[0] for k,v in tests.items()}
    assert denials=={'big':'SIZE','duplicate':'UNREADABLE','new_field':'SHAPE','changed_signal':'SIGNAL','wrong_type':'TYPE'}
    counts={k:summary(v) for k,v in rows.items()}
    assert [s['correct'] for s in counts.values()]==[4,3,0,3]
    assert len(set(names))==1 and len(names)==5
    return dict(names=names,results=rows,changes=changes,counts=counts,denials=denials)
if __name__=='__main__':print(json.dumps(run(),sort_keys=True))
