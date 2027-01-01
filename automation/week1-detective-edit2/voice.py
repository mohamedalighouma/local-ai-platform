import os,json,wave,subprocess,hashlib,base64,re,sys,time
from pathlib import Path
import numpy as np
from piper_tts import PiperVoice, SynthesisConfig
m=Path('/voices/en_US-norman-medium.onnx')
assert hashlib.sha256(m.read_bytes()).hexdigest()=='b9739443232a80a59c7d18810dd856899bf16a7964725f5ab81ea49b1351cb71'
voice=PiperVoice.load(str(m))
fs=voice.config.sample_rate
os.chdir('/lab')
def say(s,rate):
 s=s.replace('Byte','Bite').replace('Qwen three','Kwen three').replace('Qwen','Kwen').replace('Ollama','Oh-lah-mah').replace('F zero','eff zero').replace('F thirteen','eff thirteen').replace(' P D F',' pee dee eff').replace('Python three point ten','Python three point ten').replace('enum','ee-num')
 chunks=[]
 for c in voice.synthesize(s,syn_config=SynthesisConfig(length_scale=1/rate,noise_scale=.55,noise_w_scale=.53)):
  a=np.frombuffer(c.audio_int16_bytes,dtype=np.int16)
  active=np.flatnonzero(abs(a.astype(float))>165)
  if len(active):
   a=a[max(0,active[0]-int(fs*.05)):active[-1]+int(fs*.115)]
  if chunks:chunks.append(np.zeros(int(fs*.185),np.int16))
  chunks.append(a)
 return np.concatenate(chunks)
def build(i,scenes):
 audio=[];pos=0;marks=[]
 def add(x):
  nonlocal pos
  if isinstance(x,float):x=np.zeros(round(fs*x),np.int16)
  audio.append(x);pos+=len(x)
 for j,(kind,title,*lines) in enumerate(scenes):
  start=pos;add(.18 if j else .115)
  words=[]
  for k,s in enumerate(lines):
   a=say(s, (.948 if s.endswith('?') else [.985,.958,.988,.972][(j+k)%4]))
   before=pos;add(a)
   words.append([s,before/fs,pos/fs])
   if k<len(lines)-1:add(.21)
  add(3.25 if kind.startswith('q') and len(kind)==2 else (1.05 if j==len(scenes)-1 else .29))
  marks.append([kind,title,start/fs,pos/fs,words])
 with wave.open(str(i)+'.wav','wb') as w:
  w.setparams((1,2,fs,0,'NONE','NONE'));w.writeframes(np.concatenate(audio).tobytes())
 p=str(i)+'.opus'
 subprocess.run(['ffmpeg','-loglevel','error','-nostdin','-threads','1','-i',str(i)+'.wav','-c:a','libopus','-b:a','68k','-application','audio','-vbr','on','-y',p],check=True)
 data=Path(p).read_bytes()
 txt=base64.b64encode(data).decode()
 Path(p+'.txt').write_text('\n'.join(txt[i:i+2048] for i in range(0,len(txt),2048))+'\n')
 meta={'n':i,'sha':hashlib.sha256(data).hexdigest(),'size':len(data),'marks':marks,'seconds':pos/fs}
 Path(str(i)+'.json').write_text(json.dumps(meta))
 print('Ready',i,round(pos/fs,2),len(data),flush=True)
for seg in Path(sys.argv[1]).read_text(encoding='utf-8-sig').strip().split('#'):
 if not seg.strip():continue
 first,*scenes=seg.strip().splitlines();i=int(first.split('|')[0])
 build(i,[x.split('|') for x in scenes if x])
