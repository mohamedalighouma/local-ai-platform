"""Illustrated schematic overlays. Only the local Python connection is measured.
Keep the conceptual traffic in the shop and Service separate from the loopback test.
"""
from functools import lru_cache
import math
from PIL import Image,ImageDraw
from animate import line,disc,write,rb,paste,canvas,ease,clamp
from premium import screen,MINT,Y,ORANGE,BG,EDGE,WHITE,MUTE,BLUE,LILAC
from stage46 import beat,footer
NAVY='#07151e'
SKY='#336381'
GLASS='#123e51'
MILK='#e2f5ee'
GRAY='#527588'
T=127
B=980
MINE={3,4,19,33}

def _poly(im,pts,col):
    ImageDraw.Draw(im).polygon([(round(x),round(y)) for x,y in pts],fill=col)

def _box(im,x,y,r,h,top,l,rgt):
    # y is the centre of the base diamond.
    a=.42*r
    _poly(im,[(x-r,y-h),(x,y+a-h),(x,y+a),(x-r,y)],l)
    _poly(im,[(x+r,y-h),(x,y+a-h),(x,y+a),(x+r,y)],rgt)
    _poly(im,[(x-r,y-h),(x,y-a-h),(x+r,y-h),(x,y+a-h)],top)

def _plinth(im,x,y,r,c):
    _box(im,x,y+12,r+3,19,'#193b50','#081622','#0f2433')
    _box(im,x,y,r,7,c,'#18677a','#284766')
    _box(im,x,y-6,r-7,1,'#193946','#193946','#193946')

def _rack(im,x,y,r,n,col):
    # Three bevels per unit. Air slots run parallel with the isometric face.
    h=round(r*.42)
    for k in range(n):
        v=y-k*(h+3)
        _box(im,x,v,r,h,'#a8c7d7','#34586c','#163247')
        _box(im,x,v-h+4,r+1,4,col,'#5b8392','#2b495c')
        for q in range(3):
            u=x+round(r*(.2+.22*q))
            line(im,u,v-(u-x)*.42+r*.42-h*.27,u,v-(u-x)*.42+r*.42-h*.75,'#0a1c2a',max(2,round(r*.067)))
        u=x-r*.8;v0=v+r*.2*.42-h*.5
        disc(im,u,v0,r*.052,MINT)
        line(im,u+r*.18,v0+r*.075,u+r*.55,v0+r*.23,NAVY,max(2,round(r*.06)))

def _computer(im,x,y,col,terminal=False):
    # Portable display and a physical keyboard with perspective.
    _poly(im,[(x-105,y-13),(x+50,y+25),(x+96,y-10),(x-54,y-50)],col)
    _poly(im,[(x-105,y-13),(x+50,y+25),(x+50,y+34),(x-105,y-5)],SKY)
    _poly(im,[(x+96,y-10),(x+50,y+25),(x+50,y+34),(x+96,y-3)],GRAY)
    for k in range(4):line(im,x-77+k*6,y-19-4*k,x+45+k*6,y+11-4*k,NAVY,3)
    _poly(im,[(x-54,y-50),(x-57,y-155),(x+94,y-118),(x+96,y-10)],MILK)
    _poly(im,[(x-46,y-56),(x-49,y-143),(x+84,y-111),(x+86,y-23)],NAVY)
    if terminal:
        line(im,x-24,y-110,x-5,y-88,col,7);line(im,x-5,y-88,x-24,y-78,col,7)
        line(im,x+4,y-72,x+39,y-64,col,7)
    else:
        _poly(im,[(x-5,y-97),(x+46,y-84),(x+39,y-58),(x+1,y-67)],col)
        line(im,x-6,y-96,x-10,y-109,col,5);line(im,x-10,y-109,x-20,y-111,col,5)
        for u in [5,33]:disc(im,x+u,y-61+.25*u,5,col)

def _portal(im,x,y,c):
    # A pass-through doorway. Inner highlights face the traffic lane.
    for u,v in [(68,-22),(-66,22)]:
        _box(im,x+u,y+v,30,143,'#c6e5e3',SKY,'#18394d')
        _box(im,x+u,y+v-11,31,9,c,'#367789','#1d5068')
    _poly(im,[(x-99,y-122),(x+69,y-191),(x+101,y-174),(x-67,y-105)],MILK)
    _poly(im,[(x-67,y-105),(x+101,y-174),(x+101,y-142),(x-67,y-75)],'#246380')
    _poly(im,[(x-99,y-122),(x-67,y-105),(x-67,y-75),(x-99,y-92)],SKY)
    for k in range(3):disc(im,x-25+k*34,y-107-k*14,5,c)

def _hub(im,x,y):
    # A floating virtual rule, deliberately distinct from a physical server.
    for k in (0,-22,-44):
        _box(im,x,y+k,98,8,'#2c7290',BLUE,'#247480')
    for u,v in [(74,-124),(0,-160),(-74,-124)]:
        line(im,x,y-84,x+u,y+v,MILK,6)
        _box(im,x+u,y+v,24,17,Y,'#e3a456','#9f6b35')
    _box(im,x,y-61,44,23,MINT,'#49cab7','#177e89')

def _pod(im,x,y):
    art=canvas(300,306);xx=150;yy=228
    _box(art,xx,yy,134,170,'#4eacce75','#5fd0df2f','#506cfd31')
    _rack(art,xx,yy-5,82,3,MINT)
    # A translucent faceted boundary around one container.
    d=ImageDraw.Draw(art)
    for v in [yy,yy-170]:
        pts=[(xx-134,v),(xx,v-56),(xx+134,v),(xx,v+56),(xx-134,v)]
        d.line(pts,fill=BLUE,width=4,joint='curve')
    for u,v in [(-134,0),(134,0),(0,56)]:line(art,xx+u,yy+v,xx+u,yy+v-170,BLUE,3)
    paste(im,art,x-xx,y-yy)

def _floor(im,pts,col):
    _poly(im,[(x,y+11) for x,y in pts],NAVY)
    _poly(im,pts,col)
    d=ImageDraw.Draw(im)
    d.line(pts+[pts[0]],fill='#285162',width=3,joint='curve')
    # Perspective lattice confined to the platform.
    mask=Image.new('L',im.size,0)
    ImageDraw.Draw(mask).polygon(pts,fill=255)
    copy=im.copy()
    for x in range(-1340,2790,110):
        for direction in [-1,1]:
            line(copy,x,300,x+1300*direction,846,'#1c3c4d',2)
    im.paste(copy,(0,0),mask)

def _label(im,x,y,text,c,w=305,size=36):
    rb(im,x-w//2,y-31,w,62,18,NAVY,'#305667',2)
    write(im,x,y-1,text,size,c,'b',w-19)

def _wire(im,path,c,w=7):
    ImageDraw.Draw(im).line(path,fill=c,width=w,joint='curve')

def _route(im,path,c,dash=False):
    _wire(im,path,NAVY,16)
    if not dash:_wire(im,path,c,6)
    for a,b in zip(path,path[1:]):
        if dash:
            n=max(1,round(math.dist(a,b)/31))
            for j in range(n):
                vals=[(a[0]+(b[0]-a[0])*q/n,a[1]+(b[1]-a[1])*q/n) for q in (j,j+.55)]
                _wire(im,vals,c,6)
    x,y=path[-1];u,v=path[-2];angle=math.atan2(v-y,u-x)
    for k in [-.53,.53]:line(im,x,y,x+18*math.cos(angle+k),y+18*math.sin(angle+k),c,6)

def _at(path,f):
    ls=[math.dist(a,b) for a,b in zip(path,path[1:])]
    q=clamp(f)*sum(ls)
    for a,b,L in zip(path,path[1:],ls):
        if q<=L:return tuple(round(x+(y-x)*q/L) for x,y in zip(a,b))
        q-=L
    return path[-1]

def _flow(im,path,p,c):
    if not 0<=p<=1:return
    # The packet follows the cable at a uniform distance per second.
    for j in [3,2,1]:
        if p>j*.032:disc(im,*_at(path,p-j*.032),12-j*2,c)
    x,y=_at(path,p)
    _box(im,x,y+4,25,24,WHITE,c,'#3997b1')
    line(im,x,y+11,x,y-9,MILK,3)

def _focus(im,x,y,t,c,sx=133,sy=55):
    if t<0:return
    s=clamp(t/.7)
    pen=ImageDraw.Draw(im)
    pen.arc((x-sx,y-sy,x+sx,y+sy),-70,-70+360*s,fill=c,width=6)
    if s==1:
        a=(t-.7)*2-1.22
        disc(im,x+sx*math.cos(a),y+sy*math.sin(a),7,WHITE)

PUBLIC=((400,498),(536,442),(648,442),(765,491))
FORWARD=((995,489),(1144,426),(1287,426),(1484,508))
TEST=((1050,711),(1175,657),(1307,657),(1492,579))
LEG1=((390,553),(557,483),(662,483),(800,541))
LEG2=((1092,547),(1240,485),(1372,485),(1487,533))
GOOD=((433,548),(650,458),(970,458),(1130,391),(1387,391))
BAD=((433,548),(654,639),(965,639),(1152,718),(1387,718))

@lru_cache(maxsize=3)
def _stage(n):
    im=screen(0).copy()
    title={3:'Which route did we test?',4:'What did the shortcut skip?',19:'Where does port 80 lead?',33:'Same cart. One different digit.'}[n]
    write(im,88,189,title,74,WHITE,'b',1290,'lm')
    rb(im,1385,153,444,73,28,'#183c50')
    write(im,1607,189,('ROUTE MODEL' if n<19 else 'KUBERNETES MODEL' if n==19 else 'PYTHON LOOPBACK'),32,BLUE,'m',417)
    if n in [3,4]:
        _floor(im,[(72,498),(574,287),(1010,287),(1180,359),(1409,326),(1840,508),(1840,654),(1468,812),(663,812),(398,703),(72,633)],'#112e3e')
        for i in range(3):
            _rack(im,1139+i*63,374-i*25,33,3,GRAY)
        _route(im,PUBLIC,GRAY,True);_route(im,FORWARD,GRAY,True)
        for x,y,r,c in [(280,522,126,BLUE),(879,510,132,Y),(1600,540,146,MINT)]:
            _plinth(im,x,y,r,c)
        _computer(im,280,509,BLUE);_portal(im,879,494,Y);_rack(im,1600,526,104,4,MINT)
        _label(im,278,638,'Shopper',WHITE,257)
        _label(im,885,618,'Gateway',Y,257)
        _label(im,1606,676,'Cart app',WHITE,270)
    if n==19:
        _floor(im,[(83,525),(688,274),(1263,274),(1838,514),(1838,663),(1515,803),(468,803),(83,638)],'#112e3e')
        for i in range(4):_rack(im,530+i*56,389-23*i,29,3,GRAY)
        for i in range(4):_rack(im,1224+i*56,316+23*i,29,3,GRAY)
        _route(im,LEG1,BLUE);_route(im,LEG2,GRAY,True)
        for x,c in [(277,BLUE),(945,Y),(1610,MINT)]:_plinth(im,x,561,147,c)
        _computer(im,277,539,BLUE,True);_hub(im,945,529);_pod(im,1610,549)
        for x,title,col in [(277,'Client',BLUE),(945,'Service',Y),(1610,'Cart Pod',MINT)]:
            _label(im,x,694,title,col,308,46)
        write(im,277,767,'calls port 80',38,WHITE,'m',370)
    if n==33:
        _floor(im,[(88,540),(651,302),(1396,302),(1781,462),(1781,681),(1510,794),(605,794),(88,616)],'#112e3e')
        for path in (GOOD,BAD):_route(im,path,GRAY,True)
        _plinth(im,300,552,142,BLUE);_computer(im,300,539,BLUE,True)
        _label(im,302,685,'Python client',BLUE,342,42)
        write(im,302,757,'GET /cart',35,WHITE,'m',330)
        _plinth(im,1503,428,132,MINT);_rack(im,1503,409,82,3,MINT)
        _plinth(im,1503,723,132,ORANGE)
        for v in (-1,1):line(im,1452,711-v*24,1554,711+v*24,ORANGE,10)
        _label(im,1668,510,'8080',MINT,238,45)
        _label(im,1668,610,'8081',ORANGE,238,45)
        rb(im,682,501,499,100,24,NAVY,EDGE,3)
        write(im,934,550,'127.0.0.1',54,WHITE,'m',469)
    return im.crop((0,T,1920,B))

def _shortcut(im):
    _route(im,TEST,MINT);_plinth(im,937,728,122,MINT)
    # Small diagnostic terminal sits beneath the untested ingress.
    rb(im,875,667,124,80,10,MINT)
    rb(im,883,674,108,66,8,NAVY)
    write(im,937,707,'>_',39,MINT,'m',94)
    _label(im,671,735,'Internal test',MINT,318,37)

def _shop(im,z,t,n):
    if n==3:
        a=beat(z,2,.26);b=beat(z,3,.43);c=beat(z,4,.65);d=beat(z,5,.86)
        _route(im,PUBLIC,BLUE,True)
        _flow(im,PUBLIC,(t-.15)/(a-.3),BLUE)
        if t>=a:
            _route(im,FORWARD,BLUE,True)
            _flow(im,FORWARD,(t-a)/(b-a),BLUE)
        if t>=b:
            _shortcut(im);_flow(im,TEST,(t-b)/(c-b),MINT)
        if t>=c:_focus(im,882,438,t-c,Y,163,131)
        if t>=d:
            f=(t-d)/(z.d-d)
            _flow(im,TEST[::-1],f,MINT);_flow(im,FORWARD[::-1],f,BLUE)
        if t<a:tip='The shopper uses the public entrance.'
        elif t<b:tip='This is the intended route. We still need a test.'
        elif t<c:tip='Walking straight into the kitchen skips the waiter.'
        elif t<d:tip='Did the direct test tell us anything about the gateway?'
        else:tip='Follow the routes back. Where do they split?'
        footer(im,tip,BLUE if t<b else Y)
    else:
        a=beat(z,1,.22);b=beat(z,2,.4);c=beat(z,3,.54);d=beat(z,4,.62);e=beat(z,5,.86)
        _shortcut(im)
        if t<a:_flow(im,TEST,t/a,MINT)
        elif t<b:_flow(im,TEST[::-1],(t-a)/(b-a),MINT)
        if t>=b:
            _route(im,PUBLIC,Y,True)
            _label(im,556,360,'Untested',Y,237)
        if t>=c:_focus(im,571,453,t-c,Y,159,61)
        if t>=e:_focus(im,937,708,t-e,MINT,110,76)
        tip=('The engineer sends a request directly to the cart.' if t<a else
             'The cart answered the internal test.' if t<b else
             'The public entrance is still untested.' if t<d else
             'Retest from the shopper’s side before closing the incident.' if t<e else
             'Start at the internal terminal. The test bypassed the gateway.')
        footer(im,tip,MINT if t<b or t>=e else Y)

def _service(im,z,t):
    a=beat(z,1,.16);b=beat(z,2,.27);c=beat(z,3,.61);d=beat(z,4,.86)
    if t<a:_flow(im,LEG1,t/a,BLUE)
    else:
        _focus(im,942,461,t-a,Y,167,140)
        if t<b:disc(im,1142,525,25,Y);write(im,1142,525,'?',36,BG)
    if t>=b:
        _route(im,LEG2,Y,True)
        write(im,945,767,'targetPort 8081',40,Y,'m',540)
        _flow(im,LEG2,(t-b)/3.2,Y)
        _label(im,1317,430,'Predicted',Y,250)
    if t>=b+3.4:
        write(im,1610,767,'listening on ?',38,WHITE,'m',433)
        _focus(im,1610,523,t-b-3.4,MINT,162,122)
    if t>=d:_flow(im,LEG2[::-1],(t-d)/(z.d-d),Y)
    tip=('The client calls the Service on port 80.' if t<a else
         'Pause here. Which destination does the rule select?' if t<b else
         'The Service targets port 8081 on the backend Pod.' if t<c else
         'A configured target alone cannot prove the app is listening.' if t<d else
         'Next, compare the rule with the observed listener.')
    footer(im,tip,Y if t>=a else BLUE)

def _loop(im,z,t):
    a=beat(z,1,.23);b=beat(z,2,.46);c=beat(z,3,.65);d=beat(z,4,.88)
    if t<a:
        _route(im,GOOD,MINT);_flow(im,GOOD,t/a,MINT)
        _label(im,932,353,'Listening',MINT,303)
        tip='Keep the method, path and server the same.'
    else:
        _route(im,BAD,ORANGE)
        _label(im,938,733,'No listener',ORANGE,303)
        if t<b:
            write(im,931,353,'8080 to 8081',55,ORANGE,'m',514)
            tip='Only the target changes. One digit sends us next door.'
        elif t<c:
            _label(im,921,353,'Model only    /    port 80',Y,541,35)
            tip='Port 80 is a label in our model. Python never dials it.'
        else:
            _flow(im,BAD,(t-c)/3.0,ORANGE)
            if t>=c+3.:
                _focus(im,1503,718,t-c-3.,ORANGE,142,66)
                _label(im,929,353,'TCP refused',ORANGE,396,45)
            tip='The client connects straight to the chosen port.' if t<d else 'The IP stays the same. Port 8081 refuses the connection.'
    footer(im,tip,MINT if t<a else ORANGE if t<b else Y if t<c else BLUE)

def paint(im,z,t):
    """Call after the previous design or before stage46.lower. Returns the frame."""
    n=z.j+1
    if n not in MINE:return im
    im.paste(_stage(n),(0,T))
    if n<=4:_shop(im,z,t,n)
    elif n==19:_service(im,z,t)
    else:_loop(im,z,t)
    # Rack activity is decorative. It never indicates successful delivery.
    x,y,r,count=(1600,526,104,4) if n in [3,4] else (1610,544,82,3) if n==19 else (1503,409,82,3)
    h=round(r*.42)
    for k in range(count):
        u=x-r*.8;v=y-k*(h+3)+r*.084-h*.5
        a=.5+.5*math.sin(3*t+k*2.35)
        disc(im,u,v,r*.073,'#132939')
        disc(im,u,v,r*(.035+.024*a),(99+int(a*144),160+int(a*95),201+int(a*46)))
    return im
