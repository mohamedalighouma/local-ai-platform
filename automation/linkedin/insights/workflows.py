import json,uuid
def make(test):
 nodes=[]
 def add(name,t,v,params):
  nodes.append(dict(name=name,id=str(uuid.uuid4()),type='n8n-nodes-base.'+t,typeVersion=v,position=[len(nodes)*250,0],parameters=params))
 if test:add('Start','executeWorkflowTrigger',1,{})
 else:add('Daily at 07:15 Paris','scheduleTrigger',1.2,dict(rule=dict(interval=[dict(field='cronExpression',expression='15 7 * * *')])))
 add('Buffer follower history','httpRequest',4.2,dict(method='POST',url='http://insights:8070/'+('test' if test else 'collect'),options=dict(timeout=150000)))
 if test:add('Weekly report from saved samples','httpRequest',4.2,dict(method='POST',url='http://audit:8090/weekly',options=dict(timeout=60000)))
 return dict(id='MotionBufferTest' if test else 'Motion2027Flow14',name='Motion 2027 / Buffer '+('test with saved history' if test else 'daily follower counts'),active=False,settings=dict(timezone='Europe/Paris',executionOrder='v1'),nodes=nodes,connections={a['name']:dict(main=[[dict(node=b['name'],type='main',index=0)]]) for a,b in zip(nodes,nodes[1:])})
print(json.dumps([make(False),make(True)]))
