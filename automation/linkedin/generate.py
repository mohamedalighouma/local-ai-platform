import uuid,json
flows=[]
for i,(task,cron) in enumerate(zip('inventory calendar auth upload publish token duplicates recovery analytics weekly monthly health'.split(),['5 2 * * *','20 2 * * *','30 6 * * *','40 6 * * *','5 * * * *','50 6 * * *','15 */6 * * *','25 * * * *','35 * * * *','45 7 * * 1','50 7 1 * *','*/10 * * * *']),1):
 def node(name,kind,v,x,p):
  return dict(id=str(uuid.uuid4()),name=name,type='n8n-nodes-base.'+kind,typeVersion=v,position=[x,0],parameters=p)
 flows.append(dict(id=f'Motion2027Flow{i:02}',name='Motion 2027 / '+task,active=True,settings=dict(timezone='Europe/Paris',executionOrder='v1'),nodes=[node('Timer','scheduleTrigger',1.2,0,dict(rule=dict(interval=[dict(field='cronExpression',expression=cron)]))),node(task,'httpRequest',4.2,260,dict(method='POST',url='http://audit:8090/'+task,options=dict(timeout=600000)))],connections={'Timer':{'main':[[dict(node=task,type='main',index=0)]]}}))
print(json.dumps(flows))
