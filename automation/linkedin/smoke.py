import json
f=json.load(open('flows/all.json'))
nodes=[dict(name='Start',type='n8n-nodes-base.executeWorkflowTrigger',typeVersion=1,position=[0,0],parameters={})]+[w['nodes'][1] for w in f]
for i,n in enumerate(nodes):n['position']=[220*i,0]
print(json.dumps(dict(name='Motion preview verification',active=False,nodes=nodes,connections={a['name']:dict(main=[[dict(node=b['name'],type='main',index=0)]]) for a,b in zip(nodes,nodes[1:])})))
