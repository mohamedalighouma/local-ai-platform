"""V3 two-language narration worker. Only local models. Content-addressed audio segments."""
import os,sys,hashlib,math,json,re,gc,time,wave
from pathlib import Path
import numpy as np

M={'en':('/en/en_US-norman-medium.onnx','b9739443232a80a59c7d18810dd856899bf16a7964725f5ab81ea49b1351cb71'),
   'fr':('/fr/fr_FR-tom-medium.onnx','bf65074ccdeeeeaa832e75edb1c0a513c01c9a972bdf085ff8a6e71ea234fd41')}
def sha(b):return hashlib.sha256(b).hexdigest()
def js(p):return json.loads(Path(p).read_text(encoding='utf-8-sig'))
def spoken(line,lang):
    fr=lang=='fr'
    for k,v in [('UIDs','U I D s'),('UID','U I D'),('RBAC','R bac'),('HTTP','H T T P'),('DNS','D N S'),('TCP','T C P'),('TLS','T L S'),('ID','I D'),('CSV','C S V'),('HTTPS','H T T P S'),('8081','huit mille quatre-vingt-un' if fr else 'eighty eighty one'),('8080','huit mille quatre-vingts' if fr else 'eighty eighty'),('80','quatre-vingts' if fr else 'eighty'),('EndpointSlices','end point slices'),('Kubernetes','kubernétisse' if fr else 'koo ber net ees'),('ConfigMaps','config maps'),('ConfigMap','config map'),('subPath','seub passe' if fr else 'sub path'),('configMapKeyRef','config map key ref'),('mountPath','mount path'),('volumeMounts','volume mounts'),('valueFrom','value from'),('JSON','jason' if fr else 'jay son'),('YAML','yamelle' if fr else 'yam el'),('CLI','C L I'),('CPU','C P U'),('API','A P I'),('AI','A I'),('IA','I A'),('env','E N V'),('URL','U R L'),('theme.COLOR','theme dot color' if not fr else 'thème point couleur'),('COLOR','color')]:
        line=re.sub(r'(?<!\w)'+re.escape(k)+r'(?!\w)',v,line)
    return line.replace('’',"'").replace('…',', ').replace(chr(96),'')
def pieces(s):
    return [t.strip() for t in re.split(r"(?<=[.!?])\s+(?=[A-ZÉÀÂÇÈÔÙÎÀÊŒ0-9«'])",s.strip()) if t.strip()]
def idx(lang,text):
    return sha((sha(Path(__file__).read_bytes())+lang+M[lang][1]+text).encode())[:24]
def load(lang):
    import onnxruntime as rt
    from piper_tts import PiperVoice
    conf={'en':'6c2db7f558a4a8deb9fe822583c1c5105f6c4e834dd0f9de8ad17a888ee9fe1d','fr':'2f7f885ad5a0aad802e3cc24e4f57239febdcb142b4876de5d238094674361cc'}
    if sha(Path(M[lang][0]+'.json').read_bytes())!=conf[lang]:raise ValueError('Voice settings changed')
    path,digest=M[lang]
    if sha(Path(path).read_bytes())!=digest:raise ValueError('Voice model mismatch')
    init=rt.InferenceSession.__init__
    def limited(self,path_or_bytes,sess_options=None,*a,**kw):
        cfg=sess_options or rt.SessionOptions()
        cfg.intra_op_num_threads=3;cfg.inter_op_num_threads=1
        cfg.add_session_config_entry('session.intra_op.allow_spinning','0')
        return init(self,path_or_bytes,cfg,*a,**kw)
    rt.InferenceSession.__init__=limited
    try:return PiperVoice.load(path)
    finally:rt.InferenceSession.__init__=init
def run(rows,langs,folder):
    from piper_tts import SynthesisConfig
    folder.mkdir(exist_ok=True)
    t0=time.monotonic()
    for lang in langs:
        todo=[]
        for i,r in enumerate(rows):
            key=idx(lang,r[lang]);p=folder/(key+'.wav');meta=p.with_suffix('.json')
            if meta.is_file():
                assert js(meta)['sha256']==sha(p.read_bytes())
                continue
            for loose in (p,Path(str(p)+'.tmp'),Path(str(meta)+'.tmp')):
                if loose.exists():loose.rename(folder/(loose.name+'.interrupted-'+str(time.time_ns())))
            todo.append((i,r[lang],p,meta))
        if not todo:
            print(lang,'all cached');continue
        model=load(lang);fs=model.config.sample_rate
        for i,txt,p,meta in todo:
            audio=[];timing=[]
            for j,line in enumerate(pieces(txt)):
                if not re.search(r'[a-zA-Z]',line):raise ValueError('Check text')
                rate=(.907 if lang=='en' else .976)+(.012 if j%2 else 0)-(.025 if line.endswith('?') else 0)
                units=[]
                for c in model.synthesize(spoken(line,lang),syn_config=SynthesisConfig(length_scale=1/rate,noise_scale=.52,noise_w_scale=.43)):
                    b=np.frombuffer(c.audio_int16_bytes,dtype='<i2')
                    ix=np.flatnonzero(abs(b.astype('i4'))>130)
                    if len(ix):
                        if units:units.append(np.zeros(int(.11*fs),dtype='<i2'))
                        units.append(b[max(0,ix[0]-int(.05*fs)):ix[-1]+int(.10*fs)])
                if not units:raise ValueError('Silent line')
                u=np.concatenate(units)
                if len(u)<.23*fs or len(u)>fs*max(8,len(line.split())*1.35):raise ValueError('Abnormal line '+line[:80])
                audio.append(u);timing.append([line,len(u)])
            raw=np.concatenate(audio)
            with wave.open(str(p)+'.tmp','wb') as f:
                f.setparams((1,2,fs,0,'NONE','not compressed'));f.writeframes(raw.tobytes())
            Path(str(p)+'.tmp').rename(p)
            temp=Path(str(meta)+'.tmp');temp.write_text(json.dumps(dict(sha256=sha(p.read_bytes()),rate=fs,lines=timing,language=lang,text=txt,model=M[lang][1]),ensure_ascii=False),encoding='utf8')
            temp.rename(meta)
            print(lang,i+1,p.stem,round(len(raw)/fs,2),'seconds',round(time.monotonic()-t0,1),'elapsed',flush=True)
        del model;gc.collect()
if __name__=='__main__':
    rows=js(sys.argv[1])
    if not isinstance(rows,list) or not 1<=len(rows)<=300:raise ValueError('Missing storyboard')
    run(rows,sys.argv[2:] or ['en','fr'],Path('cache'))
    print('SPEECH OK',len(rows))
