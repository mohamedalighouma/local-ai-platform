"""One local Piper model at a time. Never reads a cluster or changes previous editions."""
import os,sys,hashlib,json,gc,time,subprocess,wave
from pathlib import Path
import numpy as np
import onnxruntime as rt
try: from piper import PiperVoice,SynthesisConfig
except ImportError: from piper_tts import PiperVoice,SynthesisConfig
rt.set_seed(601)
pins={
'norman':('b9739443232a80a59c7d18810dd856899bf16a7964725f5ab81ea49b1351cb71','6c2db7f558a4a8deb9fe822583c1c5105f6c4e834dd0f9de8ad17a888ee9fe1d'),
'john':('789c6c875726e627ddee93d51d8727859abe9c091c3d141591f4b83c2072e988','af60f177b6b550f3d7a302720c0fb89e7f94a82b5dca464775ef63b1c69ba09a'),
'kristin':('5849957f929cbf720c258f8458692d6103fff2f0e3d3b19c8259474bb06a18d4','5681426d4aead22195de70531eeeeddb46493cfaffc5764b2ea3db73428b651c'),
'ljspeech':('6f52a751e2349abe7a76735eb09dc1875298c77ea2342ffd2fef79ff81b87f22','141d612cc0a95ed7efc1ca936b845c2364967f2e9217c5dbfcf69fc4d6c65860')}
roles={'Pip':('ljspeech',1.22,1.22),'Sol':('norman',1.02,1.10),'Rin':('kristin',1.0,1.06),'Luma':('john',1.115,1.14)}
def load(name):
    p=Path('/existing' if name in ['norman','john'] else "/extra")/f'en_US-{name}-medium.onnx'
    if tuple(hashlib.sha256(Path(str(p)+ext).read_bytes()).hexdigest() for ext in ('','.json'))!=pins[name]:raise ValueError(name)
    init=rt.InferenceSession.__init__
    def limit(self,path_or_bytes,sess_options=None,*a,**kw):
        cfg=sess_options or rt.SessionOptions()
        cfg.intra_op_num_threads=3
        cfg.inter_op_num_threads=1
        cfg.add_session_config_entry('session.intra_op.allow_spinning','0')
        return init(self,path_or_bytes,cfg,*a,**kw)
    rt.InferenceSession.__init__=limit
    try:return PiperVoice.load(str(p))
    finally:rt.InferenceSession.__init__=init
import re
def say(line):
    s=line.replace('CI/CD','C I, C D').replace('CI and CD','C I and C D').replace('kagent','kay agent').replace('HolmesGPT','Holmes G P T').replace('Kubernetes','Coober netties').replace('GitOps','Git ops').replace('DevOps','Dev ops').replace('vLLM','vee ell ell em').replace('LangGraph','Lang graph').replace('A2A','A to A').replace('n8n','n eight n').replace('RBAC','R back').replace('Ollama','Oh llama').replace('Luma','Looma').replace('Qwen','Quen').replace('CrashLoopBackOff','crash loop back off').replace('ConfigMap','config map').replace('kubectl','kube control').replace('FinOps','fin ops').replace('Backstage','Back stage').replace('kubelet','kube let').replace('Argo CD','Argo C D').replace('VRAM','V ram').replace('YAML','yam el')
    s=re.sub(r'\b(API|MCP|CI|CD|GPU|CPU|SLO|TTL|DNS|UID|HTTP|SLA|SQL|GPT|AI|LLM|PR|URL|ID|KPI|JSONL|TTS|PID|RBAC)\b',lambda m:' '.join(m[0]),s)
    s=re.sub(r'\bSol\b','Saul',s)
    return s
def speak(actor,mood,line,model):
    name,pitch,speed=roles[actor]
    pace=speed*{'sad':1.065,'fear':1.00,'joy':1.015,'shock':.986}.get(mood,1)
    cfg=SynthesisConfig(length_scale=pace,noise_scale=.49,noise_w_scale=.42)
    audio=np.concatenate([v.audio_float_array for v in model.synthesize(say(line),syn_config=cfg)])
    hz=round(model.config.sample_rate*pitch)
    idx=np.where(abs(audio)>.011)[0]
    clip=audio[max(0,idx[0]-int(.05*hz)):idx[-1]+int(.10*hz)]
    a=np.interp(np.arange(0,len(clip)-1,hz/24000),np.arange(len(clip)),clip).astype('f')
    a=np.tanh(a*(.136/np.sqrt(np.mean(a*a))))
    assert .6 < len(a)/24000 < 22,(actor,line,len(a))
    return a
def production():
    out=Path('/out')
    sections=json.loads(Path('script.json').read_text(encoding='utf-8-sig'))
    assert len(sections)==8
    for i,sec in enumerate(sections):
        chapter=i+1
        dest=out/f'{chapter}.opus'
        if dest.exists() and (out/f'{chapter}.json').exists():
            prev=json.loads((out/f'{chapter}.json').read_text())
            if prev['sha']==hashlib.sha256(dest.read_bytes()).hexdigest() and [q['text'] for q in prev['lines']]==[q['text'] for q in sec['lines']]:continue
            raise ValueError('Mismatched cache')
        samples=[None]*24
        assert len(sec['lines'])==24
        for actor,(name,pitch,speed) in roles.items():
            model=load(name)
            for k,q in enumerate(sec['lines']):
                if q['id']!=actor:continue
                samples[k]=speak(actor,q['mood'],q['text'],model)
            del model
            gc.collect()
            print('voiced',chapter,actor,flush=True)
        durations=[len(a)/24000 for a in samples]
        total=sum(durations)
        # 220 s includes a five-second visual prelude and a prediction break.
        tempo=min(1.35,max(.93,total/175))
        if total/tempo>190:raise ValueError((total,tempo))
        audio=np.zeros(220*24000,dtype='f')
        fin=[]
        for a in samples:
            if abs(tempo-1)>.023:
                v=subprocess.run(['ffmpeg','-v','error','-threads','1','-filter_threads','1','-f','f32le','-ar','24000','-i','-','-af','atempo='+str(round(tempo,5)),'-f','f32le','-'],input=a.tobytes(),stdout=subprocess.PIPE,check=True)
                a=np.frombuffer(v.stdout,'f')
            fin.append(a)
        durations=[len(a)/24000 for a in fin]
        extra=220-5-7-sum(durations)-2.5
        weights=[1.54 if k in (3,8,14,19,23) else .83 for k in range(24)]
        cur=5.
        for k,q in enumerate(sec['lines']):
            q['t']=round(cur,3)
            q['end']=round(cur+durations[k],3)
            pos=int(cur*24000)
            audio[pos:pos+len(fin[k])]=fin[k]
            cur+=durations[k]+extra*weights[k]/sum(weights)
            if q['clue']=='QUIZ':cur+=7.
        assert 217.45<cur<217.6
        sec['speed']=round(tempo,3)
        sec['talk']=round(sum(durations),3)
        tmp=out/f'{chapter}.new.opus'
        subprocess.run(['ffmpeg','-y','-loglevel','error','-threads','1','-filter_threads','1','-f','f32le','-ar','24000','-i','-','-af','highpass=f=82','-c:a','libopus','-b:a','30k','-frame_duration','40','-application','voip',str(tmp)],input=audio.tobytes(),check=True)
        tmp.replace(dest)
        sec['sha']=hashlib.sha256(dest.read_bytes()).hexdigest()
        (out/f'{chapter}.json').write_text(json.dumps(sec,ensure_ascii=True,indent=1))
        print('READY',chapter,sec['talk'],sec['speed'],dest.stat().st_size,flush=True)
if __name__=='__main__':production()
