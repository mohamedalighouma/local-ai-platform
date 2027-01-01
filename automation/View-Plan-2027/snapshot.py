"""Private read-only operation. No model, network, remote IDs or credentials."""
from pathlib import Path
from datetime import datetime, timezone
from collections import Counter
import json, hashlib, sqlite3, re, sys
PIN='7810bd48062933b69ffeb2b6ec2f2efca6379b722f1d92cdf5b74a4a6283e450'
YTPIN='74105a147d59dac0d819c6d0dc89da5ead58fcf38d6907b9f482dbc9b3f15d78'
def read_pin(p,h):
    b=p.read_bytes()
    if hashlib.sha256(b).hexdigest()!=h:raise ValueError('Calendar changed. Reconcile locally before using any mapping.')
    return b.decode('utf-8-sig')
def instant(t):
    x=datetime.fromisoformat(t.replace('Z','+00:00'))
    if x.tzinfo is None:raise ValueError('No timezone')
    return x
def collect(s=Path('/ytstate'),w=Path('/work')):
    items=[json.loads(line) for line in read_pin(s/'academy-2027/calendar.ndjson',PIN).splitlines()]
    byid={r['id']:r for r in items}
    yt=json.loads(read_pin(s/'rhythm-calendar.json',YTPIN))
    if len(byid)!=677 or len(yt)!=417:raise ValueError('Unexpected calendar length')
    target={p['id']:'tutorial-'+p['date'] for p in yt if p['kind']=='tutorial'}
    ix={x:t['id'] for t in yt if t['kind']=='tutorial' for x in t['ids']}
    if len(target)!=52 or len(ix)!=260:raise ValueError('Invalid source mapping')
    expected={}
    for p in yt:
        if p['title']!=byid[p['id']]['title'] or p['due']!=byid[p['id']]['due']:raise ValueError('Different slot metadata')
        if p['kind']=='short':
            t={ix[x] for x in p['ids']}
            if len(t)!=1:raise ValueError('Review mixed sources')
            expected[p['id']]=t.pop()
    expected.update({'linkedin-'+k:v for k,v in ix.items()})
    mapping=''.join(k+'='+expected[k]+'\n' for k in sorted(expected))
    if len(expected)!=625 or not set(expected)<=set(byid):raise ValueError('Source ID mismatch')
    out={'schema':1,'mapping':hashlib.sha256(mapping.encode('ascii')).hexdigest(),'calendar':PIN,'ledger':{},'blocked':[],'date':datetime.now(timezone.utc).isoformat(timespec='seconds')}
    for root,sql,prefix in [(s/'youtube.sqlite3','select slot,due,status,remote from jobs',''),(w/'state/motion-2027.sqlite3','select slot,due,state,remote from jobs','linkedin-')]:
        with sqlite3.connect(root.as_uri()+'?mode=ro',uri=True,timeout=2) as db:
            db.execute('pragma query_only=ON')
            remotes=set()
            for slot,due,state,remote in db.execute(sql):
                key=prefix+slot
                if key=='linkedin-bonus-2026-service-selector':continue
                if key not in byid or key in out['ledger'] or instant(due)!=instant(byid[key]['due']):raise ValueError('Check slot or due time')
                if remote and remote in remotes:raise ValueError('Duplicate remote identifier')
                if remote:remotes.add(remote)
                if state=='scheduled' and remote:flag='queued'
                elif state in ('published','sent','public') and remote:flag='reported'
                else:flag='review'
                out['ledger'][key]=flag
                if flag=='review':
                    info={'slot':key,'state':state if state in ('creating','init_failed_no_media','init_retry_ready') else 'inspect'}
                    if not prefix:
                        row=db.execute("""select retry_after,case when detail like '%uploadLimitExceeded%' then 1 else 0 end from tutorial_init_audit where slot=? order by event_id desc limit 1""",(slot,)).fetchone()
                        if row and row[1]:
                            info['limit']=True
                            if row[0]:info['after']=instant(row[0]).isoformat()
                    out['blocked'].append(info)
    cover=json.loads((s/'rhythm-release-20261226/coverage-now.json').read_text(encoding='utf-8-sig'))
    out['audit']={'at':cover['time'],'source':cover['source_proofs'],'short':cover['short']['valid'],'tutorial':cover['tutorial']['valid']}
    out['diskCounts']=[sum((folder/(p['id'][n:]+'.mp4')).is_file() for p in items if p['kind']==k) for folder,k,n in [(s/'rhythm-media','short',0),(s/'rhythm-media','tutorial',0),(w/'motion','linkedin',9)]]
    return out
if __name__=='__main__':print(json.dumps(collect(),ensure_ascii=True,separators=(',',':')))
