"""Offline screenwriting desk. No dependency on a server or a model for the approved outline."""
from pathlib import Path
import json,sys,datetime,re
root=Path(__file__).resolve().parent
def clock(s): return str(datetime.timedelta(seconds=int(s)))[2:] if s<3600 else str(datetime.timedelta(seconds=s))
def ledger():
    shots=[]
    for i,raw in enumerate((root/'shots.txt').read_text(encoding='utf-8-sig').splitlines()):
        t,loc,key,cast,z,action=raw.split('|')
        shots.append(dict(shot=i+1,t=float(t),set=loc,beat=key,blocking=cast,camera='push in' if float(z)>1 else 'pull out',action=action))
    lines=[]
    for raw in (root/'story.txt').read_text(encoding='utf-8-sig').splitlines():
        t,who,feeling,txt=raw.split('|')
        lines.append(dict(t=float(t),speaker=who,expression=feeling,line=txt))
    if shots[0]['t']!=0 or not all(a['t']<b['t'] for a,b in zip(shots,shots[1:])):raise ValueError('shot timing')
    if not all(a['t']<b['t'] for a,b in zip(lines,lines[1:])):raise ValueError('line timing')
    order=['alert','heat','pop','event','logs','bad','letter','diff','lock','patch','test','pass','review','approve','sync','roll','ready','monitor','zero']
    indices=[[s['beat'] for s in shots].index(beat) for beat in order]
    if indices!=sorted(indices):raise ValueError('incident sequence')
    for i,s in enumerate(shots):
        s['end']=shots[i+1]['t'] if i<len(shots)-1 else 300
        s['dialogue']=[q for q in lines if s['t']<=q['t']<s['end']]
        s['panel']=f"work/boards/{i+1:02d}.jpg"
    if sum(len(s['dialogue']) for s in shots)!=len(lines):raise ValueError('outside film')
    return shots
def screenplay():
    rows=ledger()
    folder=root/'docs'
    folder.mkdir(exist_ok=True)
    (folder/'episode.json').write_text(json.dumps(rows,ensure_ascii=False,indent=2),encoding='utf8')
    md=['# The CrashLoopBackOff Mystery','**The Kubernetes Adventures — Journey into the AI Cluster**  \nCreated by Mohamed Ali Ghouma · Episode 01 · English · 05:00']
    for s in rows:
        loc='EXT.' if s['set'] in ['city','harbor','tunnel'] else 'INT.'
        md.append(f"## {s['shot']:02d}   {clock(s['t'])}   {loc} {s['set'].upper()}   /   {s['camera'].upper()}")
        md.append(s['action'])
        for q in s['dialogue']:
            md.append(f"**{q['speaker'].upper()}**  ({q['expression']})  \n{q['line']}")
    (folder/'SCREENPLAY.md').write_text('\n\n'.join(md)+'\n',encoding='utf8')
    print(len(rows),'shots compiled')
def pitch(path):
    """Expand a writer's incident seed into an eight-beat pitch. Never schedules a render."""
    seed=json.loads(Path(path).read_text(encoding='utf8'))
    beats=['{keeper} needs {goal} before {deadline}.','{signal} interrupts the crew. Sol realizes who is at risk.',
      'Luma suspects {wrong}. Rin asks for the source. The answer is {gag}.',
      'The crew finds {symptom}. Pip asks what the message really means.',
      'Let the viewer spot {evidence} before the team connects it to {cause}.',
      'Luma can read the evidence. A person must decide whether to accept {proposal}.',
      'Show {test} in isolation. After review and merge, the GitOps controller reconciles the desired state. Verify {recovery}.',
      'The greeting returns. Now {hook}.']
    return '\n'.join(f'{i+1}. '+s.format_map(seed) for i,s in enumerate(beats))
def suggest(path,model):
    """Optional writer-initiated localhost only. Text suggestions never feed a production stage."""
    from urllib.request import build_opener,ProxyHandler,HTTPRedirectHandler,Request
    class NoRedirect(HTTPRedirectHandler):
        def redirect_request(self,*a):raise RuntimeError('No redirects')
    if not re.fullmatch('[a-zA-Z0-9._:/-]+',model):raise ValueError('model name')
    prompt='Draft short English cartoon dialogue. Do not invent technical claims or change the approval order. Keep the plot below. Return JSON with an array named lines, each having speaker and line.\n'+pitch(path)
    body=json.dumps(dict(model=model,prompt=prompt,format='json',stream=False,keep_alive=0,options=dict(num_thread=2,num_predict=800))).encode()
    client=build_opener(ProxyHandler({}),NoRedirect())
    rq=Request('http://127.0.0.1:11434/api/generate',data=body,headers={'Content-Type':'application/json'})
    with client.open(rq,timeout=180) as r: result=json.loads(json.load(r)['response'])
    if not isinstance(result.get('lines'),list):raise ValueError('invalid draft')
    for q in result['lines']:
        if not isinstance(q['line'],str) or not isinstance(q['speaker'],str):raise ValueError('invalid line')
    return json.dumps(result,ensure_ascii=False,indent=2)
if __name__=='__main__':
    args=sys.argv[1:]
    if args==['compile']:screenplay()
    elif len(args)==2 and args[0]=='outline':print(pitch(args[1]))
    elif len(args)==3 and args[0]=='suggest':print(suggest(*args[1:]))
    else:sys.exit('compile | outline seed.json | suggest seed.json installed-model')
