"""Motion Studio V5.0 / guided mini-tutorial worker. The original model pins are checked by voice.load."""
import numpy as np, wave, re, json, os, sys, time, subprocess as sp, traceback, hashlib
from pathlib import Path
import voice
from multiprocessing import Process
from piper import SynthesisConfig
def pronounce(text,lang):
 f=lang=='fr'
 items=[('PDF','P D F'),('GPU','G P U'),('LLM','L L M'),('SSD','S S D'),('SQL','S Q L'),('SQLite','ès ku elle laïte' if f else 'S Q L light'),('DuckDB','Duck D B'),('README','read me'),('DaemonSet','démone sette' if f else 'demon set'),('StatefulSet','steït foule sette' if f else 'stateful set'),('ReplicaSet','replica set'),('ResolvedRefs','resolved refs'),('IP','I P'),('GB','giga octets' if f else 'gigabytes'),('RAG','rag'),('subPath','seub passe' if f else 'sub path'),('subpath','seub passe' if f else 'sub path'),('DNS','D N S'),
 ('n8n','enne huit enne' if f else 'en eight en'),('CI','cé i' if f else 'C I'),('Qwen','Kouène' if f else 'Kwen'),('Ollama','O lama' if f else 'Oh llama'),('HTTP','H T T P'),('http','H T T P'),('UID','U I D'),('PC','P C'),('JSON','jé sonne' if f else 'jay son'),('Pod','pode' if f else 'pod'),('localhost','local host'),('scan.pdf','scanne point P D F' if f else 'scan dot P D F'),('report.txt','report point T X T' if f else 'report dot T X T'),('8180','huit mille cent quatre-vingts' if f else 'eighty one eighty'),('8181','huit mille cent quatre-vingt-un' if f else 'eighty one eighty one'),('502','cinq cent deux' if f else 'five oh two'),('PASS_01','passe zéro un' if f else 'pass zero one'),('03/04','zéro trois barre zéro quatre' if f else 'zero three slash zero four'),('31/04','trente et un barre zéro quatre' if f else 'thirty one slash zero four')]
 for k,v in items:text=re.sub(r'(?<!\w)'+re.escape(k)+r'(?!\w)',v,text)
 digit='zéro un deux trois quatre cinq six sept huit neuf'.split() if f else 'zero one two three four five six seven eight nine'.split()
 text=re.sub(r'\b0\d+\b',lambda m:' '.join(digit[int(c)] for c in m.group()),text)
 text=re.sub(r'\b([FRNBTPCDQMGAS])(\d+)\b',lambda m:m.group(1)+' '+' '.join(digit[int(c)] for c in m.group(2)),text)
 text=text.replace('“','').replace('”','').replace('«','').replace('»','').replace(' · ',', ').replace('_',' ')
 return voice.spoken(text,lang)
fs=22050
def adjust(u,ratio):
 if .994<ratio<1.006:return u
 data=sp.check_output(['ffmpeg','-nostdin','-v','error','-f','s16le','-ar',str(fs),'-ac','1','-i','pipe:0','-af','atempo='+str(round(ratio,6)),'-f','s16le','pipe:1'],input=u.tobytes())
 return np.frombuffer(data,dtype='<i2')
def work(lang):
 data=json.load(open('/code/selection.json',encoding='utf-8-sig'))
 model=voice.load(lang)
 global fs
 fs=model.config.sample_rate
 assert fs in (22050,44100)
 print('LOADED',lang,flush=True)
 start=time.time()
 cache={}
 for x in data:
  fn=x['id']+'-'+lang.upper()
  wav=Path(fn+'.wav');meta=Path(fn+'.json')
  if wav.is_file() and meta.is_file() and voice.js(meta)['sha256']==voice.sha(wav.read_bytes()):continue
  output=np.zeros(fs*300,dtype='<f4');cues=[];timings=[]
  for i,((a,b,h,shot,text),wait) in enumerate(zip(x[lang]['beats'],x['holds'])):
   lines=voice.pieces(text)
   assert ' '.join(lines)==text
   parts=[]
   for j,s in enumerate(lines):
    phrase=pronounce(s,lang)
    if phrase in cache:parts.append(cache[phrase]);continue
    tokens=[]
    rate=(.83 if lang=='en' else .925)-(.025 if s.endswith('?') else 0)+(.01 if j%2 else 0)
    for c in model.synthesize(phrase,syn_config=SynthesisConfig(length_scale=1/rate,noise_scale=.49,noise_w_scale=.41)):
     u=np.frombuffer(c.audio_int16_bytes,dtype='<i2')
     ix=np.flatnonzero(abs(u.astype('i4'))>115)
     if len(ix):
      if tokens:tokens.append(np.zeros(int(.135*fs),dtype='<i2'))
      tokens.append(u[max(0,ix[0]-int(.05*fs)):ix[-1]+int(.115*fs)])
    if not tokens:raise ValueError((fn,s))
    u=np.concatenate(tokens)
    if len(u)<.2*fs or len(u)>fs*max(9,len(phrase.split())*1.6):raise ValueError((fn,s,len(u)))
    if len(cache)>850:cache.pop(next(iter(cache)))
    cache[phrase]=u;parts.append(u)
   phase=(b-wait-a)*fs
   raw=sum(map(len,parts))
   slot=phase-int(fs*(.42+.32*(len(parts)-1)))
   rate=max(.93,raw/slot)
   if raw+int(.22*fs*len(parts))<=phase and rate>1:rate=1.
   if abs(rate-1)>.02:parts=[adjust(u,rate) for u in parts]
   total=sum(map(len,parts))
   if total>=phase-int(fs*.11*len(parts)):
    parts=[adjust(u,total/(phase-fs*.18*len(parts))) for u in parts];total=sum(map(len,parts))
   free=phase-total
   assert free>0
   gap=free/(len(parts)+.2)
   off=int(a*fs+min(gap*.42,fs*.32))
   pause=int(min(1.48*fs,(phase-total-(off-a*fs)-.13*fs)/max(1,len(parts)-1))) if len(parts)>1 else 0
   for s,u in zip(lines,parts):
    length=len(u)
    y=u.astype('f4')/32768
    rms=np.sqrt(np.mean(y*y))
    assert rms>.001,(fn,i,s)
    y*=min(.112/rms,4.0)
    y[:100]*=np.linspace(0,1,100);y[-380:]*=np.linspace(1.,0,380)
    output[off:off+length]=y
    cues.append([round(off/fs,4),round((off+length)/fs,4),s,i])
    off+=length+pause
   assert cues[-1][1]<=b-wait
   timings.append([a,b,wait,round(raw/fs,3),round(rate,3),round(total/fs,3)])
   print(fn,'shot',i+1,round(time.time()-start,1),'elapsed',flush=True)
  samples=(np.tanh(output*1.40)*30300).astype('<i2')
  with wave.open(fn+'.part','wb') as f:f.setparams((1,2,fs,0,'NONE','not compressed'));f.writeframes(samples.tobytes())
  os.replace(fn+'.part',wav)
  info=dict(id=fn,language=lang,seconds=300,sample_rate=fs,samples=len(samples),sha256=voice.sha(wav.read_bytes()),lines=cues,timing=timings,model=voice.M[lang][1],rms=round(float(np.sqrt(np.mean((samples.astype('f4')/32768)**2))),5))
  tmp=Path(fn+'.tmp');tmp.write_text(json.dumps(info,ensure_ascii=False),encoding='utf-8');os.replace(tmp,meta)
  print('READY',fn,info['rms'],len(cues),flush=True)
if __name__=='__main__':
 workers=[Process(target=work,args=(l,)) for l in (sys.argv[1:] or ['en','fr'])]
 for w in workers:w.start()
 for w in workers:w.join()
 assert not any(w.exitcode for w in workers)
 print('VOICE_BATCH_OK',flush=True)
