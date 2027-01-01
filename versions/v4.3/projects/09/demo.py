"""Three fictional weather replicas. Observe independent timelines and route test queries.
Ticks are virtual fixture times. No sleeps, cluster calls or network access.
"""
import json

POD_TEMPLATE={
 'apiVersion':'v1','kind':'Pod',
 'metadata':{'name':'weather','labels':{'app':'weather'}},
 'spec':{'initContainers':[
    {'name':'prepare','image':'example.invalid/fixture:1','args':['prepare']},
    {'name':'verify','image':'example.invalid/fixture:1','args':['verify']}],
    'containers':[{'name':'forecast','image':'example.invalid/fixture:1',
                   'readinessProbe':{'httpGet':{'path':'/ready','port':8080}}}]}}
# Logged observations for our exercise. These are separate inputs, not timer guarantees.
# The list specifies data load, successful probe, ready endpoint and route installation.
EVENTS={'north':(12,14,16,19),'east':(18,20,22,23),'west':(27,29,30,33)}
TICKS=[0,1,2,4,6,8,12,14,16,19,23,27,29,30,33]

def init(t):
    return [dict(name=data['name'],state=('Waiting' if t<start else 'Running' if t<stop else 'Succeeded'))
            for data,(start,stop) in zip(POD_TEMPLATE['spec']['initContainers'],[(2,4),(4,6)])]

def sample(zone,t):
    loaded,probe,endpoint,route=EVENTS[zone]
    running=t>=6
    ready=t>=probe
    return dict(t=t,name='weather-'+zone,uid='lab-'+zone+'-01',node=None if t<1 else 'ridge',
                phase='Running' if running else 'Pending',init=init(t),
                container='Running' if running else 'Waiting',data_loaded=t>=loaded,
                conditions=dict(Initialized=t>=6,ContainersReady=ready,Ready=ready),
                endpoint_ready=t>=endpoint,installed=t>=route)

def request(rows):
    # A tiny Python dispatcher picks the first installed destination.
    for r in rows:
        if r['installed']:
            if not r['data_loaded']:return dict(status=503,body='WARMING',uid=r['uid'])
            return dict(status=200,body='SUN',uid=r['uid'])
    return dict(status=503,body='NO_BACKEND',uid=None)

def digest(t):
    rows=[sample(z,t) for z in EVENTS]
    return dict(t=t,replicas=rows,counts=[
        sum(r['container']=='Running' for r in rows),
        sum(r['conditions']['Ready'] for r in rows),
        sum(r['endpoint_ready'] for r in rows),
        sum(r['installed'] for r in rows)],response=request(rows))

def pending_hint(r):
    if r['phase']!='Pending':return 'OTHER_PHASE'
    return 'CHECK_SCHEDULING' if r['node'] is None else 'CHECK_STARTUP'

def run():
    shots={t:digest(t) for t in TICKS}
    assert shots[8]['counts']==[3,0,0,0]
    assert shots[16]['counts']==[3,1,1,0] and shots[16]['response']['body']=='NO_BACKEND'
    assert shots[19]['counts']==[3,1,1,1] and shots[19]['response']['body']=='SUN'
    assert shots[23]['counts']==[3,2,2,2]
    assert shots[33]['counts']==[3,3,3,3]
    assert all(r['init'][0]['state']=='Succeeded' for t,s in shots.items() for r in s['replicas'] if r['init'][1]['state']!='Waiting')
    a=sample('north',0);b=sample('east',2)
    assert [pending_hint(r) for r in (a,b)]==['CHECK_SCHEDULING','CHECK_STARTUP']
    premature=request([dict(sample('north',8),installed=True)])
    assert premature['status']==503 and premature['body']=='WARMING'
    return dict(clock='virtual seconds',template=POD_TEMPLATE,
                timeline=list(shots.values()),early_route=premature,
                pending=[dict(sample=r,next=pending_hint(r)) for r in (a,b)])
if __name__=='__main__':print(json.dumps(run(),sort_keys=True))

