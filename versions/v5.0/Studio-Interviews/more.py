import os,sys,subprocess as sp, json,base64, time
from pathlib import Path
import numpy as np,wave
import voice
items=voice.js('/job/lines.json')
for name,lang in [('fr','fr'),('pitch-en','en'),('pitch-fr','fr')]:
 if name.startswith('pitch'):items=voice.js('/job/pron.json')
 voice.run(items,[lang],Path('cache'))
 segments=[];limits=[]
 for row in items:
  p=Path('cache')/voice.idx(lang,row[lang])
  meta=voice.js(p.with_suffix('.json'))
  with wave.open(str(p.with_suffix('.wav'))) as f:
   rate=f.getframerate()
   q=np.frombuffer(f.readframes(f.getnframes()),dtype='<i2')
  assert rate in [16000,22050,24000,44100,48000],rate
  pos=0
  for line,num in meta['lines']:
   if pos:segments.append(np.zeros(int(rate*.235),dtype='<i2'))
   segments.append(q[pos:pos+num]);pos+=num
  limits.append(sum(map(len,segments)))
  segments.append(np.zeros(int(rate*.45),dtype='<i2'))
 data=np.concatenate(segments)
 b=sp.check_output(['ffmpeg','-nostdin','-v','error','-f','s16le','-ar',str(rate),'-ac','1','-i','pipe:0','-c:a','libopus','-b:a','84k','-f','opus','pipe:1'],input=data.tobytes())
 for n,start in enumerate(range(0,len(b),820000)):
  Path(name+str(n)+'.txt').write_text(base64.b64encode(b[start:start+820000]).decode())
 info=dict(sha=voice.sha(b),parts=n+1,rate=rate,intervals=limits,pad=int(rate*.45))
 Path(name+'-meta.json').write_text(json.dumps(info))
 print('Ready',lang,n+1,info['sha'],round(limits[-1]/rate,1))
