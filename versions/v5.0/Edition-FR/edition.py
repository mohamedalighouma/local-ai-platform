"""Motion Studio V5.0 • localized visual build, using the checked bilingual audio master."""
import os,subprocess as sp, json,sys,hashlib,time
from pathlib import Path
import picture_fr
from PIL import Image,ImageDraw
R=Path(__file__).resolve().parent
S=Path(os.environ.get('EPISODE_ROOT',R))
ref=S/'release'
read=lambda f:json.loads(f.read_bytes())
def sha(f):
 h=hashlib.sha256()
 with open(f,'rb') as stream:
  for block in iter(lambda:stream.read(2**20),b''):h.update(block)
 return h.hexdigest()
t=read(ref/'timing.json');c=read(S/'course.json');ev=read(ref/'evidence.json')
rows=read(S/'lesson.json');local=read(R/'screen-fr.json')
assert len(rows)==len(local)==len(t)==75
assert t[0]['begin']==0 and t[-1]['end']==1800
for i,r in enumerate(rows):
 assert len(local[i]['items'])==3 and set(local[i])=={'title','items','take'}
 assert t[i]['scene']==i+1 and (not i or t[i]['begin']==t[i-1]['end'])
 assert t[i]['type']==r['kind']
 r.update(local[i])
def shot(i):return picture_fr.Shot(i+1,rows[i],t[i],c,ev)
def test(out):
 out.mkdir(parents=True,exist_ok=True)
 grids=[Image.new('RGB',(480*3,270*5)) for _ in range(5)]
 for i in range(len(rows)):
  a=shot(i)
  for u in (0.01,.36,.70,.9):
   frame=a.frame(u*a.length)
   if u==.7:grids[i//15].paste(frame.resize((480,270)),((i%3)*480,(i%15//3)*270))
 for j,im in enumerate(grids):im.save(out/('check-%d.jpg'%j),quality=91)
 print("300 visual checks OK",flush=True)
def probe(f):
 return json.loads(sp.check_output(['ffprobe','-v','error','-show_format','-show_chapters','-show_streams','-of','json',f]))
def render(out,source):
 out.mkdir(exist_ok=True,parents=True)
 info=probe(source)
 assert len(info['chapters'])==15 and float(info['format']['duration'])==1800
 assert [a['tags']['language'] for a in info['streams'] if a['codec_type']=='audio']==['eng','fra']
 assert all(x['tags']['title']==c['chapters'][i][1] for i,x in enumerate(info['chapters']))
 inputs=[R/'edition.py',R/'screen-fr.json',R/'picture_fr.py',R/'topology_fr.py',R/'snippets.py',S/'course.json',S/'lesson.json',ref/'evidence.json',ref/'timing.json',*sorted((R/'fonts').glob('*.ttf')),*sorted((R/'art').glob('*.webp')),*sorted((R/'lab').glob('*.py')),R/'lab/replay.json']
 key=hashlib.sha256(''.join(sha(x) for x in inputs).encode()).hexdigest()
 tmp=out/('chapters-'+key[:12]);tmp.mkdir(exist_ok=True)
 clips=[];start=time.time()
 for j in range(15):
  clip=tmp/('%02d.mp4'%(j+1));clips.append(clip)
  if clip.exists() and int(probe(clip)['streams'][0]['nb_frames'])==2880:continue
  partial=clip.with_suffix('.part.mp4')
  cmd=['ffmpeg','-nostdin','-v','error','-y','-f','rawvideo','-s','1920x1080','-pix_fmt','rgb24','-r','12','-i','pipe:0','-an','-filter_threads','1','-vf','scale=out_color_matrix=bt709:flags=fast_bilinear,format=yuv420p,fps=24','-colorspace','bt709','-color_primaries','bt709','-color_trc','bt709','-c:v','libx264','-threads','3','-preset','superfast','-crf','18','-tune','animation','-bf','0','-refs','1','-g','144','-x264-params','scenecut=0:weightp=0:rc-lookahead=0:mbtree=0','-video_track_timescale','12000',partial]
  with sp.Popen(cmd,stdin=sp.PIPE) as p:
   try:
    for i in range(j*5,j*5+5):
     a=shot(i);nf=round(12*a.length)
     assert nf==12*a.length
     for k in range(nf):p.stdin.write(a.frame(k/12.).tobytes())
   finally:p.stdin.close()
   assert p.wait()==0
  assert int(probe(partial)['streams'][0]['nb_frames'])==2880
  partial.replace(clip)
  print('Chapter',j+1,'/ 15 verified.',round(time.time()-start,1),'s elapsed',flush=True)
 lst=tmp/'cuts.txt';lst.write_text(''.join('file '+f.name+'\n' for f in clips))
 meta=tmp/'chapters.txt';meta.write_text(';FFMETADATA1\n'+'\n'.join('[CHAPTER]\nTIMEBASE=1/1000\nSTART=%d\nEND=%d\ntitle=%s'%(i*120000,(i+1)*120000,x[2]) for i,x in enumerate(c['chapters']))+'\n',encoding='utf-8')
 part=out/'Episode-11-V5.0-FR.part.mp4';final=out/'Episode-11-V5.0-FR.mp4'
 sp.run(['ffmpeg','-v','error','-nostdin','-y','-f','concat','-safe','1','-i',lst,'-i',source,'-i',meta,'-map','0:v:0','-map','1:a:1','-map','1:a:0','-map','1:s:1','-map','1:s:0','-map_chapters','2','-metadata','title=On-Call Lab 011 | Bloquer une mise en production avant la première requête en échec','-metadata','artist=Mohamed Ali Ghouma','-metadata:s:v:0','language=fra','-c','copy','-disposition:a:0','default','-disposition:a:1','0','-disposition:s:0','0','-disposition:s:1','0','-movflags','+faststart',part],check=True)
 data=probe(part)
 assert [x['tags']['title'] for x in data['chapters']]==[x[2] for x in c['chapters']]
 assert int(data['streams'][0]['nb_frames'])==43200 and float(data['format']['duration'])==1800
 assert [q['tags']['language'] for q in data['streams'] if q['codec_type'] in ('audio','subtitle')]==['fra','eng','fra','eng']
 print('Decoding 43200 frames and both soundtracks',flush=True)
 sp.run(['ffmpeg','-v','error','-nostdin','-xerror','-threads','3','-i',part,'-map','0:v','-map','0:a','-f','null','-'],check=True)
 report=dict(file=final.name,sha256=sha(part),source_hash=sha(source),build=key,seconds=1800,frames=43200,chapters=15,scenes=75,language='fr',sound=['fra','eng'],subtitles=['fra','eng'],visual_tests=300,decode='passed',elapsed_seconds=round(time.time()-start,1))
 if final.exists():assert sha(final)==report['sha256'],'Prior export differs. Choose a fresh output folder.'
 part.replace(final)
 (out/'verified-fr.json').write_text(json.dumps(report,indent=2))
 print(report,flush=True)
if __name__=='__main__':
 out=Path(sys.argv[1]);test(out)
 if len(sys.argv)>2:render(out,Path(sys.argv[2]))
