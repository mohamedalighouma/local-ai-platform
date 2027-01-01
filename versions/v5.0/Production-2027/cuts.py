"""Episode 11 portrait and silent social editions. Original timeline and illustrations."""
import sys,math,json,re,subprocess as sp,os
from pathlib import Path
from functools import lru_cache
import numpy as np
from PIL import Image,ImageDraw,ImageFont
import mini
D='#091627';WHITE='#f6faf8';M='#59efbe';A='#ffc46f';R='#ff887b';SLATE='#a7bed3';PAPER='#fff9eb';P='#1d3043';C='#256650'
src=Path(sys.argv[1]).resolve();out=Path(sys.argv[2]).resolve();out.mkdir(exist_ok=True,parents=True)
assets=src/'Studio'
@lru_cache(maxsize=100)
def font(z,k='b'):
 return ImageFont.truetype(str(assets/'fonts'/dict(b='DMSans_700Bold.ttf',m='DMMono_400Regular.ttf',t='BarlowCondensed_700Bold.ttf')[k]),z,layout_engine=ImageFont.Layout.BASIC)
def text(d,point,s,n,c,k='b',width=850,an='mm'):
 while font(n,k).getlength(s)>width:n-=1
 assert n>=20,(n,s)
 d.text(point,s,font=font(n,k),fill=c,anchor=an)
def box(d,b,c,r=25):d.rounded_rectangle(b,r,fill=c)
def ease(x):return 1-(1-min(1,max(0,x)))**3
def subs(lang):
 rows=[]
 for q in (src/(lang.lower()+'.srt')).read_text(encoding='utf8').strip().split('\n\n'):
  _,s,*words=q.splitlines();a,b=[mini._milliseconds(t)/1000-720 for t in s.split(' --> ')]
  if a>=0 and a<48.75:rows.append((a,b,words))
 assert rows and rows[-1][1]<=48.75
 return rows
@lru_cache(maxsize=8)
def robot(name):
 return Image.open(assets/'art'/('byte-'+name+'.webp')).convert('RGBA').resize((244,244),Image.Resampling.LANCZOS)
def layout(fr,social):
 L=lambda en,frs:frs if fr else en
 h=1350 if social else 1920
 y,x=np.mgrid[0:120,0:90]
 glow=np.exp(-((x-77)**2/1650+(y-20)**2/1320))
 im=Image.fromarray((np.array([8,20,37])+glow[:,:,None]*[12,37,41]).astype('uint8')).resize((1080,h),Image.Resampling.BICUBIC)
 dr=ImageDraw.Draw(im)
 for xx in range(10,1080,44):
  for yy in range(10,h,44):dr.ellipse((xx,yy,xx+2,yy+2),fill='#1d3448')
 top=77 if social else 144
 box(dr,(76,top-28,336,top+29),M)
 text(dr,(206,top),'ON-CALL LAB',31,D,'m')
 text(dr,(374,top),L('011   /   RELEASE CHECK','011   /   AVANT LIVRAISON'),30,M,'m',580,'lm')
 text(dr,(76,top+119),L('Would you ship it?','On déploie ?'),96,WHITE,'b',850,'lm')
 return im
def frame(base,t,fr,social,rows):
 L=lambda en,frs:frs if fr else en
 im=base.copy();d=ImageDraw.Draw(im)
 length=12 if social else 48.75;cut=5.1 if social else 24.25
 after=t>=cut;age=max(0,t-cut);first=t>=(1.15 if social else 10.65)
 top=268 if social else 391
 d.rounded_rectangle((78,top,966,top+119),23,fill=P,outline=M if first else '#38526c',width=3)
 text(d,(114,top+57),'GET  /preview',43,WHITE,'m',445,'lm')
 text(d,(919,top+57),'HTTP 200' if first else L('WAITING','EN ATTENTE'),47,M if first else A,'m',318,'rm')
 y=top+166+int(23*(1-ease(t/0.55)))
 box(d,(79,y+12,965,y+490),'#051322',24);box(d,(79,y,965,y+486),PAPER,23)
 for x in range(102,960,39):d.ellipse((x-10,y+476,x+10,y+497),fill='#051322')
 text(d,(129,y+67),L('TEST CART   /   17','PANIER TEST   /   17'),32,P,'m',565,'lm')
 text(d,(916,y+67),'r42',36,P,'m',180,'rm')
 for x in range(128,915,32):d.line((x,y+119,x+15,y+119),fill='#7c8b91',width=3)
 text(d,(129,y+180),L('Expected','Attendu'),49,P,'b',356,'lm')
 text(d,(917,y+180),L('€12.99','12,99 €'),58,P,'b',396,'rm')
 text(d,(129,y+278),L('Reported','Affiché'),49,P,'b',356,'lm')
 if after:
  text(d,(917,y+278),L('€0.00','0,00 €'),int(75+18*math.sin(math.pi*min(1,age/.6))),'#b2332b','b',388,'rm')
 else:text(d,(917,y+278),'?',78,'#876014','b',390,'rm')
 for i in range(141):
  bar=(i*17+2)%13
  if bar<9:d.rectangle((132+5*i,y+376,132+5*i+max(1,bar//2),y+430),fill='#13283c')
 scan=128+707*(.5+.5*math.sin(1.7*t))
 d.line((scan,y+364,scan,y+440),fill='#f24f3f',width=5)
 by=y+589
 if not after:
  status=L('Check the total','Vérifiez le montant') if first else L('Remember the price','Retenez le prix')
 else:status=L('Hold the release','Bloquez la version')
 text(d,(94,by),status,62,R if after else A,'b',649,'lm')
 text(d,(95,by+68),L('SIMULATION   /   NO CHARGE','SIMULATION   /   AUCUN DÉBIT'),29,SLATE,'m',622,'lm')
 b=robot('blink' if (t+.4)%4<.16 else 'panic' if after and age<2.8 else 'sus' if after else 'ask')
 im.paste(b,(730,by-104+int(7*math.sin(t*2.7))),b)
 if not social:
  lines=next((words for a,b,words in rows if a<=t<b),[])
  if lines:
   box(d,(66,1351,970,1551),'#102842',23)
   for i,line in enumerate(lines):text(d,(518,1450+(i-(len(lines)-1)/2)*62),line,49,WHITE,'b',834)
 end=1270 if social else 1665
 d.line((80,end-50,960,end-50),fill='#2d475d',width=7)
 d.line((80,end-50,80+880*t/length,end-50),fill=M if not after else R,width=7)
 text(d,(80,end),'Mohamed Ali Ghouma',33,WHITE,'b',535,'lm')
 text(d,(962,end),L('DEVOPS ENGINEER','INGÉNIEUR DEVOPS'),25,SLATE,'m',376,'rm')
 return im
def produce(lang,social):
 fr=lang=='FR';suffix='FR' if fr else 'EN-FR';length=12 if social else 48.75
 kind='LinkedIn' if social else 'Short'
 final=out/f'11-{kind}-{lang}.mp4';tmp=out/(final.stem+'.part.mp4')
 if final.exists():print('Preserved',final,flush=True);return
 rows=subs(lang);base=layout(fr,social)
 fps=20;cmd=['ffmpeg','-nostdin','-v','error','-y','-threads','2','-f','rawvideo','-pix_fmt','rgb24','-s','1080x'+str(base.height),'-r',str(fps),'-i','pipe:0']
 if not social:
  cmd+=['-threads','1','-ss','720','-t','48.75','-i',str(src/f'Episode-11-V5.0-{suffix}.mp4'),'-map','0:v','-map','1:a:0','-c:a','aac','-b:a','152k','-metadata:s:a:0','language='+('fra' if fr else 'eng')]
 cmd+=['-map_metadata','-1','-map_chapters','-1','-metadata','artist=Mohamed Ali Ghouma','-metadata','title='+('Le panier gratuit' if fr else 'The free cart'),'-filter_threads','1','-vf','format=yuv420p','-c:v','libx264','-preset','veryfast','-threads','3','-crf','17','-t',str(length),'-movflags','+faststart',str(tmp)]
 with sp.Popen(cmd,stdin=sp.PIPE) as p:
  try:
   for i in range(int(fps*length)):p.stdin.write(frame(base,i/fps,fr,social,rows).tobytes())
  finally:p.stdin.close()
  assert p.wait()==0
 log=sp.check_output(['ffmpeg','-nostdin','-v','error','-xerror','-threads','2','-i',tmp,'-progress','pipe:1','-f','null','-']).decode()
 assert int(re.findall(r'^frame=\s*(\d+)',log,re.M)[-1])==length*fps
 tmp.rename(final);print('Verified',final.name,length,'s',flush=True)
if __name__=='__main__':
 if 'sample' in sys.argv:
  for i,t in enumerate([2,15,26,38]):
   fr=i%2==1;social=i==0
   frame(layout(fr,social),t,fr,social,subs('FR' if fr else 'EN')).resize((486,608 if social else 864)).save(out/f'preview{i}.png')
 else:
  for social in (True,False):
   for lang in ['EN','FR']:produce(lang,social)
  if 'only-social' not in sys.argv:mini.make(src,out)
