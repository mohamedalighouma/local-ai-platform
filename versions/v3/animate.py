"""V2 · Data driven 1080p motion renderer. Scene clock comes from V3."""
import sys,math,io,os,json,subprocess,re,hashlib,time,shutil
from functools import lru_cache
from pathlib import Path
from PIL import Image,ImageDraw,ImageFont
W,H,FPS=1920,1080,12
DARK='#09132c';INK='#101b37';FILL='#142344';SUN='#ffd653';ICE='#7ff2df';PINK='#ff806e';PAPER='#fff9eb';GRAY='#adc2e4';LIGHT='#f4f6ff';BLUE='#79bcff';LILAC='#b8a2ff';GREEN='#79efaf'
PALETTE=[SUN,ICE,LILAC,BLUE,PINK,GREEN]
def read(p):return json.loads(Path(p).read_text(encoding='utf-8-sig'))
def sha(p):
    with open(p,'rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
def ease(v):
    v=max(0,min(1,v));return 1-(1-v)**3
def clamp(v):return max(0,min(v,1))
def mix(a,b,x):return round(a+(b-a)*x)
@lru_cache(120)
def font(size,f='b'):
    return ImageFont.truetype('fonts/'+dict(b='DMSans_700Bold.ttf',m='DMMono_400Regular.ttf',t='BarlowCondensed_700Bold.ttf')[f],size=size,layout_engine=ImageFont.Layout.BASIC)
def write(im,x,y,s,z,col,f='b',width=1720,anchor='mm',edge=0):
    s=str(s).replace('→','->')
    ft=font(z,f)
    if ft.getlength(s)>width:ft=font(max(15,int(z*width/ft.getlength(s)) - 1),f)
    ImageDraw.Draw(im).text((round(x),round(y)),s,fill=col,font=ft,anchor=anchor,stroke_width=edge,stroke_fill=DARK)
    return ft.getlength(s)
def rb(im,x,y,w,h,r,col,stroke=None,b=2):
    if w<1 or h<1:return
    ImageDraw.Draw(im).rounded_rectangle((int(x),int(y),int(x+w-1),int(y+h-1)),radius=int(r),fill=col,outline=stroke,width=b)
def line(im,x,y,X,Y,col,w=4):
    ImageDraw.Draw(im).line((int(x),int(y),int(X),int(Y)),fill=col,width=w)
def disc(im,x,y,r,col,bg=None,w=3):
    ImageDraw.Draw(im).ellipse((int(x-r),int(y-r),int(x+r),int(y+r)),fill=col,outline=bg,width=w)
def tag(im,x,y,w,h,s,col,fg=DARK,z=27,f='b'):
    rb(im,x,y,w,h,12,col);write(im,x+w/2,y+h/2-1,s,z,fg,f,w-20)
def wrap(txt,limit):
    words=txt.split()
    if len(txt)<=limit:return [txt]
    return min([[' '.join(words[:j]),' '.join(words[j:])] for j in range(1,len(words))],key=lambda p:max(map(len,p))) if len(words)>1 else [txt]
def canvas(w,h):return Image.new('RGBA',(w,h))
def paste(im,layer,x,y):
    im.paste(layer,(round(x),round(y)),layer)
@lru_cache(5)
def backdrop(k):
    return Image.open('art/'+k+'.webp').convert('RGB')
@lru_cache(30)
def byte(mood,side):
    return Image.open('art/byte-'+mood+'.webp').convert('RGBA').resize((side,side),Image.Resampling.LANCZOS)
def pair(a):return [z.strip() for z in a.split('|',1)]
def tone(word,default):
    low=word.lower()
    if 'blue' in low:return BLUE
    if 'coral' in low or 'wrong' in low or 'altered' in low:return PINK
    if 'hold' in low:return SUN
    return default
def highlight(layer,y,text,size,wide):
    ft=font(size,'m')
    size=min(size,int(size*wide/max(1,ft.getlength(text))))
    ft=font(size,'m');x=152
    parts=re.split(r'(".*?"|\'.*?\'|#[^\n]*|\b(?:def|return|is|from|import|if|in|not|None|or|and|for|True|False|python|print|HOLD|ACCEPT|OK|TODO|subPath|env|web|blue|coral|[0-9]+)\b)',text)
    for k,token in enumerate(parts):
        if not token:continue
        color=LIGHT
        if k%2:
            color=LILAC
            if token.startswith(('"',"'")) or token in ['ACCEPT','OK','web','python']:color=ICE
            if token.startswith('#'):color=GRAY
            if token in ['HOLD','TODO','env','subPath'] or token.isnumeric():color=SUN
            color=tone(token,color)
        ImageDraw.Draw(layer).text((x,y),token,fill=color,font=ft,anchor='lm')
        x+=ft.getlength(token)
def card(w,h,bg=PAPER):
    a=canvas(w+10,h+12);rb(a,5,11,w,h,24,'#050a1ad7');rb(a,0,0,w,h,24,bg,DARK,5);return a
def symbol(a,x,y,num,col):
    disc(a,x,y,44,col,DARK,4)
    if num%3==0:
        rb(a,x-20,y-25,40,50,5,None,DARK,4)
        for k in range(3):line(a,x-11,y-12+12*k,x+11,y-12+12*k,DARK,4)
    elif num%3==1:
        for dy in (-13,13):
            rb(a,x-25,y+dy-10,50,21,5,None,DARK,4);disc(a,x-15,y+dy,3,DARK)
    else:
        line(a,x-24,y-1,x-5,y+18,DARK,8);line(a,x-6,y+19,x+25,y-18,DARK,8)
class Scene:
    def __init__(self,j,config,story,times):
        self.row=r=story[j]; self.k=k=r['kind']; self.j=j;self.tm=tm=times[j];self.d=tm['end']-tm['begin'];self.it=L=r['items']; self.n=len(L)
        self.dur=config['duration']; self.q=config.get('quiz',{}).get(str(j+1));self.rev=(tm.get('answer_en',.72*self.d)+tm.get('answer_fr',.72*self.d))/2
        ci=max(i for i,z in enumerate(config['chapters']) if z[0]<=j+1)
        self.ci=ci;ch=config['chapters'][ci]
        self.first=ch[0]==j+1
        self.ac=ac=[SUN,ICE,BLUE,LILAC,SUN,GREEN,PINK,ICE,SUN][ci%9]
        bg='purple' if k=='quiz' else ['night','sea','rose','night'][ci%4]
        self.base=b=backdrop(bg).copy()
        rb(b,0,0,W,8,0,ac)
        tag(b,87,46,162,52,'LAB   %02d'%(ci+1),ac,z=27,f='m')
        write(b,277,71,ch[1].upper(),32,LIGHT,'b',850,'lm')
        write(b,1830,57,config['creator'].upper(),30,PAPER,'b',558,'rm')
        write(b,1830,92,'DEVOPS ENGINEER',22,ac,'m',510,'rm')
        self.top=canvas(1816,147)
        write(self.top,6,78,r['title'].upper(),93,ac if (j%3 or k=='quiz') else PAPER,'t',1760,'lm',4)
        self.note=canvas(1780,126)
        rb(self.note,4,0,1770,116,22,DARK,ac,3)
        tag(self.note,24,21,166,74,{'code':'TRACE','quiz':'ANSWER','detective':'CASE','bars':'RESULT'}.get(k,'CLUE'),ac,z=29,f='m')
        write(self.note,222,57,r['take'],46,PAPER,'b',1516,'lm')
        self.layers=[]
        if k=='code':
            self.h=round(452/len(L))
            box=card(1738,561,'#081225')
            for i,c in enumerate([PINK,SUN,GREEN]):disc(box,46+i*34,40,10,c)
            write(box,1652,40,'LOCAL LAB   /   PYTHON' if not any(z.startswith('python ') for z in L) else 'TERMINAL   /   OFFLINE',26,GRAY,'m',720,'rm')
            line(box,19,77,1719,77,FILL,3)
            self.panel=box
            sz=min(50,int(self.h*.64),int(1540/(.615*max(map(len,L)))))
            for i,txt in enumerate(L):
                a=canvas(1738,self.h);write(a,79,self.h/2,str(i+1).zfill(2),30,GRAY,'m',66)
                highlight(a,self.h//2,txt,sz,1530);self.layers.append(a)
        if k=='compare':
            for i,raw in enumerate(L):
                key,val=pair(raw);co=tone(key,[BLUE,ICE][i]);a=card(827,476)
                tag(a,41,38,86,61,'AB'[i],co,z=39)
                write(a,164,68,key,56,INK,'b',607,'lm');line(a,41,134,782,134,'#c7c6ba',4)
                lines=wrap(val,22)
                for ii,tx in enumerate(lines):write(a,413,257+(ii-(len(lines)-1)/2)*70,tx,55,INK,'b',740)
                rb(a,50,382,724,46,12,tone(val,co))
                for u in range(5):disc(a,100+u*155,405,8,DARK)
                self.layers.append(a)
        if k=='trace':
            for i,raw in enumerate(L):
                key,val=pair(raw);col=tone(val,[BLUE,LILAC,ICE][i]);a=card(494,377)
                symbol(a,247,83,i,col)
                write(a,247,183,key,50,INK,'b',443)
                tag(a,21,242,452,104,val,col,z=54)
                self.layers.append(a)
        if k in ['steps','quiz']:
            for i,raw in enumerate(L):
                a=card(1242,139);col=[BLUE,LILAC,ICE][i]
                tag(a,22,22,100,95,chr(65+i) if k=='quiz' else '0'+str(i+1),col,z=46,f='m')
                txt=re.sub('^[ABC]   +','',raw) if k=='quiz' else raw
                write(a,154,68,txt,51,INK,'b',925,'lm')
                self.layers.append(a)
        if k=='bars':
            self.panel=card(1736,492,'#0b172e');self.vals=[]
            for i,raw in enumerate(L):
                label,v=pair(raw);self.vals.append(int(v));y=round((i+.5)*460/len(L))+13
                write(self.panel,52,y,label,46,PAPER,'b',511,'lm')
                rb(self.panel,590,y-33,931,66,21,'#203458')
        if k=='detective':
            self.panel=card(1083,381)
            tag(self.panel,44,40,357,58,config['tagline'],ac,z=27,f='m')
            for i in range(3):disc(self.panel,930+i*40,69,11,[PINK,SUN,BLUE][i])
            txt=L[0]
            lines=wrap(txt,19)
            for ii,z in enumerate(lines):write(self.panel,49,222+(ii-(len(lines)-1)/2)*85,z,87,INK,'b',974,'lm')
        # Sentence onsets guide highlights. Code appears early so viewers can read ahead.
        self.beats=sorted((z[0] for z in tm['en']))
        self.arrive=(.95 if self.first else .54)
    def frame(self,t):
        b=self.base.copy();k=self.k;ac=self.ac;d=self.d;j=self.j;p=t/d;L=self.it;tm=self.tm;v=t-self.arrive
        paste(b,self.top,80+round(110*(1-ease(t/.48))),116)
        def robot(x,y,z,m='ask'):
            if m not in ['joy','panic'] and (t+.31*j)%4.65<.14:m='blink'
            pose=byte(m,z);paste(b,pose,x+math.sin(t*1.1)*6,y+math.sin(t*2.7)*11+44*(1-ease(t/.54)))
        if k=='detective':
            paste(b,self.panel,94-70*(1-ease(t/.5)),332)
            robot(1166,210,649,'ask' if p<.35 else 'sus' if p<.69 else ('joy' if j else 'panic'))
            for o in range(3):
                x=168+o*319;y=752
                if j in (0,20) and o!=1:
                    tag(b,x,y,277,69,'CORAL' if o==0 else 'BLUE',PINK if o==0 else BLUE,z=35,f='m')
                elif j in (0,20):
                    write(b,x+136,y+33,'vs',45,PAPER)
                else:
                    rb(b,x,y+35,285,13,6,'#28334f')
                    rb(b,x,y+35,round(285*clamp((p*3-o)*1.25)),13,6,ac)
            for u in range(4):
                x=1215+u%2*560;y=340+u//2*380;w=11+round(math.sin(4*t+u*1.7)*6)
                line(b,x-w,y,x+w,y,ac,4);line(b,x,y-w,x,y+w,ac,4)
        elif k=='code':
            paste(b,self.panel,90,268)
            cursor=min(self.n-1,max(0,int(clamp(v/(d*.78))*self.n)))
            h=self.h
            y0=366
            if v>0:
                u=clamp(v/(d*.78))*self.n
                pos=max(0,cursor-1)+ease((u-cursor)*5) if cursor else 0
                if u>=self.n:pos=self.n-1
                yy=y0+round(pos*h)
                rb(b,105,yy,1706,h,10,'#1a3152');rb(b,107,yy+3,8,h-6,3,ac)
            for i,a in enumerate(self.layers):
                f=ease((v-i*(min(1.0,d*.28/self.n)))/.4)
                if f:paste(b,a,91+round(79*(1-f)),y0+i*h)
            if int(t*2)%2==0:rb(b,1768,y0+cursor*h+int(h*.32),11,int(h*.36),3,ac)
        elif k=='compare':
            for i,a in enumerate(self.layers):
                f=ease((v+.3-i*2.25)/.54)
                if f:
                    x=90+906*i;y=308+round((1-f)*106)
                    active=i==int(.44<p<.80)
                    paste(b,a,x,y)
                    if active:rb(b,x-5,y-5,837,486,28,None,ac,6)
                    disc(b,x+100+round(620*((t*.17+.31*i)%1)),y+405,16,PAPER,DARK,5)
            if p>.26:tag(b,910,500,102,77,'VS',SUN,z=41,f='t')
        elif k=='trace':
            for i,a in enumerate(self.layers):
                x=87+625*i;delay=[0,.245,.485][i]*d
                f=ease((v-delay)/.55)
                if f:
                    paste(b,a,x,365+round((1-f)*82))
                    if i==min(2,int(p*3)):rb(b,x-7,358,508,391,31,None,ac,6)
                if i<2 and f:
                    xx=x+503;y=555;end=xx+round(111*ease((v-delay-.49)/1.1))
                    if end>xx+16:
                        line(b,xx,y,end,y,SUN,7);line(b,end-14,y-14,end,y,SUN,7);line(b,end-14,y+14,end,y,SUN,7)
                        disc(b,mix(xx,end,((t-delay)*.76)%1),y,9,PAPER)
            for i in range(3):
                x=332+625*i
                if p>i*.245:tag(b,x-77,282,154,58,'STEP '+str(i+1),ac if i==min(2,int(p*3)) else GRAY,z=27,f='m')
        elif k in ['quiz','steps']:
            quiz=k=='quiz'
            answered=quiz and t>=self.rev
            robot(1331,305,490,'joy' if answered or (not quiz and p>.76) else 'sus' if p>.48 else 'ask')
            for i,a in enumerate(self.layers):
                f=ease((v-i*(.44 if quiz else d*.21))/.45)
                if f:
                    y=288+i*177
                    x=91+round((1-f)*90)
                    paste(b,a,x,y)
                    if (answered and i==self.q[0]) or (not quiz and i==min(int(p*3.3),2)):
                        rb(b,x-6,y-6,1254,151,28,None,GREEN if quiz else ac,7)
                        if quiz:tag(b,x+1100,y+35,110,66,'YES',GREEN,z=28,f='m')
            if quiz:
                remain=self.rev-t
                label='REVEAL' if answered else ('CHOOSE   '+str(math.ceil(remain)) if remain<=3 else 'YOUR CALL')
                tag(b,1397,275,341,65,label,GREEN if answered else SUN,z=33,f='m')
                rb(b,100,802,1220,17,7,FILL);rb(b,100,802,round(1220*clamp(t/self.rev)),17,7,GREEN if answered else SUN)
        elif k=='bars':
            paste(b,self.panel,92,298)
            for i,val in enumerate(self.vals):
                label=pair(L[i])[0];y=round((i+.5)*460/self.n)+311
                f=ease((v-d*.185*i)/1.45)
                if v>=d*.185*i:
                    col=tone(label,[ICE,PINK,LILAC][i])
                    rb(b,682,y-33,round(931*val*f/max(max(self.vals),1)),66,21,col)
                    write(b,1711,y,round(val*f),66,col,'t',137)
                    if .02<f<1:disc(b,682+round(931*val*f/max(max(self.vals),1)),y,12,PAPER)
        wait=self.rev if k=='quiz' else min(.70*d,self.beats[-1] if len(self.beats)>1 else d*.64)
        if t>=wait:paste(b,self.note,70,841+round(66*(1-ease((t-wait)/.46))))
        else:
            for i in range(self.n if k!='detective' else 3):
                width=72;rb(b,92+i*(width+14),918,width,10,5,ac if i<=int((t/wait)*(self.n if k!='detective' else 3)) else '#596381')
            write(b,1824,920,{'quiz':'MAKE A PREDICTION','code':'FOLLOW THE HIGHLIGHT','bars':'COMPARE THE COUNTS','steps':'FOLLOW THE CLUES','compare':'WHAT CHANGED?','trace':'TRACE THE PATH','detective':'CASE FILE'}.get(k),28,GRAY,'m',700,'rm')
        y=1034;rb(b,91,y,1737,10,5,'#435071')
        x=round(1737*(tm['begin']+t)/self.dur);rb(b,91,y,x,10,5,ac);disc(b,91+x,y+4,10,PAPER)
        return b
