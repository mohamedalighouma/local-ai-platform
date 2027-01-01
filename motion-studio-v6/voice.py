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
def readstory():
    return [s.split('|') for s in Path('story.txt').read_text(encoding='utf-8-sig').splitlines() if s.strip()]
def pronounce(s):
    for a,b in [('Rin','Rinn'),('Luma','Loo-ma'),('Sol,','Saul,'),('Git Ops','Git ops'),('Kubernetes','Coober netties'),('Prometheus','Pro mee thee us'),('Node Nine','node nine'),('Capital O','Capital oh')]:
        s=s.replace(a,b)
    return s
def load(name):
    p=Path('/existing' if name in ['norman','john'] else 'voices')/f'en_US-{name}-medium.onnx'
    if tuple(hashlib.sha256(Path(str(p)+ext).read_bytes()).hexdigest() for ext in ('','.json'))!=pins[name]:raise ValueError(name)
    init=rt.InferenceSession.__init__
    def limit(self,path_or_bytes,sess_options=None,*a,**kw):
        cfg=sess_options or rt.SessionOptions()
        cfg.intra_op_num_threads=2
        cfg.inter_op_num_threads=1
        cfg.add_session_config_entry('session.intra_op.allow_spinning','0')
        return init(self,path_or_bytes,cfg,*a,**kw)
    rt.InferenceSession.__init__=limit
    try:return PiperVoice.load(str(p))
    finally:rt.InferenceSession.__init__=init
def run():
    rows=readstory()
    outs=[None]*len(rows)
    for role,(name,pitch,speed) in roles.items():
        model=load(name)
        for i,(start,actor,mood,line) in enumerate(rows):
            if actor!=role:continue
            room=(float(rows[i+1][0]) if i+1<len(rows) else 298.)-float(start)-.33
            pace=speed*{'sad':1.09,'fear':.98,'joy':1.02,'shock':.96}.get(mood,1)
            audio=np.concatenate([v.audio_float_array for v in model.synthesize(pronounce(line),syn_config=SynthesisConfig(length_scale=pace,noise_scale=.55,noise_w_scale=.46))])
            hz=round(model.config.sample_rate*pitch)
            idx=np.where(abs(audio)>.009)[0]
            clip=audio[max(0,idx[0]-int(.05*hz)):idx[-1]+int(.10*hz)]
            tempo=max(1,len(clip)/hz/room)
            if tempo>1.3:raise ValueError((i,tempo))
            raw=subprocess.run(['ffmpeg','-loglevel','error','-threads','1','-filter_threads','1','-f','f32le','-ar',str(hz),'-i','-','-af',f'highpass=f=86,atempo={tempo:.4f}','-ar','24000','-f','f32le','-'],input=clip.astype('f').tobytes(),stdout=subprocess.PIPE,check=True)
            a=np.frombuffer(raw.stdout,'f')
            if len(a)/24000>room+.15:raise ValueError('line overlap')
            outs[i]=a
            print(i,actor,round(len(a)/24000,2),round(tempo,2),flush=True)
        del model
        gc.collect()
    mix=np.zeros(300*24000,dtype='f')
    cues=[]
    for row,a in zip(rows,outs):
        start,actor,mood,line=row
        offset=round(float(start)*24000)
        a=np.tanh(a*(.136/np.sqrt(np.mean(a*a))))
        mix[offset:offset+len(a)]=a
        cues.append(dict(t=float(start),end=round(float(start)+len(a)/24000,3),id=actor,mood=mood,text=line))
    out=Path('/out')
    (out/'cues.json').write_text(json.dumps(cues,indent=1))
    with wave.open(str(out/'dialogue.wav'),'wb') as w:
        w.setparams((1,2,24000,0,'NONE','NONE'))
        w.writeframes((mix*32700).astype('<i2').tobytes())
    print('READY',len(rows))
if __name__=='__main__':run()
