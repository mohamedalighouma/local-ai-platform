"""One local, four-speaker Arabic scene at a time. Supertonic 3, OpenRAIL-M."""
import os, json, re, hashlib, subprocess, sys, unicodedata, time
from pathlib import Path
import numpy as np
import onnxruntime as rt
MODELS=Path(os.environ.get("TEST_VOICE_PATH","/models"))
OUT=Path(os.environ.get("TEST_DUB_PATH","/out"))
SR=24000
STEPS=7
CAST={'Pip':'F3','Rin':'F2','Sol':'M1','Luma':'M4'}
def read(p):
    return json.loads(p.read_text(encoding="utf-8-sig"))
def clean(x):
    x=re.sub(r'([\u0600-\u06ff])(?=[A-Za-z])',r'\1 ',x)
    x=re.sub(r'([A-Za-z])(?=[\u0621-\u064a])',r'\1 ',x)
    x=unicodedata.normalize("NFKD",x.replace('ـ','')).translate(str.maketrans({'«':'"','»':'"','’':"'",'‘':"'",'“':'"','”':'"','…':'.','–':'-','—':'-','؛':',','_':' ','|':' ','/':' ','＋':'+',chr(96):' '}))
    x=re.sub(r'(?<![A-Za-z0-9])(?:vLLM|n8n|kagent|HolmesGPT|LangGraph|DevOps|GitOps|CrashLoopBackOff|ConfigMap|Qwen|A2A|kubectl|K8s|Ollama|RBAC|PromQL|PostgreSQL|FinOps|ChatGPT|ArgoCD|IoT|JSON|YAML|GPT|SLO|CI|CD|GPU|VRAM|CPU|API|UID|ID|AIOps|TTL|TLS|HTTP|LLM|AI|DNS|PR|URL|SQL|CLI|PVC|MCP|CRD|OOM|OOMKilled|KPI)(?![A-Za-z0-9])',
        lambda m:{'vLLM':'V L L M','n8n':'n eight n','kagent':'K agent','HolmesGPT':'Holmes G P T','LangGraph':'Lang Graph','DevOps':'Dev Ops','GitOps':'Git Ops','CrashLoopBackOff':'Crash Loop Back Off','ConfigMap':'Config Map','Qwen':'Quen','A2A':'A to A','kubectl':'kube control','K8s':'Kubernetes','Ollama':'Oh llama','RBAC':'R back','PromQL':'Prom Q L','PostgreSQL':'Postgres Q L','FinOps':'Fin Ops','ChatGPT':'Chat G P T','ArgoCD':'Argo C D','JSON':'Jason','YAML':'Yamel','AIOps':'A I Ops','VRAM':'V ram','OOMKilled':'Out of memory killed'}.get(m[0],' '.join(m[0])),x)
    return ' '.join(x.split())
class Engine:
    def __init__(self):
        cfg=read(MODELS/'onnx/tts.json')
        self.scale=cfg['ttl']['chunk_compress_factor']
        self.rate=cfg['ae']['sample_rate']
        self.frame=cfg['ae']['base_chunk_size']*self.scale
        self.channels=cfg['ttl']['latent_dim']*self.scale
        self.alphabet=read(MODELS/'onnx/unicode_indexer.json')
        self.styles={}
        self.models={}
        opts=rt.SessionOptions()
        opts.intra_op_num_threads=3
        opts.inter_op_num_threads=1
        opts.enable_mem_pattern=False
        opts.enable_cpu_mem_arena=False
        opts.add_session_config_entry('session.intra_op.allow_spinning','0')
        opts.log_severity_level=3
        for n in ('duration_predictor','text_encoder','vector_estimator','vocoder'):
            self.models[n]=rt.InferenceSession(str(MODELS/'onnx'/(n+'.onnx')),sess_options=opts,providers=['CPUExecutionProvider'])
    def model(self,name,**feeds):
        return self.models[name].run(None,feeds)[0]
    def style(self,voice):
        if voice not in self.styles:
            self.styles[voice]={k:np.array(v['data'],np.float32).reshape(v['dims']) for k,v in read(MODELS/'voice_styles'/(voice+'.json')).items() if k in ['style_dp','style_ttl']}
        return self.styles[voice]
    def render(self,words,voice,speed=1.,lang='ar',steps=STEPS,attempt=0):
        phrase=clean(words)
        if phrase[-1] not in '.!?؟,،': phrase+='.'
        s=('<'+lang+'>'+phrase+'</'+lang+'>').replace('<ar></ar>','')
        tokens=[self.alphabet[ord(u)] if ord(u)<len(self.alphabet) else -1 for u in s]
        tokens=np.array([[i if i>=0 else 2 for i in tokens]],dtype='int64')
        mask=np.ones((1,1,tokens.size),'f')
        style=self.style(voice)
        duration=float(self.model('duration_predictor',text_ids=tokens,text_mask=mask,style_dp=style['style_dp']).ravel()[0])/speed
        assert .13<duration<40,(phrase,duration)
        n=int(self.rate*duration)
        count=(n+self.frame-1)//self.frame
        code=self.model('text_encoder',text_ids=tokens,text_mask=mask,style_ttl=style['style_ttl'])
        rng=np.random.default_rng(int(hashlib.sha256((s+voice+str(attempt)).encode()).hexdigest()[:14],16))
        v=rng.standard_normal((1,self.channels,count),dtype=np.float32)
        params={'latent_mask':np.ones((1,1,count),'f'),'text_emb':code,'style_ttl':style['style_ttl'],'text_mask':mask,'total_step':np.array([steps],'f')}
        for i in range(steps):
            v=self.model('vector_estimator',noisy_latent=v,current_step=np.array([i],'f'),**params)
        a=self.model('vocoder',latent=v).ravel()[:n]
        assert np.isfinite(a).all()
        a=a-a.mean()
        live=np.flatnonzero(abs(a)>max(.005,.023*abs(a).max()))
        assert len(live)>150
        a=a[max(0,live[0]-int(.05*self.rate)):live[-1]+int(.10*self.rate)]
        a=np.interp(np.arange(0,len(a)-1,self.rate/SR),np.arange(len(a)),a).astype('f')
        return a

def digest(p):
    return hashlib.sha256(p.read_bytes()).hexdigest()
def decode(a,opts):
    data=subprocess.run(['ffmpeg','-hide_banner','-v','error','-nostdin','-threads','1','-filter_threads','1','-f','f32le','-ar',str(SR),'-ac','1','-i','-',*opts],input=a.astype('<f4').tobytes(),stdout=subprocess.PIPE,check=True)
    return data.stdout
def speak(e,q):
    msg=q['text']
    voice=CAST[q['id']]
    speed={'fear':.99,'joy':.974,'sad':.935,'angry':.99,'shock':.986}.get(q['mood'],.966)
    if q['id']=='Pip':speed+=.022
    count=len(msg.split())
    lang='ar' if re.search('[ء-ي]',msg) else 'en'
    # Synthesize the complete sentence in one pass. Keep Latin words in the sentence.
    failures=[]
    for attempt in range(4):
        try:
            if attempt==3 and count>=6:
                toks=msg.split()
                k=min(range(2,count-1),key=lambda j: abs(j-count/2)-(2 if toks[j-1][-1] in '؟.!،,' else 0))
                parts=[' '.join(toks[:k]),' '.join(toks[k:])]
                halves=[e.render(t,voice,speed,('ar' if re.search('[ء-ي]',t) else 'en'),steps=STEPS+1,attempt=3) for t in parts]
                a=np.concatenate((halves[0],np.zeros(2400,dtype='f'),halves[1]))
            else:
                a=e.render(msg,voice,speed,lang,steps=STEPS+attempt,attempt=attempt)
        except (AssertionError,ValueError) as err:
            failures.append(str(err))
            continue
        sec=len(a)/SR
        rms=float(np.sqrt(np.mean(a*a)))
        frames=a[:len(a)//1200*1200].reshape(-1,1200)
        audible=(np.mean(frames**2,axis=1)>.00002)
        span=max(map(len,(''.join('1' if x else '0' for x in audible)).split('1')))
        if .44<sec<24 and rms>.007 and audible.mean()>.35 and span<29 and sec>min(count*.118,4.0): break
    else: raise RuntimeError(('Check speech',msg,failures))
    a=np.tanh(a*(.136/rms))
    a[:240]*=np.linspace(0,1,240)
    a[-360:]*=np.linspace(1,0,360)
    q['voice']=voice
    q['speechInput']=clean(msg)
    q['speechAttempts']=attempt+1
    return a
def stage(sec,clips):
    assert len(clips)==24
    total=sum(map(len,clips))/SR
    # Pace the dialogue as a group without truncating speech, keeping some room for reactions.
    tempo=max(.86,min(1.33,total/158))
    if abs(tempo-1)>.03:
        clips=[np.frombuffer(decode(x,['-af',f'atempo={tempo:.5f}','-f','f32le','-']),'<f4') for x in clips]
    duration=sum(map(len,clips))/SR
    assert 85<duration<193, (duration,sec['title'])
    weights=[1.49 if k in (3,8,14,19,23) else .864 for k in range(24)]
    gap=(220-5-7-2.4-duration)/sum(weights)
    stereo=np.zeros(SR*220,'f')
    cur=5.
    for k,(q,a) in enumerate(zip(sec['lines'],clips)):
        start=round(cur*SR)
        stereo[start:start+len(a)]=a
        q['t']=round(start/SR,3)
        q['end']=round((start+len(a))/SR,3)
        cur+=len(a)/SR+weights[k]*gap+(7 if q['clue']=='QUIZ' else 0)
    assert abs(cur-217.6)<.01
    sec['talk']=round(duration,3)
    sec['speed']=round(tempo,3)
    return stereo

def main():
    records=read(Path('script.json'))
    assert len(records)==8
    OUT.mkdir(exist_ok=True)
    t0=time.monotonic()
    e=Engine()
    for i,sec in enumerate(records,1):
        p=OUT/f'{i}.opus'
        proof=OUT/f'{i}.json'
        if proof.exists() and p.exists():
            old=read(proof)
            assert old['sha']==digest(p) and [q['text'] for q in old['lines']]==[q['text'] for q in sec['lines']]
            continue
        speech=[]
        for j,q in enumerate(sec['lines']):
            speech.append(speak(e,q))
            if (j+1)%4==0:print('take',i,j+1,'of 24',round(time.monotonic()-t0,1),flush=True)
        a=stage(sec,speech)
        tmp=OUT/f'{i}.partial.opus'
        decode(a,['-af','highpass=f=73','-c:a','libopus','-b:a','48k','-frame_duration','20','-application','voip','-y',str(tmp)])
        tmp.replace(p)
        sec['sha']=digest(p)
        jt=OUT/f'{i}.new.json'
        jt.write_text(json.dumps(sec,ensure_ascii=False,indent=1),encoding='utf-8')
        jt.replace(proof)
        print('READY',i,sec['talk'],sec['speed'],p.stat().st_size,flush=True)
if __name__=='__main__':main()
