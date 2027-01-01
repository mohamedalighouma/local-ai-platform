import os,json,wave,subprocess,hashlib,base64,re,sys,time
from pathlib import Path
import numpy as np
from piper_tts import PiperVoice, SynthesisConfig
m=Path('fr_FR-tom-medium.onnx')
sha=lambda a:hashlib.sha256(a.read_bytes()).hexdigest()
assert sha(m)=='bf65074ccdeeeeaa832e75edb1c0a513c01c9a972bdf085ff8a6e71ea234fd41' and sha(Path(str(m)+'.json'))=='2f7f885ad5a0aad802e3cc24e4f57239febdcb142b4876de5d238094674361cc'
voice=PiperVoice.load(str(m));fs=voice.config.sample_rate;assert fs==44100
data=json.loads(Path(sys.argv[1]).read_text(encoding='utf-8-sig'))
def say(s,rate):
 chunks=[]
 for c in voice.synthesize(s,syn_config=SynthesisConfig(length_scale=1/rate,noise_scale=.52,noise_w_scale=.43)):
  a=np.frombuffer(c.audio_int16_bytes,dtype=np.int16)
  active=np.flatnonzero(abs(a.astype(np.float32))>92)
  if len(active):
   a=a[max(0,active[0]-int(fs*.045)):active[-1]+int(fs*.082)]
  if chunks:chunks.append(np.zeros(int(fs*.142),np.int16))
  chunks.append(a)
 a=np.concatenate(chunks)
 if len(a)<fs*.20:raise ValueError("short")
 return a
start=time.time()
for ep,pairs in enumerate(data,1):
 if not pairs:continue
 out=sys.argv[2]+str(ep);res=Path(out+'.json')
 if res.is_file():raise RuntimeError('already done')
 audio=[];pos=0;marks=[];pad=np.zeros(round(.145*fs),np.int16)
 for n,(s,dur) in enumerate(pairs,1):
  speed=.995
  a=say(s,speed);actual=len(a)/fs
  ratio=actual/dur
  if ratio>1.085 or ratio<.83 and dur>1.3:
   speed=max(.945,min(1.132,ratio*.982))
   a2=say(s,speed)
   if abs(len(a2)/fs-dur)<abs(actual-dur):a=a2
   else:speed=.995
  audio.extend([pad,a]);pos+=len(pad)
  marks.append([pos,pos+len(a),speed,round(len(a)/(fs*dur),3)]);pos+=len(a)
 audio.append(pad);pos+=len(pad)
 with wave.open(out+'.wav','wb') as w:
  w.setparams((1,2,fs,0,'NONE','NONE'));w.writeframes(np.concatenate(audio).tobytes())
 p=Path(out+'.opus')
 subprocess.run(['ffmpeg','-loglevel','error','-nostdin','-threads','1','-i',out+'.wav','-c:a','libopus','-b:a','88k','-application','audio','-vbr','on','-y',str(p)],check=True)
 b=p.read_bytes()
 txt=base64.b64encode(b).decode()
 Path(out+'.b64.txt').write_text('\n'.join(txt[i:i+2048] for i in range(0,len(txt),2048))+'\n')
 meta={'n':ep,'sha':sha(p),'size':len(b),'marks':marks,'seconds':pos/fs,'rate':fs,'lines':(len(txt)+2047)//2048}
 res.write_text(json.dumps(meta))
 print('Ready',out,round(pos/fs,2),len(b),'elapsed',round(time.time()-start,1),flush=True)
