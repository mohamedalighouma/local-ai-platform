"""Vector and motion vocabulary for Mohamed Ali Ghouma's Kubernetes field notes."""
from pathlib import Path
from math import *
from functools import lru_cache
import re,sys
from reportlab.lib.colors import HexColor
from reportlab.pdfbase import pdfmetrics as fm
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.pdfgen.canvas import Canvas
from reportlab.lib.utils import ImageReader
ROOT=Path(__file__).resolve().parent
W,H=1080,1350
for k,f in [('I','Inter_400Regular'),('B','Inter_700Bold'),('M','DMMono_400Regular'),('H','SpaceGrotesk_700Bold')]:
    fm.registerFont(TTFont(k,str(ROOT/'fonts'/(f+'.ttf'))))
AVATAR=ImageReader(str(ROOT/'author.jpg'))
ink='#10273a';sub='#40586b';green='#00695d';mint='#8defcb';amber='#ffb970'
rule='#c8d9d5';paper='#f8f8f4';white='#ffffff';pale='#e3f5ef';peach='#ffebd4'
teal='#087e73'; orange='#a24817';metal='#95b4c3';faint='#ecf2f4';steel='#36576b';deep='#19384c'
MINT=('#b1f5df','#46b69f','#13766b');GOLD=('#ffda9d','#ffa656','#c46230')
BLUE=('#deebef','#92bdcd','#507187');PEARL=('#ffffff','#b8e3d6','#59a999')
C= lru_cache(maxsize=256)(HexColor)
def setup(canvas):
    global c
    c=canvas
    c.translate(0,H)
    c.scale(1,-1)
    c.setLineCap(1)
    c.setLineJoin(1)
def paint(col=None,edge=None,lw=2):
    if col:c.setFillColor(C(col))
    if edge:
        c.setStrokeColor(C(edge));c.setLineWidth(lw)
    return dict(fill=int(bool(col)),stroke=int(bool(edge)))
def box(x,y,w,h,col,rad=0,edge=None,lw=2):
    if rad:c.roundRect(x,y,w,h,rad,**paint(col,edge,lw))
    else:c.rect(x,y,w,h,**paint(col,edge,lw))
def circ(x,y,r,col,edge=None,lw=2):
    if r>0:c.circle(x,y,r,**paint(col,edge,lw))
def ellipse(x,y,rx,ry,col,edge=None,lw=2):
    c.ellipse(x-rx,y-ry,x+rx,y+ry,**paint(col,edge,lw))
def path(points,fill=None,edge=None,w=3,ds=None):
    if ds:c.setDash(ds,0)
    a=c.beginPath();a.moveTo(*points[0])
    for p in points[1:]:
        if len(p)==2:a.lineTo(*p)
        else:a.curveTo(*p)
    if fill:a.close()
    c.drawPath(a,**paint(fill,edge,w))
    if ds:c.setDash()
def line(pts,col=ink,w=3,ds=None):path(pts,None,col,w,ds)
def arc(x,y,r,a1,extent,col,lw=3):
    n=max(1,int(abs(extent)/7))
    line([(x+r*cos(radians(a1+extent*i/n)),y+r*sin(radians(a1+extent*i/n))) for i in range(n+1)],col,lw)
@lru_cache(maxsize=10000)
def width(t,f,s,track=0):
    return fm.stringWidth(t,f,s)+max(0,len(t)-1)*track
def tx(x,y,t,s=32,f='B',col=ink,align='l',mw=None,track=None):
    if track==None:track=-s*0.032 if f=='H' else (-s*0.017 if f=='B' else 0)
    n=width(t,f,s,track)
    if mw and n>mw:
        a=mw/n;s*=a;track*=a;n=mw
    x-={'l':0,'r':n,'c':n*.5}[align]
    c.saveState();c.translate(x,y);c.scale(1,-1);c.setFillColor(C(col))
    obj=c.beginText(0,0);obj.setFont(f,s);obj.setCharSpace(track);obj.textOut(t);obj.setCharSpace(0);c.drawText(obj)
    c.restoreState()
    return s
def mid(x,y,t,s=32,f='B',col=ink,mw=None):return tx(x,y,t,s,f,col,'c',mw)
def right(x,y,t,s=32,f='B',col=ink,mw=None):return tx(x,y,t,s,f,col,'r',mw)
def split(t,s,f,mw):
    if width(t,f,s)<=mw:return [t]
    words=t.split(); opts=[(' '.join(words[:i]),' '.join(words[i:])) for i in range(1,len(words))]
    return min(opts,key=lambda p:max(width(a,f,s) for a in p)) if opts else [t]
def para(x,y,t,s=32,mw=700,f='I',col=sub,align='l',lineheight=1.2):
    lines=split(t,s,f,mw)
    for i,l in enumerate(lines):tx(x,y+s*.34+s*lineheight*(i-(len(lines)-1)/2),l,s,f,col,align,mw)
def grid(x,y,w,h,step=25,col=steel):
    for i in range(x,x+w,step):
        line([(i,y),(i,y+h)],col,2.4,[.15,step-.15])
def clamp(t):return min(1,max(0,t))
def ease(t):
    t=clamp(t);return t*t*(3-2*t)
def lift(t):return 0.5-0.5*cos(2*pi*t)
def place(x,y,s=1,angle=0):
    c.saveState();c.translate(x,y);c.scale(s,s)
    if angle:c.rotate(angle)
def end():c.restoreState()
def cube(x,y,size=76,pal=MINT,border=ink,sw=3,detail=False):
    if size<2:return
    place(x,y,size/80)
    a,b,d=pal
    path([(-40,-20),(0,2),(0,46),(-40,24)],b,border,sw)
    path([(40,-20),(0,2),(0,46),(40,24)],d,border,sw)
    path([(0,-42),(40,-20),(0,2),(-40,-20)],a,border,sw)
    if detail:
        line([(-29,4),(-13,13)],ink,3)
        circ(12,21,3.8,white)
    end()
def disk(x,y,s=75,pal=MINT):
    place(x,y,s/80)
    a,b,d=pal
    for i in [17,-2,-21]:
        path([(-38,i),(-38,i+16),(-38,i+36,38,i+36,38,i+16),(38,i)],b,ink,3)
        ellipse(0,i,38,14,a,ink,3)
        circ(18,i+19,2.6,ink)
    end()
def screen(x,y,s=78,pal=BLUE):
    place(x,y,s/80);a,b,d=pal
    box(-39,-30,78,52,a,5,ink,3.5);box(-32,-23,64,38,ink,2)
    line([(-18,-12),(-10,-5),(-18,3)],mint,3.8);line([(-3,4),(10,4)],white,3)
    path([(-39,22),(39,22),(46,31),(-46,31)],b,ink,3)
    end()
def node(x,y,s=78,pal=BLUE):
    place(x,y,s/80)
    a,b,d=pal
    for i in [-25,0,25]:
        box(-35,i-11,70,21,b,4,ink,3);box(-32,i-8,63,8,a,2)
        circ(-22,i,3.6,green);line([(6,i),(23,i)],ink,3)
    end()
def service(x,y,s=78,pal=MINT):
    place(x,y,s/80)
    a,b,d=pal
    path([(0,-44),(38,-22),(38,22),(0,44),(-38,22),(-38,-22)],b,ink,3.5)
    line([(-19,0),(-5,0),(7,-15),(19,-15)],ink,3.8)
    line([(-5,0),(7,15),(19,15)],ink,3.8)
    for px,py in [(-19,0),(19,-15),(19,15)]:circ(px,py,6,white,ink,2.5)
    end()
def internet(x,y,s=78,pal=BLUE):
    place(x,y,s/80)
    a,b,d=pal
    circ(0,0,37,a,ink,3.5);ellipse(0,0,17,37,None,ink,3)
    line([(-37,0),(37,0)],ink,3);line([(-31,-18),(31,-18)],ink,2);line([(-31,18),(31,18)],ink,2)
    end()
def cloud(x,y,s=78,pal=BLUE):
    place(x,y,s/80)
    a,b,d=pal
    path([(-23,25),(-56,24,-54,-14,-30,-14),(-21,-47,16,-46,24,-16),(55,-18,57,25,30,25)],a,ink,3.5)
    line([(0,-16),(0,-2),(-15,10)],ink,3.8);line([(0,-2),(15,10)],ink,3.8)
    for px,py in [(0,-16),(-15,10),(15,10)]:circ(px,py,5,teal,ink,2)
    end()
def gate(x,y,s=78,pal=GOLD):
    place(x,y,s/80)
    a,b,d=pal
    box(-21,-36,43,72,a,4,ink,3)
    for i in [-19,0,19]:
        line([(-38,i),(36,i)],ink,3)
        line([(29,i-6),(36,i),(29,i+6)],ink,3)
    end()
def git(x,y,s=78,pal=GOLD):
    place(x,y,s/80)
    a,b,d=pal
    path([(-42,0),(0,-42),(42,0),(0,42)],b,ink,3)
    line([(-18,-22),(17,13)],ink,4)
    line([(-9,-12),(-9,15)],ink,4)
    for X,Y in [(-9,-12),(-9,15),(15,11)]:circ(X,Y,6,white,ink,3)
    end()
def page(x,y,s=78,pal=MINT):
    place(x,y,s/80)
    a,b,d=pal
    path([(-29,-38),(10,-38),(29,-19),(29,38),(-29,38)],a,ink,3)
    path([(10,-38),(10,-19),(29,-19)],b,ink,3)
    for Y in [-9,3,15]:line([(-16,Y),(14 if Y<15 else 2,Y)],ink,3.5)
    end()
def shield(x,y,s=78,pal=MINT):
    place(x,y,s/80);a,b,d=pal
    path([(-33,-23),(0,-37),(33,-23),(30,23,17,30,0,40),(-17,30,-30,23,-33,-23)],b,ink,3.5)
    box(-14,-4,28,21,a,3,ink,3);arc(0,-4,9,180,180,ink,3);circ(0,6,3,ink);end()
def monitor(x,y,s=78,pal=GOLD):
    place(x,y,s/80);a,b,d=pal
    box(-38,-29,76,51,a,5,ink,3.5)
    line([(-30,-1),(-19,-1),(-10,-16),(0,12),(9,-5),(15,-1),(30,-1)],ink,3.5)
    line([(0,23),(0,31)],ink,5);line([(-16,31),(16,31)],ink,4);end()
def clock(x,y,s=78,pal=MINT):
    place(x,y,s/80);a,b,d=pal;circ(0,0,37,a,ink,3)
    for i in range(12):circ(cos(i*pi/6)*29,sin(i*pi/6)*29,2.2,ink)
    line([(0,-18),(0,0),(16,9)],ink,4);circ(0,0,5,b,ink);end()
def layers(x,y,s=78,pal=MINT):
    place(x,y,s/80)
    for off,p in zip([20,0,-20],pal[::-1]):
        path([(-38,off),(0,off+19),(38,off),(0,off-19)],p,ink,3.5)
    end()
def search(x,y,s=80,pal=MINT):
    place(x,y,s/80);a,b,d=pal
    line([(9,9),(30,30)],ink,13);line([(9,9),(30,30)],b,6)
    circ(-7,-7,26,a,ink,3.5);arc(-7,-7,16,185,84,green,4);end()
def icon_for(st):
    st=st.lower()
    for rx,icon in [(r'security|polic|access|admission|secret|rbac|auth|tls|permission|role|token|privileg|allow|trust|account|credential|certif|denied|encryp|isola',shield),
                    (r'log|events|find|diagnos|inspect|debug|check|watch|search|trace|investig|verify|audit|filter',search),
                    (r'network|ip |route|service|port|traffic|endpoint|connect|mesh|address|link|proxy',service),
                    (r'volume|stor|pvc|pv |disk|mount|etcd|backup|snapsho|data|claim|restore|bind|replicat',disk),
                    (r'node|worker|kubelet|cluster|host|runtime|machine|server|taint|tolerat|affinity|spread',node),
                    (r'job|time|deadline|delay|terminat|wait|grace|retry|schedul|duration|backoff|cron|second|pending',clock),
                    (r'metric|memory|cpu|limit|probe|liveness|readiness|health|hpa|usage|threshold|monitor|measure|status|pressure|scale|budget|capacity|quota',monitor),
                    (r'git|branch|commit|rollout|revision|version|patch|revert|diff',git),
                    (r'ingress|egress|gate|control|admit|webhook|deny|drain',gate),
                    (r'dns|domain|name resolution|public|external|url',internet),
                    (r'cloud|load.balanc',cloud),
                    (r'shell|cmd|command|exec |kubectl|client|cli |request|process|local',screen),
                    (r'config|spec|template|field|manifest|resource|label|annotation|selector|key|file|yaml|class|rule|flag|object|crd|declare|output|show|read|print|map',page),
                    (r'deploy|replica|layer|set|namespace|group|image|cache|registry|pack|app|many|tag',layers)]:
        if re.search(rx,st):return icon
    return cube
def mark(x,y,s=1,col=green,bg=None,typ='tick'):
    place(x,y,s)
    if bg:circ(0,0,20,bg)
    if typ=='tick':line([(-9,0),(-2.5,6.5),(10,-7)],col,4)
    elif typ=='x':
        line([(-7,-7),(7,7)],col,4);line([(-7,7),(7,-7)],col,4)
    elif typ=='pause':
        for xx in [-4,4]:line([(xx,-6),(xx,6)],col,4)
    end()
def arrow(x,y,a=0,col=green,s=1):
    place(x,y,s,a);line([(-10,-8),(0,0),(-10,8)],col,3.8);end()
def rail(pts,col=green,w=3,dash=None,arr=True):
    line(pts,col,w,dash)
    if arr:
        x,y=pts[-1];a,b=pts[-2]
        arrow(x,y,degrees(atan2(y-b,x-a)),col)
def pos(pts,t):
    dist=[hypot(b[1]-a[1],b[0]-a[0]) for a,b in zip(pts,pts[1:])]
    s=sum(dist)*clamp(t)
    for l,a,b in zip(dist,pts,pts[1:]):
        if s<=l and l>0:return a[0]+(b[0]-a[0])*s/l,a[1]+(b[1]-a[1])*s/l
        s-=l
    return pts[-1]
def packet(pts,t,scale=1,col=amber,edge=ink,trail=True):
    if t<0 or t>1:return
    x,y=pos(pts,t)
    if trail:
        for i in (3,2,1):
            u,v=pos(pts,max(t-.021*i,0));circ(u,v,(8-1.6*i)*scale,edge)
    place(x,y,scale,45)
    box(-10,-10,20,20,col,4,edge,2.7);box(-6,-6,5,5,white,1)
    end()
def badge(x,y,w,t,bg=pale,fg=green,h=42,size=24):
    box(x,y,w,h,bg,h/2)
    mid(x+w/2,y+h/2+size*.34,t,size,'B',fg,w-22)
def mini(x,y,t,scale=1):
    place(x,y,scale)
    pt=[(-72,10),(0,-27),(72,10),(0,48),(-72,10)]
    line(pt,metal,2)
    for i in [0,.5]:packet(pt,(t+i)%1,.76,mint,ink,False)
    for i,pal in enumerate((MINT,GOLD,PEARL)):
        x0,y0=pt[i];cube(x0,y0-16-5*sin(t*2*pi+i*1.4),42,pal,ink,3.5)
    end()
def head(num,section,title,deck,t):
    box(0,0,W,H,paper);box(0,0,W,222,ink)
    grid(795,14,273,190,20,'#345367')
    line([(48,49),(81,49)],mint,6)
    tx(98,57,'KUBERNETES  /  '+section.upper(),25,'M',mint,'l',674,.65)
    right(1032,57,'%03d   /   260'%num,23,'M',white)
    if isinstance(title,tuple):
        a,b=title
        sz=min(78,780/(width(a+b,'H',1,-.032)))
        tx(44,139,a,sz,'H',white);tx(44+width(a,'H',sz,-sz*.032),139,b,sz,'H',mint)
    else:tx(44,139,title,74,'H',white,'l',793)
    tx(48,192,deck,30,'I','#dce9ec','l',793)
    mini(951,142,t,.82)
def foot():
    box(0,1232,W,118,ink)
    x,y=88,1290;circ(x,y,43,mint)
    c.saveState();q=c.beginPath();q.circle(x,y,39);c.clipPath(q,stroke=0)
    c.translate(x-39,y+39);c.scale(1,-1);c.drawImage(AVATAR,0,0,78,78);c.restoreState()
    tx(151,1287,'Mohamed Ali Ghouma',34,'H',white)
    tx(152,1320,'DevOps Engineer',24,'I',mint)
    right(1030,1302,'mohamedalighouma.github.io',27,'M',white,454)
def tips(title,t,top=1087):
    box(0,top,W,1232-top,pale)
    tx(50,top+43,title.upper(),23,'M',green,'l',970,.75)
    para(49,(top+1232)/2+18,t,33,974,'B',ink)

def pods(x,y,s=78,pal=MINT):
    place(x,y,s/80)
    for X,Y,P in [(0,-19,PEARL),(-21,14,pal),(21,14,pal)]:cube(X,Y,39,P,ink,4)
    end()
def config(x,y,s=78,pal=MINT):
    place(x,y,s/80)
    pts=[]
    for i in range(8):
        for a,b in [(-.5,31),(-.28,31),(-.23,40),(.23,40),(.28,31)]:
            alpha=(i+a)*pi/4
            pts.append((cos(alpha)*b,sin(alpha)*b))
    path(pts,pal[1],ink,3)
    circ(0,0,20,pal[0],ink,3);circ(0,0,12,white,ink,3);end()
def meter(x,y,s=78,pal=MINT):
    place(x,y,s/80)
    circ(0,0,38,pal[0],ink,3)
    arc(0,0,29,150,141,green,5);arc(0,0,29,303,85,orange,5)
    line([(0,3),(16,-19)],ink,4)
    circ(0,3,6,pal[1],ink,2.4);line([(-13,21),(13,21)],ink,3);end()
def flag(x,y,s=78,pal=MINT):
    place(x,y,s/80,-21)
    path([(-35,-27),(9,-27),(38,0),(9,27),(-35,27)],pal[0],ink,3.5)
    line([(-22,-7),(0,-7)],ink,3.5);line([(-22,5),(-8,5)],ink,3.5);circ(17,0,6,pal[1],ink,2.5)
    end()
ICONS={x.__name__:x for x in [cube,disk,screen,node,service,internet,cloud,gate,git,page,shield,monitor,clock,layers,search,pods,config,meter,flag]}
