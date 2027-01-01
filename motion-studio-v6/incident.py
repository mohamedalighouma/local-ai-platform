"""Executable story fixture. No sockets, credentials, subprocesses or Kubernetes client."""
import json,re
def boot(env):
    raw=env['PORT']
    if not re.fullmatch('[0-9]{1,5}',raw) or not 1<=int(raw)<=65535:
        return {'exit':1,'log':f'invalid port {raw!r}','port':None}
    return {'exit':None,'port':int(raw),'log':f'listening on {raw}'}
def health(proc,port):
    return 200 if proc['port']==port and proc['exit'] is None else 503
def merge(before,after,approver,passed):
    if approver!='Rin' or not passed:raise PermissionError('Missing human review or checks')
    if {k for k in before.keys()|after.keys() if before.get(k)!=after.get(k)}!={'PORT'}:raise ValueError('Unexpected diff')
    return after.copy()
def demo():
    old=dict(PORT='808O',image='beacon@story-revision-7')
    candidate={**old,'PORT':'8080'}
    previous=boot(old)
    assert previous['exit']==1 and '808O' in previous['log'] and health(previous,8080)==503
    passed=health(boot(candidate),8080)==200
    assert passed and health(boot(candidate),80)==503
    for actor,ok,data in [('Luma',True,candidate),('Rin',False,candidate),('Rin',True,{**candidate,'image':'changed'})]:
        try:merge(old,data,actor,ok)
        except (ValueError,PermissionError):continue
        raise AssertionError('unsafe story transition')
    accepted=merge(old,candidate,'Rin',passed)
    assert health(boot(accepted),8080)==200 and old['PORT']=='808O'
    return dict(test='offline story fixture',failed=previous,reviewed=accepted,simulatedHealth=200,rejectedCases=3)
if __name__=='__main__':print(json.dumps(demo(),indent=2))
