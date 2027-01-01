"""On-Call Lab 013. English & French, measured quiz reveals and real lab responses."""
import sys,json,time,subprocess as sp,math,hashlib
from pathlib import Path
from PIL import Image,ImageDraw
from picture import tx,font,back,box,disk,byte,clamp,tint,ease,tick,M,A,B,V,C,WHT,SOFT,INK,PAPER,O,LINE,DEEP
import topology,verify
ROOT=Path(__file__).resolve().parent
def read(p):return json.loads(Path(p).read_text(encoding='utf8'))
story=read(ROOT/'lesson.json');course=read(ROOT/'course.json')
timing=read('mix/timing.json') if Path('mix/timing.json').is_file() else []
if not timing and 'sample' in sys.argv:
 timing=[dict(scene=i+1,begin=i*24,end=i*24+24,answer_en=13,answer_fr=13) for i in range(len(story))]
assert len(story)==len(timing)==75
labels=dict(story=('FIELD NOTES','CARNET'),trace=('TRACE','PARCOURS'),code=('JSON','JSON'),map=('INSPECT','INSPECTION'),compare=('COMPARE','COMPARAISON'),terminal=('LOCAL LAB','LABO LOCAL'),quiz=('YOUR TURN','À VOUS'))
accent=dict(story=A,trace=M,code=V,map=B,compare=B,terminal=M,quiz=A)
icons={2:('pod','pod','rack'),5:('plan','data','call'),16:('gate','trace','data'),35:('plan','copy','switch'),44:('data','copy','halt'),52:('call','data','scope'),60:('trace','switch','plan'),68:('plan','data','halt')}
def lin(d,x1,y,x2,c,w=4):
 if x2>x1:d.line((int(x1),y,int(x2),y),fill=c,width=w)
def record(im,x,y,s,r,label,col):
 d=ImageDraw.Draw(im)
 box(d,x,y,766,170,PAPER,PAPER,21)
 d.polygon([(x+42,y+37),(x+105,y+37),(x+130,y+62),(x+130,y+131),(x+42,y+131)],fill=INK)
 d.polygon([(x+104,y+37),(x+104,y+62),(x+130,y+62)],fill=col)
 for i in range(7): d.rectangle((x+79-5*(i%2),y+39+i*9,x+89-5*(i%2),y+44+i*9),fill=col)
 box(d,x+73,y+100,21,17,col,col,4)
 tx(d,x+166,y+56,label,26,'#374f65','m',fit=425)
 tx(d,x+162,y+108,s,52,INK,'b',fit=500)
 disk(d,x+693,y+85,32,'#175653');tick(d,x+693,y+84,True,M,15)
class Shot:
 def __init__(self,i,lang):
  self.i=i;self.n=i+1;self.lang=lang;self.fr=lang=='fr';fr=self.fr
  self.r=r=story[i];tm=timing[i];self.length=tm['end']-tm['begin']
  self.k=k=r['kind'];co=accent[k];self.co=co
  self.answer=tm.get('answer_'+lang,self.length*.68)
  self.items=its=r['fr_items' if fr else 'items']
  self.take=r['bilan' if fr else 'take']
  ch=i//5;self.base=im=back(co).copy();d=ImageDraw.Draw(im)
  box(d,87,55,285,58,M,M,29)
  tx(d,229,84,'ON-CALL LAB  013',27,INK,'m','mm')
  tx(d,413,84,('%02d  /  '%(ch+1))+course['chapters'][ch][1+int(fr)],34,SOFT,'b',fit=1020)
  tx(d,1829,84,labels[k][fr]+'    %02d / 75'%self.n,28,co,'m','rm',fit=410)
  tx(d,87,194,r['titre' if fr else 'title'],76,WHT,'b',fit=1735)
  for j in range(15):
   x=90+116*j;lin(d,x,267,x+105,M if j<ch else LINE,5)
  if k=='map':
   for j,x in enumerate((346,960,1574)):
    p=topology._sprite('0'+str(j+1),its[j],icons[self.n][j],(B,A,M)[j])
    im.paste(p,(x-250,316),p)
   for x in [528,1142]:
    lin(d,x,560,x+250,LINE,6)
    for dx in (64,128,192):d.line([(x+dx-12,550),(x+dx,560),(x+dx-12,570)],fill=SOFT,width=4)
  elif k in ('code','terminal'):
   box(d,90,329,1740,443,'#050f1d',LINE,28)
   for j,col in enumerate((C,A,M)):disk(d,140+j*36,376,10,col)
   tx(d,271,375,('release.json' if k=='code' else 'on-call-lab / 013'),29,SOFT,'m')
   tx(d,1778,375,('UTF-8' if k=='code' else ('HORS LIGNE' if fr else 'OFFLINE')),28,SOFT,'m','rm')
   lin(d,93,420,1827,LINE,2)
   if k=='terminal':
    case=r['case']
    if case!='tests':
     self.cmd='python verify.py '+case+(' --fr' if fr else '')
     self.rc,self.line=verify.report(case,fr)
    else:self.cmd='python -m unittest -v';self.rc,self.line=0,'Ran 6 tests    /    OK'
  elif self.n==1:
   tx(d,1456,705,its[2],44,A,'b','mm',fit=644)
  elif k=='compare':
   for j in range(2):
    x=90+j*890
    box(d,x,344,850,300,O,LINE,30)
    col=(B,V)[j];box(d,x+45,388,82,52,col,col,14)
    tx(d,x+86,414,'AB'[j],34,INK,'m','mm')
    tx(d,x+425,533,its[j],66,WHT,'b','mm',fit=776)
    for h in range(13):lin(d,x+485+24*h,411,x+496+24*h,LINE,6)
   tx(d,960,733,its[2],55,co,'b','mm',fit=1560)
  elif k=='trace':
   lin(d,314,496,1606,LINE,9)
   for j,x in enumerate((314,960,1606)):
    disk(d,x,496,82,LINE);disk(d,x,496,75,O)
    tx(d,x,496,'%02d'%(j+1),55,(B,V,M)[j],'m','mm')
    tx(d,x,676,its[j],48,WHT,'b','mm',fit=554)
  elif k in ('story','quiz'):
   for j in range(3):
    y=336+154*j
    box(d,97,y,1171,130,O,LINE,23)
    tx(d,245,y+65,its[j],49,WHT,'b','lm',fit=940)
   if k=='quiz' and self.n==69:tx(d,1565,763,'CASE 3 SUR 3' if fr else 'BOX 3 OF 3',30,A,'m','mm')
  else:raise ValueError(k)
  if k!='quiz':self.footer(im,self.take,co)
 def footer(self,im,msg,col):
  d=ImageDraw.Draw(im)
  box(d,90,829,1740,111,'#102339','#264158',20)
  box(d,90,843,8,83,col,col,4)
  tx(d,139,884,msg,44,col,'b',fit=1640)
 def frame(self,t):
  n=self.n;im=self.base.copy();d=ImageDraw.Draw(im);k=self.k;c=self.co;fr=self.fr
  u=clamp(t/self.length);x=90+116*(self.i//5)
  lin(d,x,267,x+105*((self.i%5)+u)/5,M,5)
  j=min(2,int(3.35*u))
  if k=='map':
   for a,x in enumerate((528,1142)):
    v=clamp((u-.12-.35*a)*4.3)
    if v:
     lin(d,x,560,x+250*v,M,4)
     for r,c1 in [(15,'#185d5d'),(9,M),(4,WHT)]:disk(d,x+250*v,560,r,c1)
   x=346+614*j;w=88+20*math.sin(3*t);lin(d,x-w,788,x+w,M,6)
  elif k=='trace':
   x=314+1292*clamp((u-.09)/.73)
   for start in [400,1046]:lin(d,start,496,min(x,start+474),M,7)
   for a in range(3):
    x0=314+646*a
    if x>=x0:
     d.ellipse((x0-85,411,x0+85,581),outline=M,width=6)
     if a==2 or x<x0+646:
      y=356+math.sin(3*t)*6;d.polygon([(x0-15,y),(x0+15,y),(x0,y+18)],fill=A)
   if min(abs(x-p) for p in (314,960,1606))>90:disk(d,x,496,10,WHT)
  elif k=='compare':
   for a in range(2):
    x=90+890*a
    if j in (a,2):
     col=(B,V)[a]
     box(d,x,344,850,300,None,col,30,4)
     lin(d,x+485,411,x+485+300*ease((u-a*.3)*4),col,6)
   if j==2:
    w=235*ease((u-.59)*6);lin(d,960-w,786,960+w,M,6)
  elif n==1:
   for a in range(2):
    v=ease((t+.26-.76*a)/1.1)
    if v:record(im,round(138-160*(1-v)),347+a*222,self.items[a],a,('Espace ' if fr else 'Workspace ')+'AB'[a],(B,A)[a])
   byte(im,1456,499,381,t,'ask' if u<.42 else 'panic')
   if u>.47:
    x=949;y=430
    box(d,x,y-23,210,46,C,C,20)
    tx(d,x+105,y,'?' if u<.65 else ('PROPOSÉ' if fr else 'PROPOSED'),25,INK,'m','mm')
  elif k in ('story','quiz'):
   quiz=k=='quiz';reveal=quiz and t>=self.answer
   for a in range(3):
    hot=(reveal and a==self.r['answer']) if quiz else a==j
    y=336+154*a
    color=(M if quiz else c) if hot else SOFT
    disk(d,168,y+65,35,color if hot else LINE)
    tx(d,168,y+65,'ABC'[a] if quiz else str(a+1),35,INK if hot else WHT,'m','mm')
    if hot:box(d,97,y,1171,130,None,color,23,4)
    if quiz and hot:tick(d,1211,y+65,True,M,17)
   byte(im,1565,546,405,t,('joy' if reveal else 'ask') if quiz else ('sus' if j==1 else 'calm' if j==0 else 'joy'))
   if quiz:
    self.footer(im,self.take if reveal else ('Faites votre choix avant la réponse.' if fr else 'Choose an answer before the reveal.'),M if reveal else A)
    lin(d,105,939,105+1710*min(1,t/self.answer),M if reveal else A,4)
  elif k=='code':
   for a,s in enumerate(self.items):
    y=482+101*a;tx(d,157,y,'0'+str(a+1),29,SOFT,'m')
    v=clamp((u-(0,.075,.22)[a])/.12)
    if v:
     text=s[:max(1,math.ceil(len(s)*v))];tx(d,240+(a>0)*72,y,text,54,(V,B,M)[a],'m',fit=1425)
     if a==j:
      ln=font(54,'m').getlength(text)
      lin(d,240+(a>0)*72,y+43,240+(a>0)*72+ln,A,5)
   if n==12 and u>.58:
    sx=312+font(54,'m').getlength(self.items[1])
    tx(d,sx,583,',',54,C,'m')
    tx(d,sx+90,583,'virgule manquante' if fr else 'missing comma',37,C,fit=800)
  elif k=='terminal':
   cmd=self.cmd[:math.ceil(len(self.cmd)*clamp(t/3.15))]
   tx(d,147,497,'>',52,M,'m')
   tx(d,213,497,cmd,49,WHT,'m',fit=1543)
   if t<3.6 and int(t*3)%2==0:
    cursor=220+font(49,'m').getlength(cmd);box(d,cursor,474,17,48,M,M,2)
   if t>=4:
    col=C if self.rc else M
    tx(d,146,606,self.line,48,col,'m',fit=1620)
    if u>.43:
     box(d,142,677,190,57,col,col,11)
     tx(d,237,705,'exit '+str(self.rc),32,INK,'m','mm')
     tx(d,374,705,self.items[2],39,SOFT,'b',fit=1350)
  return im
def check():
 print('Checking the lab and 150 localized scenes',flush=True)
 sp.run([sys.executable,'-B','-m','unittest','-v'],cwd=ROOT,check=True)
 assert sum(r['kind']=='quiz' for r in story)==10
 assert [t['begin'] for t in timing[::5]]==list(range(0,1800,120))
 assert timing[-1]['end']==1800
 sample='sample' in sys.argv
 if not sample:
  mix=Path('mix')
  for f,h in read(mix/'sound.json').items():
   assert hashlib.sha256(((ROOT if f in ('story','config') else mix)/({'story':'lesson.json','config':'course.json'}.get(f,f))).read_bytes()).hexdigest()==h,f
  Path('/out/013/Proofs').mkdir(exist_ok=True,parents=True)
 for lang in ['en','fr']:
  for i,r in enumerate(story):
   a=Shot(i,lang)
   if r['kind']=='quiz' and not sample:assert 0<timing[i]['answer_'+lang]<a.length-.5
   for t in (0.,.37*a.length,.87*a.length):
    img=a.frame(t)
    assert img.size==(1920,1080) and img.mode=='RGB'
   if i in (0,1,3,11,21,22,24,37,43,60,74):
    dst=Path('batch-media') if sample else Path('/out/013/Proofs')
    img.resize((864,486),Image.Resampling.LANCZOS).save(dst/f'{lang}-{i+1:02d}.jpg',quality=93)
 print('450 frames checked',flush=True)
if __name__=='__main__':
 check()
 if not ('check' in sys.argv or 'sample' in sys.argv):
  import encode
  encode.run(Shot,story,course,timing)
