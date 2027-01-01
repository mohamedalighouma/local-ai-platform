"""V4.1. Bind each lesson to the exact offline experiment and calendar slot."""
from pathlib import Path
import hashlib,json,subprocess,re,sys,unicodedata,time,os
from check import validate,need,unique,digest
from voice import pieces
R=Path(__file__).resolve().parent
def read(p):return json.loads(Path(p).read_text(encoding="utf-8-sig"),object_pairs_hook=unique)
def encode(v):return (json.dumps(v,indent=2,ensure_ascii=False)+'\n').encode()
def sha(p):
    with open(p,'rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
def save(p,v):
    p=Path(p);tmp=p.with_name(p.name+'.stage-'+str(time.time_ns()))
    with tmp.open('xb') as f:
        f.write(encode(v));f.flush();os.fsync(f.fileno())
    tmp.replace(p)
def exactly(p,data):
    if p.exists():need(p.read_bytes()==data,'Unexpected change '+str(p));return
    tmp=p.with_name(p.name+'.init-'+str(time.time_ns()))
    tmp.write_bytes(data);tmp.rename(p)
def verify_tree(root,records):
    need(records,'missing record')
    for k,h in records.items():
        p=Path(k)
        need(not p.is_absolute() and '..' not in p.parts and '\\' not in k and sha(root/p)==h,'Unverified input '+k)
def lock_engine():
    lock=read(R/'engine.json')
    verify_tree(R,lock)
    return digest(lock)
def validate_story(c,s):
    validate(s)
    need(len(s)==80,'80 scenes required')
    need(len(c['chapters'])==10 and [z[0] for z in c['chapters']]==list(range(1,81,8)),'10 chapters')
    need(all(len(z)==3 and all(isinstance(t,str) and t.strip() and t.isprintable() for t in z[1:]) for z in c['chapters']),'chapter fields')
    need([str(i+1) for i,x in enumerate(s) if x['kind']=='quiz']==sorted(c['quiz'],key=int),'quiz ids')
    need(sorted((int(k)-1)//8 for k in c['quiz'])==list(range(10)),'quiz coverage')
    for key,q in c['quiz'].items():
        row=s[int(key)-1]
        need(len(q)==3 and isinstance(q[0],int) and 0<=q[0]<3,'answer '+key)
        for l,j in zip(('en','fr'),q[1:]):
            need(isinstance(j,int) and 0<j<len(pieces(row[l])),'quiz reveal '+key+' '+l)
    counts={}
    for l in ['en','fr']:
        counts[l]=sum(len(r[l].split()) for r in s)
        need(2800<=counts[l]<=4020,'review word budget '+l+' '+str(counts[l]))
        for i,r in enumerate(s,1):
            lines=pieces(r[l])
            need(2<=len(lines)<=10 and all(re.search('[a-zA-Z]',line) for line in lines),'Review sentence '+l+' '+str(i))
    need(len(set(i['kind'] for i in s))>=6,'variety')
    return counts
def prepare(id,author=False):
    need(re.fullmatch('0[1-9]|10',id),'id outside approved batch')
    p=R/'projects'/id
    names=['course.json','lesson.json','demo.py','lab.py','expected.json','sources.json']
    files={f:sha(p/f) for f in names}
    if not author:need(files==read(p/'review.json')['inputs'],'reviewed inputs changed')
    c=read(p/'course.json');s=read(p/'lesson.json');sources=read(p/'sources.json')
    need(sources and all(i.get('scope') and i['url'].startswith(('https://kubernetes.io/docs/','https://docs.python.org/3/','https://argo-cd.readthedocs.io/','https://docs.python.org/fr/','https://www.rfc-editor.org/')) for i in sources),'reference list')
    words=validate_story(c,s)
    c.update(story='lesson.json',duration=1800,creator='Mohamed Ali Ghouma',slot='class-2027-01-'+id)
    demo=subprocess.run([sys.executable,'-I','-B',p/'demo.py'],cwd=p,timeout=30,stdout=subprocess.PIPE,check=True)
    observed=json.loads(demo.stdout,object_pairs_hook=unique)
    need(observed and isinstance(observed,dict) and digest(observed)==digest(read(p/'expected.json')),'lab results changed')
    c['capture']={}
    for mode in ['summary','ledger','gateway']+[r['case'] for r in observed['records']]:
        stdout=subprocess.check_output([sys.executable,'-I','-B',p/'lab.py',mode],cwd=p,timeout=25,text=True)
        lines=stdout.splitlines()
        need(4<=len(lines)<=7 and all(len(row)<43 for row in lines),'terminal transcript')
        c['capture'][mode]=lines
    proof=dict(transcript=digest(c['capture']),slot=c['slot'],inputs=files,measurements=observed,sources=sources,words=words,scope='Offline teaching fixtures. No campaign approval or publication.')
    run=observed['gateway']
    need(run['direct']==run['fixed']==[200,'cart-v7'] and run['failed']==[503,'upstream-refused'] and run['cart_counts']==[1,2], 'gateway replay')
    for j,key,pos in [(74,'direct',0),(74,'failed',1),(76,'fixed',0)]:
        code,body=run[key]
        need(s[j]['items'][pos].split()[-2:]==[str(code),body],'gateway terminal changed')
    need('redémarrer l’application' in s[0]['fr'] and 'restart the application' in s[0]['en'],'opening mismatch')
    if author:
        exactly(p/'review.json',encode(dict(inputs=files,proof=digest(proof),slot=c['slot'])))
    else:need(read(p/'review.json')==dict(inputs=files,proof=digest(proof),slot=c['slot']),'proof binding changed')
    return c,s,proof
def fingerprints(s):
    return {l:[digest(' '.join(re.findall(r'\w+',unicodedata.normalize('NFKC',r[l]).casefold()))) for r in s] for l in ('en','fr')}
if __name__=='__main__':
    c,s,e=prepare(sys.argv[1],author='--bind' in sys.argv)
    print(c['slot'],c['name'],e['words'],len(e['measurements']),'lab groups',len(set(i['kind'] for i in s)),'layouts')

