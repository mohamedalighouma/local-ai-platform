import json
from pathlib import Path
out=[]
def post(title,lines,takeaway,caption,src):
 n=261+len(out)
 out.append(dict(id=f'k{n}',number=n,date=f'2027-12-{n-232}',title=title,lines=lines,takeaway=takeaway,caption=caption+'\n\n#Kubernetes #DevOps',alt=' '.join(k+' — '+v for k,v in lines),sources=['https://kubernetes.io/docs/reference/kubectl/generated/kubectl_'+src+'/'],lang='EN',section='Operations',kind='checklist',icons=['git','layers','search']))
post('Which context is active?',[['Check','Run kubectl config current-context.'],['Read','The command displays the current context name.'],['Compare','Match that name to the context in your runbook.']],'Check the context before a year-end change.','Two terminals look identical. Which one has the context you intended?\n\nBefore a change, run kubectl config current-context in the terminal you plan to use. Compare the name with your runbook. What else do you check before a rollout?','config_current-context')
post('Read the last container logs',[['Select','Choose the Pod and container you need.'],['Request','Run kubectl logs POD -c NAME --previous.'],['Review','Read the previous container instance logs if available.']],'Look for the last message before the restart.','A container restarted. The current logs show a clean startup. What happened just before it?\n\nTry kubectl logs POD -c NAME --previous with your Pod and container names. If the previous logs are available, what would you look for first?','logs')
post('Three outcomes of kubectl diff',[['Exit 0','The comparison found no differences.'],['Exit 1','The comparison found differences.'],['Above 1','kubectl or the diff tool failed.']],'Give a failed comparison its own CI result.','Would your pipeline treat a proposed change as a broken comparison?\n\nFor kubectl diff, exit code 1 means differences were found. A code above 1 signals an error. Give those cases separate messages so the next engineer knows whether to review a change or investigate a failure.','diff')
out[0]['sources']=['https://kubernetes.io/docs/reference/kubectl/quick-reference/']
Path('motion/copy.json').write_text(json.dumps(out))

