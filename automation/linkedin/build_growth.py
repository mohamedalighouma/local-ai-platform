import json,uuid
def node(name,t,p,x,v):
 return dict(id=str(uuid.uuid4()),name=name,type='n8n-nodes-base.'+t,typeVersion=v,position=[x,0],parameters=p)
def flow(id,name,nodes):
 return dict(id=id,name=name,active=False,settings=dict(timezone='Europe/Paris',executionOrder='v1',saveDataSuccessExecution='none',saveDataErrorExecution='none'),nodes=nodes,connections={a['name']:dict(main=[[dict(node=b['name'],type='main',index=0)]]) for a,b in zip(nodes,nodes[1:])})
daily=node('Daily Paris','scheduleTrigger',dict(rule=dict(interval=[dict(field='cronExpression',expression='15 7 * * *')])),0,1.2)
fetch=node('LinkedIn member total','httpRequest',dict(url='https://api.linkedin.com/rest/memberFollowersCount?q=me',authentication='genericCredentialType',genericAuthType='oAuth2Api',sendHeaders=True,headerParameters=dict(parameters=[dict(name='LinkedIn-Version',value='202608'),dict(name='X-Restli-Protocol-Version',value='2.0.0')]),options=dict(timeout=30000,redirect=dict(redirect=dict(followRedirects=False)))),240,4.2)
save=node('Save verified count','httpRequest',dict(method='POST',url='http://audit:8090/followers',sendBody=True,specifyBody='json',jsonBody='={{ {elements: $json.elements} }}',options=dict(timeout=30000)),480,4.2)
trigger=node('Start','executeWorkflowTrigger',{},0,1)
weekly=node('Generate report','httpRequest',dict(method='POST',url='http://audit:8090/weekly',options=dict(timeout=60000)),240,4.2)
print(json.dumps([flow('Motion2027Flow13','Motion 2027 / followers - OAuth pending',[daily,fetch,save]),flow('MotionGrowthTest','Motion 2027 / weekly verification',[trigger,weekly])]))
