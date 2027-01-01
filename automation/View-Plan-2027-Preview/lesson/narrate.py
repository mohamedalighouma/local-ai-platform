"""Private, sequential voice test. Run in the pinned, locally installed offline image only."""
import subprocess as sp, json, hashlib, wave, gc
from pathlib import Path
import numpy as np
from piper_tts import PiperVoice, SynthesisConfig
def sha(f): return hashlib.sha256(f.read_bytes()).hexdigest()
F=48000
def run(args,data):
    return sp.check_output(['ffmpeg','-nostdin','-v','error','-y','-f','f32le','-ac','1','-ar',str(F),'-i','-',*args],input=np.array(data,'<f4').tobytes())
def make(lang,m,modelhash):
    if sha(m)!=modelhash:raise ValueError('voice changed')
    if Path(lang+'.wav').exists():raise FileExistsError(lang)
    voice=PiperVoice.load(str(m));fs=voice.config.sample_rate
    scenes=json.loads(Path('scenes.json').read_text(encoding='utf-8-sig'));cuts=[0]+np.cumsum([x[0] for x in scenes]).tolist();out=np.zeros(cuts[-1]*F,'f')
    parts=[x[1 if lang=='en' else 2] for x in scenes]
    if len(parts)!=14:raise ValueError()
    for i,line in enumerate(parts):
        def synth(rate):
            a=[]
            for c in voice.synthesize(line.replace('ConfigMap','config map').replace('subPath','sub path' if lang=='en' else 'seub passe').replace('env.', 'E N V.' if lang=='en' else 'E N V.'),syn_config=SynthesisConfig(length_scale=1/rate,noise_scale=.55,noise_w_scale=.49)):
                v=np.frombuffer(c.audio_int16_bytes,dtype='<i2').astype('f')/32768
                ix=np.flatnonzero(abs(v)>.004)
                if len(ix):
                    if a:a.append(np.zeros(round(.14*fs),'f'))
                    a.append(v[max(0,ix[0]-int(.05*fs)):ix[-1]+int(.10*fs)])
            a=np.concatenate(a)
            return np.interp(np.arange(0,len(a),fs/F),np.arange(len(a)),a)
        a=synth(.939);cap=(cuts[i+1]-cuts[i]-.39)*F
        if len(a)>cap*1.1:a=synth(min(1.115,len(a)/cap*.95))
        speed=max(len(a)/cap,1)
        if speed>1.18: raise ValueError([lang,i,len(a)/F,speed])
        if speed>1:
            a=np.frombuffer(run(['-af','atempo='+str(speed),'-f','f32le','-'],np.pad(a,(0,2600))),'<f4')
        start=round((cuts[i]+.18)*F)
        assert len(a)>1*F and start+len(a)<cuts[i+1]*F
        out[start:start+len(a)]=a
        print(lang,i,round(len(a)/F,3),round(speed,3),flush=True)
    run(['-af','highpass=f=64,loudnorm=I=-16:LRA=8:TP=-2,aresample=48000,apad,atrim=end_sample='+str(len(out))+'','-c:a','pcm_s16le',lang+'.wav'],out)
    sp.check_call(['ffmpeg','-nostdin','-v','error','-i',lang+'.wav','-c:a','libopus','-b:a','58k','-vbr','on',lang+'.opus'])
    import base64
    Path(lang+'Lesson.b64').write_bytes(base64.encodebytes(Path(lang+'.opus').read_bytes()))
    print(lang,sha(Path(lang+'.opus')),flush=True)
if __name__=='__main__':
    make('en',Path('/voices/en_US-norman-medium.onnx'),'b9739443232a80a59c7d18810dd856899bf16a7964725f5ab81ea49b1351cb71')
    gc.collect()
    make('fr',Path('/fr/fr_FR-tom-medium.onnx'),'bf65074ccdeeeeaa832e75edb1c0a513c01c9a972bdf085ff8a6e71ea234fd41')
