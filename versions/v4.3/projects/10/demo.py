"""Museum entry desk. Real JSON validation with simulated Pod histories.
Only synthetic data and standard Python are used. No network or cluster calls.
"""
import json

INVALID='{"gallery":"Reef","capacity":"12"}'
VALID='{"gallery":"Reef","capacity":12}'
NAME='admission-0'
OLD='amber-41'
NEW='ivory-82'
SCOPE=('museum-lab','tickets')

def validate(raw):
    try:
        row=json.loads(raw)
    except json.JSONDecodeError:
        return 'BAD_JSON'
    if type(row) is not dict or set(row)!={'gallery','capacity'}:
        return 'BAD_FIELDS'
    if row['gallery']!='Reef':
        return 'BAD_GALLERY'
    if type(row['capacity']) is not int:
        return 'CAPACITY_TYPE'
    if not 1<=row['capacity']<=30:
        return 'CAPACITY_RANGE'
    return 'OK'

def sample(t,uid,raw,restarts=0,warmed=False,connected=False):
    result=validate(raw)
    started=result=='OK'
    ready=started and warmed
    response='PASS_01' if ready and connected else 'NO_TICKET'
    return dict(t=t,cluster=SCOPE[0],namespace=SCOPE[1],name=NAME,uid=uid,
             validator=dict(name='check-input',result=result,restartCount=restarts,
                            exitCode=int(not started),log='input '+result),
             app=dict(name='admit',state='Running' if started else 'Waiting',
                      log=('desk ready' if ready else 'desk opening') if started else None),
             podReady=ready,request=response)

def identify(a,b):
    if any(not x.get(k) for x in (a,b) for k in ('uid','namespace','name','cluster')):
        return 'UNKNOWN'
    if any(a[k]!=b[k] for k in ('cluster','namespace','name')):
        return 'OTHER_SCOPE'
    return 'SAME' if a['uid']==b['uid'] else 'REPLACED'

def run():
    initial=sample(1,OLD,INVALID)
    failure=sample(9,OLD,INVALID,3)
    repaired=sample(12,NEW,VALID)
    ready=sample(15,NEW,VALID,warmed=True)
    tested=sample(18,NEW,VALID,warmed=True,connected=True)
    rows=[initial,failure,repaired,ready,tested]
    unknown=dict(repaired,uid=None)
    identity=dict(earlier=identify(initial,failure),transition=identify(failure,repaired),
                  later=identify(repaired,tested),masked=identify(failure,unknown),
                  different_namespace=identify(failure,dict(repaired,namespace='exhibit')))
    matrix=[('truncated','{'),('missing','{"gallery":"Reef"}'),
            ('wrong_room','{"gallery":"Lagoon","capacity":12}'),
            ('quoted',INVALID),('boolean','{"gallery":"Reef","capacity":true}'),
            ('low','{"gallery":"Reef","capacity":0}'),('high','{"gallery":"Reef","capacity":31}'),
            ('corrected',VALID)]
    results={name:validate(raw) for name,raw in matrix}
    assert list(results.values())==['BAD_JSON','BAD_FIELDS','BAD_GALLERY','CAPACITY_TYPE',
                  'CAPACITY_TYPE','CAPACITY_RANGE','CAPACITY_RANGE','OK']
    assert [row['validator']['restartCount'] for row in rows]==[0,3,0,0,0]
    assert list(identity.values())==['SAME','REPLACED','SAME','UNKNOWN','OTHER_SCOPE']
    assert failure['app']['log'] is None and failure['validator']['exitCode']==1
    assert [r['request'] for r in rows]==['NO_TICKET']*4+['PASS_01']
    assert validate(INVALID)=='CAPACITY_TYPE' and validate(VALID)=='OK'
    return dict(input_matrix=results,rows=rows,identity=identity,
                masked=unknown,clock='synthetic seconds')
if __name__=='__main__':print(json.dumps(run(),sort_keys=True))

