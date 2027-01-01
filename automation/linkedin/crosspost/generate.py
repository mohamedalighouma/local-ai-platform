import service as s,json,uuid
from pathlib import Path
flows=[]
for i,(task,cron) in enumerate(zip(['inventory','youtube','instagram','facebook','tiktok'],['30 3 * * *','12 * * * *','0,10,20 18 * * *','2,12,22 18 * * *','40 * * * *']),1):
 nodes=[dict(id=str(uuid.uuid4()),name='Timer',type='n8n-nodes-base.scheduleTrigger',typeVersion=1.2,position=[0,0],parameters=dict(rule=dict(interval=[dict(field='cronExpression',expression=cron)]))),dict(id=str(uuid.uuid4()),name=task,type='n8n-nodes-base.httpRequest',typeVersion=4.2,position=[250,0],parameters=dict(method='POST',url='http://crosspost:8071/'+task,options=dict(timeout=600000)))]
 flows.append(dict(id=f'MotionCross2027{i:02}',name='Motion 2027 / '+task+(' monitor' if task=='youtube' else ' vertical videos'),active=False,settings=dict(timezone='Europe/Paris',executionOrder='v1'),nodes=nodes,connections={'Timer':dict(main=[[dict(node=task,type='main',index=0)]])}))
nodes=[dict(id=str(uuid.uuid4()),name='Start',type='n8n-nodes-base.executeWorkflowTrigger',typeVersion=1,position=[0,0],parameters={})]+[f['nodes'][1].copy() for f in flows]
for i,n in enumerate(nodes[1:],1):
 n['position']=[250*i,0]
 n['parameters']={**n['parameters'],'url':'http://crosspost:8071/check/'+n['name']}
flows.append(dict(id='MotionCrossDry01',name='Motion cross-platform checks',active=False,nodes=nodes,settings=dict(executionOrder='v1'),connections={a['name']:dict(main=[[dict(node=b['name'],type='main',index=0)]]) for a,b in zip(nodes,nodes[1:])}))
print(json.dumps(flows))
