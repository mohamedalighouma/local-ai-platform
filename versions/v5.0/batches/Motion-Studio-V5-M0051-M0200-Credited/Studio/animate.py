"""Motion Studio V5.0 • mini-series motion compositor, ASS vector layers and spoken captions."""
from pathlib import Path
import math,re,os,json,time,sys,hashlib,traceback
import picture as V
from functools import lru_cache
from PIL import ImageFont
D=Path(__file__).parent
ink='#091727'; white=V.WHT; soft='#BED6E7'; navy='#132E48'
colors={'red':V.C,'green':V.M,'blue':V.B,'gold':V.A}
faces=['DM Sans','DM Mono','Barlow Condensed']
def rgb(c):return '&H'+c[5:7]+c[3:5]+c[1:3]+'&'
def clock(x):
 n=round(x*100);return f'{n//360000}:{n//6000%60:02}:{n//100%60:02}.{n%100:02}'
def srtclock(x):
 n=round(x*1000);return f'00:{n//60000:02}:{n//1000%60:02},{n%1000:03}'
def mm(x):return f'{int(x)//60:02}:{int(x)%60:02}'
def rr(w,h,r):
 w=round(w);h=round(h);r=min(round(r),w//2,h//2);m=round(r*.45)
 return f'm {r} 0 l {w-r} 0 b {w-m} 0 {w} {m} {w} {r} l {w} {h-r} b {w} {h-m} {w-m} {h} {w-r} {h} l {r} {h} b {m} {h} 0 {h-m} 0 {h-r} l 0 {r} b 0 {m} {m} 0 {r} 0'
def pos(x,y):return r'\pos(%d,%d)'%(round(x),round(y))
def move(x,y,X,Y,t,u):return r'\move(%d,%d,%d,%d,%d,%d)'%(round(x),round(y),round(X),round(Y),round(t*1000),round(u*1000))
def floatin(x,y,d=16):return move(x,y+d,x,y,0,.32)
def fade(a=140,b=100):return r'\fad(%d,%d)'%(a,b)
@lru_cache(maxsize=16000)
def width(t,font=0):return V.font(100,('b','m','t')[font]).getlength(t)/100
def fit(t,size,xmax,face):return min(size,math.floor(xmax/max(.1,width(t,face))))
def clean(t):
 t=t.replace('{','(').replace('}',')').replace('→',' > ').replace('≠','!=').replace('✓','OK').replace('≤','<=').replace('≥','>=')
 return t.replace('…','...').replace('\u202f',' ').replace('—','–')
def split(text,lim):
 out=[];buf=''
 for word in text.split():
  q=(buf+' '+word).strip()
  if len(q)>lim and buf:out.append(buf);buf=word
  else:buf=q
 if buf:out.append(buf)
 return out
def cues(meta):
 items=[]
 for a,b,st,i in meta['lines']:
  ws=st.split();parts=[];cur=''
  for word in ws:
   tt=(cur+' '+word).strip()
   if cur and (len(tt)>49 or (len(cur)>24 and cur.endswith((',','?','!','.')))):parts.append(cur);cur=word
   else:cur=tt
  if cur:parts.append(cur)
  if len(parts)>1 and len(parts[-1])<10:
   p=parts[-2].split();tail=parts.pop()
   while len(tail)<17 and len(p)>3:tail=p.pop()+' '+tail
   parts[-1]=' '.join(p);parts.append(tail)
  weights=[max(13,len(l)) for l in parts]
  for j,t in enumerate(parts):
   start=a+(b-a)*sum(weights[:j])/sum(weights)
   end=a+(b-a)*sum(weights[:j+1])/sum(weights)
   items.append([start,end,t,i])
 return items
def wrap2(t,z,mx):
 if width(t)*z<=mx:return [t]
 words=t.split();opts=[[' '.join(words[:i]),' '.join(words[i:])] for i in range(1,len(words))]
 return min(opts,key=lambda x:max(map(width,x))) if opts else [t]
HEADER="""[Script Info]
ScriptType: v4.00+
PlayResX: %d
PlayResY: %d
WrapStyle: 2
ScaledBorderAndShadow: yes
YCbCr Matrix: TV.709

[V4+ Styles]
Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding
Style: D,DM Sans,48,&H00FFFFFF,&H00FFFFFF,&H00000000,&H00000000,-1,0,0,0,100,100,0,0,1,0,0,5,0,0,0,1

[Events]
Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text
"""
class Film:
 def __init__(self,x,art,meta,vertical):
  self.v=vertical;self.x=x;self.art=art;self.meta=meta;self.f=int(meta['language']=='fr')
  self.w,self.h=(1080,1920) if vertical else (1920,1080)
  self.lg=meta['language'];self.cx=516 if vertical else 960
  self.header=HEADER%(self.w,self.h);self.under=[];self.data=[];self.detail=[]
  self.ac={'case':V.M,'test':V.A,'ai':V.V}[x['type']]
 def T(self,a,b):return (a,b)[self.f]
 def put(self,a,b,l,tags,s):
  if b-a>.012:(self.under if l<=4 and b-a>=3 else self.data).append(f'Dialogue: {l},{clock(a)},{clock(b)},D,,0,0,0,,{{{tags}}}{s}\n')
 def txt(self,a,b,X,Y,text,z,color=white,maxw=1100,k=0,an=5,fx='',motion=None,l=12):
  t=clean(str(text));size=fit(t,z,maxw,k)
  if size<20:k=2;size=fit(t,z,maxw,k)
  assert size>=18,(self.x['id'],t,size)
  self.put(a,b,l,(motion or pos(X,Y))+r'\an%d\fn%s\fs%.2f\b%d\1c%s'%(an,faces[k],size*[1.297,1.30,1.20][k],0 if k==1 else 1,rgb(color))+fx,t)
 def shape(self,a,b,x,y,path,color,l=3,fx='',motion=None):
  self.put(a,b,l,(motion or pos(x,y))+r'\an7\p1\1c'+rgb(color)+fx,path)
 def box(self,a,b,x,y,w,h,r,c,l=3,fx='',motion=None):
  self.shape(a,b,x,y,rr(w,h,r),c,l,fx,motion)
 def ball(self,a,b,x,y,xx,yy,c,size=16):
  dur=b-a
  for s,off,col in [(size+12,0,c),(size,0,c),(size*.37,0,white)]:
   self.box(a,b,x,y,s,s,s,col,9,(r'\alpha&HBB&' if s>size else '')+fade(80,90),move(x-s/2,y-s/2,xx-s/2,yy-s/2,0,dur))
 def link(self,x,y,xx,yy,a,b,tint,delay=0):
  dx=xx-x;dy=yy-y;L=math.hypot(dx,dy);ux=dx/L;uy=dy/L
  def pt(u,v):return f'{round(dx+u*ux-v*uy)} {round(dy+u*uy+v*ux)}'
  p='m '+pt(-L,-2)+' l '+pt(-15,-2)+' '+pt(-15,-10)+' '+pt(0,0)+' '+pt(-15,10)+' '+pt(-15,2)+' '+pt(-L,2)
  self.shape(a,b,x,y,p,tint,1,fade())
  tm=a+.15+delay
  while tm+.36<b:
   self.ball(tm,min(tm+.93,b),x,y,xx-ux*10,yy-uy*10,tint,14);tm+=2.95
 def graphic(self,a,b,x,y,label,j,color,beat):
  # Hand-drawn line icons on a 100-point grid, selected by subject.
  s=label.lower()
  if re.search(r'checkout|cart|panier|paiement|receipt|reçu|facture|prix|total|order|€',s):ic='cart'
  elif re.search('port|server|gateway|passerelle|proxy|api|pod|endpoint|http|route|docker|hôte|service|dns|tcp|808|818|deploy|cluster|host|ready',s):ic='server'
  elif re.search('scan|txt|pdf|fichier|file|build|note|page|json|draft|log|preuve|ticket|rapport|report|livre|book|texte|source|contract',s):ic='file'
  elif re.search('time|min|wait|tard|délai|hor|seconde|date|limite|retard',s):ic='clock'
  elif re.search('check|target|cible|proof|match|verify|vérif|observ|pass|correct',s):ic='check'
  elif re.search('key|clé|code|owner|propriétaire|priv|identif|access|accès',s):ic='key'
  else:ic=['target','file','target'][j]
  ix=x-43;iy=y-43
  def block(x1,y1,w,h,r=3,col=color):
   self.box(a,b,ix+x1,iy+y1,w,h,r,col,7,fade(270,110),floatin(ix+x1,iy+y1))
  def path(d):
   self.shape(a,b,ix,iy,d,color,8,fade(200,100),floatin(ix,iy))
  if ic=='cart':
   path('m 4 14 l 19 14 29 52 65 52 73 29 26 29 25 23 81 23 69 58 24 58 14 20 4 20')
   for k in [27,58]:block(k,64,13,13,7)
   block(39,34,19,6)
  elif ic=='server':
   for k in [9,35,61]:
    block(9,k,68,19,5);block(15,k+5,9,9,4,ink);block(39,k+8,30,3,1,ink)
  elif ic=='file':
   path('m 16 6 l 53 6 72 25 72 81 16 81 16 6 m 22 12 l 22 75 66 75 66 31 48 31 48 12')
   for k,w in [(39,29),(51,36),(63,21)]:block(27,k,w,4)
  elif ic=='key':
   block(6,23,42,42,21);block(15,32,24,24,12,navy);block(45,40,36,9);block(58,46,8,12);block(74,46,7,18)
  else:
   self.box(a,b,ix+7,iy+7,72,72,36,color,7,fade(),floatin(ix+7,iy+7))
   self.box(a,b,ix+13,iy+13,60,60,30,navy,8,fade(),floatin(ix+13,iy+13))
   if ic=='check':path('m 22 44 l 27 38 39 50 59 28 65 34 39 61')
   if ic=='clock':path('m 40 20 l 46 20 46 42 61 51 58 57 40 46')
   if ic=='target':
    self.box(a,b,ix+30,iy+30,26,26,13,color,9,fade(),floatin(ix+30,iy+30))
    self.box(a,b,ix+37,iy+37,12,12,6,navy,10,fade(),floatin(ix+37,iy+37))
 def chip(self,a,b,x,y,w,h,t,j,c,beat,flat=False):
  # Cards expand into the node diagram. A travelling light identifies the current step.
  xx=x-w/2;yy=y-h/2
  for off,col,dy,ll in [(0,'#061322',9,2),(0,'#355471',0,3),(2,navy,0,4)]:
   self.box(a,b,xx+off,yy+off+dy,w-2*off,h-2*off,25,col,ll,fade(190,120),floatin(xx+off,yy+off+dy))
  self.box(a,b,xx+21,yy+1,w-42,4,2,c,6,fade(200,100),floatin(xx+21,yy+1))
  u=a+.22
  while u<b-.4:
   self.box(u,min(b,u+1.9),0,0,42,5,2,white,8,fade(200,220),move(xx+24,yy+1,xx+w-67,yy+1,0,1.9));u+=4.2
  if flat:
   self.graphic(a,b,xx+76,y,t,j,c,beat)
   self.txt(a,b,xx+155,y,t,46,white,w-212,0,4,fade(),floatin(xx+155,y))
   self.txt(a,b,xx+w-41,y,f'0{j+1}',21,c,63,1,6,fade(),floatin(xx+w-41,y))
  else:
   self.graphic(a,b,x,y-37,t,j,c,beat)
   self.txt(a,b,x,y+58,t,44,white,w-42,0,5,fade(),floatin(x,y+58))
   self.txt(a,b,xx+32,yy+35,f'0{j+1}',22,c,63,1,4,fade(),floatin(xx+32,yy+35))
 def matrix(self,i,a,b,z,task):
  # Preserve every test value, including question marks. Never grade an unseen row.
  v=self.v;t=self.T;xx=self.cx
  rules=self.x['rules'];patterns=self.x['replays']
  head=[r[0] for r in rules];data=[[t('Target','Cible'),*[('' if o=='=' else o)+y for k,o,y,no in rules]]]
  field={'yes':t('yes','oui'),'no':t('no','non')}
  def vals(pat):return [r[2] if c=='1' else r[3] if c=='0' else '?' for c,r in zip(pat,rules)]
  if self.x['type']=='test':
   if i==4:return False
   if i in (5,6,7):data += [[chr(65+j),*vals(p)] for j,p in enumerate(patterns[:3])]
   if i==8:data += [['D',*vals(patterns[3])]]
  else:
   if i==6:return False
   needle=rules[0][0]+'='
   for k in z.split(needle)[1:]:
    row=[q.split()[0] for q in re.split('(?:'+rules[1][0]+'|'+rules[2][0]+')=',k)]
    if len(row)==3:data.append([str(len(data)),*row])
  if len(data)<2:return False
  xl=68 if v else 111;W=895 if v else 1698
  step=106 if v else 66
  y0=(836 if v else 488)-step*(len(data)-1)/2+23
  first=138 if v else 267;col=(W-first)/3
  self.box(a,b,xl,y0-1.6*step,W,step*(len(data)+1.2),25,'#102941',3,fade())
  for j,hd in enumerate([t('RUN','ESSAI')]+head):
   x=xl+(first/2 if j==0 else first+col*(j-.5))
   htxt=hd if not v else hd.replace('_',' ')
   lines=wrap2(htxt,27,col-15) if v and j>0 else [htxt]
   for m,s in enumerate(lines):self.txt(a,b,x,y0-1.02*step+(m-(len(lines)-1)/2)*31,s,26 if v else 31,soft,(first if not j else col)-11,0,5,fade())
  for j,row in enumerate(data):
   aa=a+j*.21;yy=y0+j*step
   cc=self.ac if not j else white
   self.box(aa,b,xl+8,yy-step*.44,W-16,step*.88,12,('#1D4050' if not j else '#1A364E' if j%2 else '#132E46'),4,fade())
   for k,raw in enumerate(row):
    x=xl+(first/2 if k==0 else first+col*(k-.5))
    self.txt(aa,b,x,yy,field.get(raw,raw),34 if v else 35,V.A if raw=='?' else cc,(first if not k else col)-18,1,5,fade(),floatin(x,yy))
  for j in range(3):
   start=a+.9+j*(b-a-.9)/3
   self.box(start,min(b,start+(b-a-.9)/3),xl+first+col*j+8,y0-.63*step,col-16,4,2,self.ac,10,fade(190,205))
  return True
 def console(self,a,b,i,labels,color,hold,mode):
  v=self.v;X=self.cx
  x,y,w,h=(83,514,862,609) if v else (140,328,1638,331)
  # A staged inspection in a simulated terminal. The cursor follows each reveal.
  self.box(a,b,x,y,w,h,26,'#2E5168',2,fade())
  self.box(a,b,x+2,y+2,w-4,h-4,24,'#081824',3,fade())
  self.box(a,b,x+3,y+3,w-6,64,22,'#1A354B',4,fade())
  for j,c in enumerate([V.C,V.A,V.M]):
   self.box(a,b,x+37+j*28,y+27,15,15,8,c,5,fade())
  self.txt(a,b,x+w-31,y+34,self.x['source']+'   /   '+(self.T('OBSERVATIONS','OBSERVATIONS') if mode=='inspect' else self.T('RUNBOOK','PROCÉDURE')),24,soft,w-250,1,6,fade())
  for j,word in enumerate(labels):
   cy=y+(163+j*167 if v else 115+j*82);st=a+j*.5
   c=[self.ac,V.B,color][j]
   if mode=='stack':label=f'0{j+1}'
   else:label=chr(65+j)
   gap=149 if v else 230
   self.txt(st,b,x+57,cy,label,32,c,80,1,5,fade())
   self.box(st,b,x+104,cy-26,3,52,1,'#345771',8,fade())
   self.txt(st,b,x+gap,cy,word,47 if v else 49,white,w-gap-66,1,4,fade(230,110),move(x+gap+40,cy,x+gap,cy,0,.36))
   if not v:self.txt(st,b,x+151,cy,'>',41,c,65,1,4,fade())
   lo=a+(b-a-hold)*j/3;hi=(a+(b-a-hold)*(j+1)/3 if j!=2 else b)
   self.box(lo,hi,x+12,cy-35,w-24,70,10,'#112F42',6,fade(120,200))
   self.box(lo,hi,x+12,cy-33,6,66,2,c,9,fade())
   t=lo
   while t+.39<hi:
    self.box(t,t+.39,x+w-53,cy-17,14,34,2,c,7,fade(50,65));t+=.93
 def diagram(self,i,beat,plan,hold):
  a,b,h,shot,_=beat;v=self.v;x=self.cx;T=self.T
  style=plan[0];words=[r[self.f] for r in plan[1:4]];take=plan[4][self.f];key=colors[plan[-1]]
  ismatrix=((self.x['type']=='test' and 4<=i<=8) or (self.x['type']=='case' and i in (6,7,8,9,10,13))) and self.matrix(i,a,b,shot,hold)
  if not ismatrix and (style=='stack' or (style=='inspect' and i%3!=2)):
   self.console(a,b,i,words,key,hold,style)
  elif not ismatrix:
   color=[self.ac,V.B,key]
   if v:
    loc=[(x,592),(x,827),(x,1062)];cw=871;ch=157;flat=True
    if style=='branch':
     loc=[(x,579),(x+50,822),(x+50,1053)];cw=747
     for j in [1,2]:
      self.link(x-420,loc[j][1],x-344,loc[j][1],a+.3,b,color[j],j*.47)
     self.box(a,b,x-422,578,5,475,2,self.ac,2,fade());self.box(a,b,x-421,577,51,5,2,self.ac,2,fade())
    elif style in ['flow','stack']:
     for j in range(2):self.link(x,loc[j][1]+86,x,loc[j+1][1]-86,a+.28,b,color[j+1],j*.9)
    else:
     for j in range(2):
      self.txt(a,b,x,loc[j][1]+117,'/ / /' if style=='inspect' else '•   •   •',23,soft,300,1,5,fade())
   else:
    flat=False;cw=467;ch=235
    loc=[(335,493),(960,493),(1585,493)]
    if style=='branch':
     flat=True;cw=702;ch=144;loc=[(479,499),(1457,403),(1457,595)]
     for j in range(2):self.link(837,499,1093,loc[1+j][1],a+.25,b,color[j+1],j*.45)
    elif style in ['flow','stack']:
     for j in range(2):self.link(loc[j][0]+244,493,loc[j+1][0]-244,493,a+.29,b,color[j+1],j*.95)
    elif style=='inspect':
     cw=518;loc=[(369,490),(960,490),(1551,490)]
     for q in [661,1252]:self.txt(a,b,q,490,'/',52,V.B,62,1,5,fade())
    else:
     for q in [646,1271]:
      self.box(a,b,q,423,3,140,1,'#47617A',2,fade())
      self.box(a,b,q-6,485,15,15,7,V.B,6,fade())
   for j,(xx,yy) in enumerate(loc):
    st=a+[0,.31,.64][j];self.chip(st,b,xx,yy,cw,ch,words[j],j,color[j],i,flat)
    # Highlight one observation at a time, following the three main phases.
    duration=(b-a-hold)/3
    for m in range(3):
     s=a+j*duration+duration*m/3
     if s<st:s=st
     e=min(s+duration/3+.04,b-hold)
     if e>s+.09:
      self.box(s,e,xx-cw/2+21,yy+ch/2-5,cw-42,6,3,color[j],8,fade(220,200))
  ty=1211 if v else 710;capw=896 if v else 1670
  start=a+min(2.0,(b-a)*.16)
  takeaway=wrap2(take,43,capw) if v else [take]
  for j,s in enumerate(takeaway):
   yy=ty+(j-(len(takeaway)-1)/2)*53
   self.txt(start,b,x,yy,s,42 if v else 49,key,capw,0,5,fade(180,120),floatin(x,yy))
  if hold:
   for q in range(hold):
    u=b-hold+q;n=hold-q
    self.txt(u,u+1,x,1390 if v else 853,T('YOUR TURN','À VOUS')+'   /   '+f'{n:02} s',51 if v else 49,V.A,820,2,5,fade(0,20))
    pw=712 if v else 1000
    self.box(u,u+1,x-pw/2,1470 if v else 915,pw,9,4,'#254059',4)
    self.box(u,u+1,x-pw/2,1470 if v else 915,pw*n/hold,9,4,V.A,5)
 def draw(self):
  v=self.v;T=self.T;x=self.x;title=self.art['title'][self.f];d=x[self.lg]
  cc=self.ac
  off=70 if v else 97
  self.txt(0,300,off if v else 1465,1617 if v else 77,x['id']+'   /   '+self.lg.upper()+'   /   '+T('SIMULATION','SIMULATION'),25,cc,597,1,4 if v else 6)
  rows=wrap2(title,64,621) if v else [title]
  for j,t in enumerate(rows):
   self.txt(0,300,off,327+(j-(len(rows)-1)/2)*75 if v else 173,t,63 if v else 78,white,620 if v else 1370,0,4)
  total=len(d['beats'])
  for i,(beat,plan,hold) in enumerate(zip(d['beats'],self.art['beats'],x['holds'])):
   a,b,h,shot,sp=beat;yy=433 if v else 271
   badge=('%02d / %02d'%(i+1,total))
   self.box(a,b,off,yy-24,148,48,17,cc,5,fade())
   self.txt(a,b,off+74,yy,badge,23,ink,133,1,5,fade())
   self.txt(a,b,off+179,yy,h,39 if v else 44,cc,702 if v else 1190,0,4,fade(),floatin(off+179,yy))
   self.diagram(i,beat,plan,hold)
   if i>0:
    for j,c in enumerate([ink,cc]):
     sy=482 if v else 314
     self.box(a-.29+j*.07,a+.27+j*.07,0,0,187 if v else 295,807 if v else 434,18,c,21,fade(95,99),move(-315,sy,self.w+20,sy,0,.56))
  # Timed captions, line-broken with the same fonts that are embedded in the design.
  cap=cues(self.meta)
  for j,(a,b,tx,i) in enumerate(cap):
   a=max(a-.025,d['beats'][i][0])
   nex=cap[j+1][0] if j+1<len(cap) else 300
   b=min(nex-.048,d['beats'][i][1]-x['holds'][i],b+.38)
   sz=49 if v else 48;mx=848 if v else 1630
   rows=wrap2(tx,sz,mx)
   for k,s in enumerate(rows):
    yy=(1420 if v else 874)+(k-(len(rows)-1)/2)*(64 if v else 61)
    self.txt(a,b,self.cx,yy,s,sz,white,mx,0,5,fade(50,65))
  for n in range(300):
   self.txt(n,n+1,959 if v else 1823,1617 if v else 1022,mm(n)+' / 05:00',27,soft,272,1,6)
   span=891 if v else 1075;x0=72 if v else 455;y0=1574 if v else 1022
   self.box(n,n+1,x0,y0-2,max(4,span*(n+1)/300),5,2,cc,5)
   self.box(n,n+1,x0,y0,12,12,6,cc,7,'',move(x0+span*n/300-6,y0-6,x0+span*(n+1)/300-6,y0-6,0,1))
  return self.header+''.join(self.data)
def read(p):return json.loads(Path(p).read_text('utf-8-sig'))
def write(p,s):
 p=Path(p);temp=p.with_suffix(p.suffix+'.tmp')
 temp.write_text(s,'utf-8');os.replace(temp,p)
def buildrow(x,board,meta,out):
 id=meta['id'];assert id.startswith(x['id']) and len(board['beats'])==len(x['holds'])
 lines=cues(meta)
 assert ' '.join(s for a,b,s,i in lines).split()==' '.join(b[4] for b in x[meta['language']]['beats']).split()
 srt=''.join(f'{j+1}\n{srtclock(a)} --> {srtclock(b)}\n'+ '\n'.join(wrap2(t,46,810))+'\n\n' for j,(a,b,t,i) in enumerate(lines))
 write(out/(id+'.srt'),srt)
 for v in [False,True]:
  obj=Film(x,board,meta,v);doc=obj.draw()
  key=id+('-v' if v else '-h')
  write(out/(key+'-plate.ass'),obj.header+''.join(obj.under))
  write(out/(key+'.ass'),doc)
def main():
 target=Path('/build') if Path('/audio').exists() else Path('build')
 desk=read(D/'selection.json')
 start=int(desk[0]['id'][1:])
 assert [x['id'] for x in desk]==[f'M{i:04}' for i in range(start,start+len(desk))]
 boards={}
 for idx,x in enumerate(desk):
  group=idx//50+1
  file=D/f'boards{group}.json'
  while x['id'] not in boards:
   if file.exists():boards.update(read(file))
   if x['id'] not in boards:time.sleep(5)
  for lang in ['EN','FR']:
   id=x['id']+'-'+lang
   pt=(Path('/audio') if target.is_absolute() else Path('.'))/(id+'.json')
   if (target/(id+'-v.ass')).exists():continue
   while not pt.exists():time.sleep(4)
   data=read(pt)
   buildrow(x,boards[x['id']],data,target)
   print('VECTORS',id,flush=True)
 assert len(boards)==len(desk)
 print('ANIMATION_BATCH_OK',flush=True)
if __name__=='__main__':main()
