"""Connect the verified lesson inputs to the measured local experiment."""
from pathlib import Path
import json,re,hashlib
import demo
from check import unique,validate,need,digest
from voice import spoken,pieces,M

PILOT='1518ab00b2079e63127c7f759b01516e95019169a0834a0677f2fe278214c4b1'
def hashfile(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def jsonfile(path,obj):
    with Path(path).open('x',encoding='utf-8') as f:json.dump(obj,f,ensure_ascii=False,indent=2)
def expected(proof):
    a,b,c=proof['cases']
    need(proof['service_port']==80 and proof['listener']==8080 and proof['served_paths']==['/color'],'check local listener')
    need([o['attempted'] for o in (a,b,c)]==[True,True,False],'held attempt')
    need([o['result'] for o in (a,b,c)]==['REFUSED','HTTP 200  coral','HOLD'],'actual response')
    need([o['target'] for o in (a,b,c)]==[8081,8080,8080] and c['listener'] is None,'test setup')
    need(proof['lines']==['APP 127.0.0.1:8080','80 -> 8081  REFUSED','80 -> 8080  HTTP 200  coral','NO LISTENER EVIDENCE  HOLD'],'terminal evidence')
    return {'front':proof['service_port'],'good':b['target'],'wrong':a['target'],'attempts':sum(int(t['attempted']) for t in (a,b,c)),'ok':len(proof['served_paths']),'hold':int(not c['attempted']),**{'log%d'%i:value for i,value in enumerate(proof['lines'])}}

def compile_case(raw,proof):
    need(hashlib.sha256(raw).hexdigest()==PILOT,'Unreviewed case. Recheck sources, lesson and demo before a new build.')
    doc=json.loads(raw,object_pairs_hook=unique)
    values=expected(proof);course=doc['course'];scenes=[];citations=[];say={}
    for idx,sc in enumerate(doc['scenes'],1):
        links=sc.pop('refs')
        need(links and set(links)<=doc['sources'].keys(),'unbound claim')
        def sub(t):
            t=re.sub(r'\{\{([a-z0-9_]+)\}\}',lambda m:str(values[m.group(1)]),t)
            need('{' not in t and '}' not in t,'unsolved field')
            return t
        row={k:sub(v) if k!='items' else [sub(t) for t in v] for k,v in sc.items()}
        for lang in ('en','fr'):
            for line in pieces(row[lang]):
                speech=spoken(line,lang)
                need(not re.search(r'(?<!\d)(?:8080|8081|80)(?!\d)',speech),'unspoken port')
                if speech!=line:say.setdefault(lang,[]).append(dict(scene=idx,text=line,speech=speech))
        citations.append(dict(scene=idx,keys=links,content_sha256=digest(row)))
        scenes.append(row)
    validate(scenes)
    need(len(set(s['kind'] for s in scenes))==len(scenes)==10,'ten designs')
    need(scenes[6]['items'][1:]==proof['lines'],'screen drift')
    need(scenes[5]['items'][course['quiz']['6'][0]]=='Point targetPort at 8080','incorrect answer')
    need(scenes[2]['items'][-2:]==['    port: 80','    targetPort: 8081'],'rule mismatch')
    return course,scenes,dict(sources=doc['sources'],scene_evidence=citations,experiment=proof,
        pronunciations=say,onnx_sha256={k:v[1] for k,v in M.items()},case_sha256=PILOT,
        demo_sha256=hashfile(Path(__file__).with_name('demo.py')),review_scope='Pinned bilingual script, official excerpts and reproduced loopback results. No live cluster or model approval.')
def build():
    c,s,e=compile_case(Path(__file__).with_name('case.json').read_bytes(),demo.run())
    jsonfile('course.json',c);jsonfile('lesson.json',s);jsonfile('evidence.json',e)
    print('Bound',len(s),'scenes and',len(e['sources']),'sources. Real GET and HOLD passed.')
if __name__=='__main__':build()
