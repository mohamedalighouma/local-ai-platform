"""One loopback trace in five shots, scheduled on the shared narration clock."""
from functools import lru_cache
import math
from PIL import ImageDraw
from animate import line,disc,write,rb,clamp,ease
from premium import screen, MINT, Y, ORANGE, BG, PANEL, EDGE, WHITE, MUTE, BLUE

TOP=128
TAIL=985
GHOST='#5c7888'
NAVY='#07131e'
WARM='#fff7e2'
TITLES=('What did our first test skip?', 'Who turns a refusal into a reply?',
        'One cart. Two different answers.', 'Predict the next response.', 'Did checkout really recover?')
LEFT=((473,493),(755,493))
UP=((1165,493),(1278,493),(1344,420),(1430,420))
DOWN=((1165,493),(1278,493),(1344,593),(1430,593))
DIRECT=((278,380),(278,308),(1626,308),(1626,350))

def _path(im,points,c,w=5):
    ImageDraw.Draw(im).line(points,fill=c,width=w,joint='curve')

def _packet(im,pts,p,c):
    """Travel at constant screen velocity across each polyline."""
    if not 0<=p<=1:return
    steps=[math.dist(a,b) for a,b in zip(pts,pts[1:])]
    reach=p*sum(steps)
    for k,L in enumerate(steps):
        if reach>L and k<len(steps)-1:
            reach-=L
            continue
        a,b=pts[k:k+2];u=clamp(reach/L)
        x,y=(round(a[i]+u*(b[i]-a[i])) for i in [0,1])
        _path(im,pts[:k+1]+((x,y),),c,7)
        disc(im,x,y,18,BG,c,5)
        disc(im,x,y,8,WHITE)
        break

def _arrow(im,pts,col,p):
    _path(im,pts,col,5)
    x,y=pts[-1];a,b=pts[-2];direction=math.atan2(b-y,a-x)
    for j in [-1,1]:
        angle=direction+j*.55
        line(im,x,y,x+22*math.cos(angle),y+22*math.sin(angle),col,6)
    if 0<=p<=1:_packet(im,pts,p,col)

def _node(im,x,y,label,sub,kind,col):
    w=410 if kind=='gate' else 390
    rb(im,x,y+11,w,226,32,NAVY)
    rb(im,x,y,w,226,32,PANEL,EDGE,3)
    write(im,x+w//2,y+132,label,46,WHITE,'b',w-26)
    write(im,x+w//2,y+186,sub,34,col,'m',w-18)
    u=x+w//2;v=y+64
    if kind=='client':
        rb(im,u-48,v-33,96,60,8,NAVY,col,5)
        line(im,u-46,v-17,u+46,v-17,col,4)
        for i in range(3):disc(im,u-36+10*i,v-25,2,col)
        _path(im,[(u-12,v-3),(u-2,v+7),(u-12,v+17)],col,5)
        line(im,u+5,v+16,u+22,v+16,col,5)
    else:
        for dy in [-27,27]:
            _path(im,[(u-26,v),(u-3,v),(u+17,v+dy),(u+36,v+dy)],col,6)
            disc(im,u+36,v+dy,10,NAVY,col,5)
        disc(im,u-33,v,13,NAVY,col,5)

def _port(im,y,num,sub,c,cart):
    rb(im,1430,y,392,139,23,PANEL,EDGE,3)
    x=1497;v=y+67
    if cart:
        _path(im,[(x-41,v-31),(x-28,v-31),(x-13,v+12),(x+31,v+12),(x+42,v-18),(x-22,v-18)],c,6)
        for z in [-9,25]:disc(im,x+z,v+26,6,c)
    else:
        disc(im,x,v,32,NAVY,c,5);line(im,x-22,v+22,x+22,v-22,c,5)
    write(im,1570,y+42,num,55,c,'m',223,'lm')
    write(im,1570,y+100,sub,33,WHITE,'b',242,'lm')

@lru_cache(maxsize=3)
def _back(n):
    im=screen(0).copy()
    write(im,88,193,TITLES[n-73],74,WHITE,'b',1330,'lm')
    rb(im,1480,160,343,65,31,'#183b4f')
    write(im,1652,191,'LOOPBACK  0%d/05'%(n-72),30,BLUE,'m',312)
    line(im,88,253,1820,253,EDGE,2)
    if n==74:
        rb(im,88,286,1740,414,28,NAVY,EDGE,3)
        for i,c in enumerate((ORANGE,Y,MINT)):disc(im,137+33*i,333,9,c)
        write(im,255,333,'demo.py   /   Gateway.do_GET',30,MUTE,'m',875,'lm')
        line(im,92,371,1824,371,EDGE,2)
        for i in range(4):write(im,145,416+77*i,'0'+str(i+1),31,GHOST,'m')
    else:
        for p in (LEFT,UP,DOWN):_path(im,p,EDGE,5)
        _node(im,83,380,'Client','GET /checkout','client',BLUE)
        _port(im,350,'8080','Cart',MINT,True)
        _port(im,523,'8081','No listener',ORANGE,False)
        if n!=73:_node(im,755,380,'Gateway','GET /cart','gate',Y)
    return im.crop((0,TOP,1920,TAIL))

def _ticket(im,label,value,text,c,age):
    """Status is adjacent to its source. Its label never depends on colour alone."""
    y=727+round(21*(1-ease(age/.36)))
    rb(im,87,y,1740,177,28,NAVY,EDGE,3)
    rb(im,108,y+19,394,139,18,c)
    write(im,305,y+50,label,27,BG,'m',361)
    write(im,305,y+104,value,67,BG,'b',360)
    write(im,551,y+86,text,47,WHITE,'b',1228,'lm')

def _code(im,z,t):
    # The actual excerpt shipped in this lesson, including Python indentation.
    starts=(0,3.2,7.5,10.5)
    ix=sum(t>=a for a in starts)-1
    if t>=20.9:ix=2 if t<22.6 else 3
    c=(BLUE,MINT,ORANGE,Y)[ix]
    y=416+77*ix
    rb(im,187,y-34,1611,68,12,'#173044')
    rb(im,187,y-34,7,68,3,c)
    for j,row in enumerate(z.it):
        if t>=starts[j]:
            write(im,218,416+77*j,row,46,c if j==ix else WHITE,'m',1545,'lm')
    if t<7.5:info=('FORWARD','/cart','Ask the configured upstream for the cart.',MINT,0)
    elif t<10.5:info=('TCP','Refused','There is no HTTP reply from that port.',ORANGE,7.5)
    elif t<17.5:info=('GATEWAY','503','This Python gateway chooses the status.',Y,10.5)
    elif t<21:info=('HERE','503','Other proxies can handle a refusal differently.',Y,17.5)
    else:info=('INPUT','Refusal','The gateway sends an HTTP 503 to the client.',ORANGE,21)
    _ticket(im,*info[:-1],t-info[-1])

def _ring(im,x,y,w,h,t,c):
    rb(im,x,y,w,h,28,None,c,4)
    disc(im,x+w-26,y+24,7+2*math.cos(t*3),c)

def _earlier_cart(im,progress=-1):
    """Only animate the original walkthrough. Comparisons refer back to that GET."""
    _arrow(im,DIRECT,MINT,progress)
    rb(im,665,317,574,55,18,'#113934')
    write(im,952,343,'EARLIER DIRECT   GET /cart',33,MINT,'m',548)

def paint(im,z,t):
    """Overwrite the main stage only. The existing top and bottom rails survive."""
    n=z.j+1
    if n not in range(73,78):return im
    im.paste(_back(n),(0,TOP))
    sec=t
    t=clamp(t/z.d)*(23.5,25.5,24.,22.75,25.)[n-73]
    if n==74:
        _code(im,z,t)
    else:
        if (n==73 and t<5.4) or (n==75 and t<7.9):
            _node(im,83,380,'Client','GET /cart','client',MINT)
        if n==73:
            if t<5.4:
                _earlier_cart(im,(t-.15)/3.1)
                write(im,960,487,'Missing hop?',49,Y,'b',410)
                info=('DIRECT','/cart','The earlier test went straight to the cart.',BLUE,0)
            else:
                _node(im,755,380+int(30*(1-ease((t-5.4)/.55))),'Gateway','GET /cart','gate',Y)
                _ring(im,755,380,410,226,t,Y)
                if t<9:info=('NEW HOP','Gateway','Add a second local HTTP server.',Y,5.4)
                elif t<14:info=('CLIENT','/checkout','The gateway must make its own request.',BLUE,9)
                else:info=('COMPARE','2 paths','Will both tests return the same answer?',Y,14)
                if t>=9:_arrow(im,LEFT,BLUE,(t-9)/1.8)
                if t>=11:
                    for pts in (UP,DOWN):_arrow(im,pts,GHOST,-1)
                    disc(im,1278,493,29,Y);write(im,1278,493,'?',40,BG)
                if t>=14:_earlier_cart(im)
        elif n==75:
            if t<7.9:
                _arrow(im,DIRECT,MINT,(t-.2)/3.1)
                _ring(im,1430,350,392,139,t,MINT)
                info=('DIRECT','/cart','Start with the direct request.',BLUE,0) if t<3.2 else ('DIRECT','200','The cart returns the marker cart-v7.',MINT,3.2)
            else:
                _arrow(im,LEFT,BLUE,(t-7.9)/1.2)
                if t>=9.1:_arrow(im,DOWN,ORANGE,(t-9.1)/1.5)
                if t<11.2:
                    _ring(im,1430,523,392,139,t,ORANGE)
                    info=('TARGET','8081','The connection is refused.',ORANGE,7.9)
                else:
                    _arrow(im,tuple(reversed(LEFT)),ORANGE,(t-11.2)/1.6)
                    if t<16.1:info=('CHECKOUT','503','Which server wrote this response?',ORANGE,11.2)
                    else:
                        _ring(im,755,380,410,226,t,ORANGE)
                        info=('GATEWAY','503','The cart saw only the direct request.',ORANGE,16.1)
        elif n==76:
            _arrow(im,LEFT,BLUE,(t-11.25)/2.)
            switched=t>=16
            _arrow(im,UP if switched else DOWN,MINT if switched else ORANGE,(t-16)/2.0 if switched else -1)
            _ring(im,1430,350 if switched else 523,392,139,t,MINT if switched else ORANGE)
            if t<4.4:info=('YOUR TURN','Predict','We are about to change one port.',Y,0)
            elif t<7.5:info=('CHECKOUT','?','Which status will the gateway return?',Y,4.4)
            elif t<11.5:info=('CART HITS','+ ?','How many more hits will the cart record?',Y,7.5)
            elif t<16:info=('UNCHANGED','/checkout','Keep the client path and both servers.',BLUE,11.5)
            else:info=('NEW TARGET','8080','Only the last digit changes. Retest /checkout.',MINT,16)
        else:
            _arrow(im,LEFT,BLUE,t/.75)
            _arrow(im,UP,MINT,(t-.75)/.8)
            if t>=1.55:_arrow(im,tuple(reversed(UP)),MINT,(t-1.55)/.85)
            if t>=2.4:_arrow(im,tuple(reversed(LEFT)),MINT,(t-2.4)/.85)
            if t<1.6:info=('RETEST','/checkout','Send the same request through the gateway.',BLUE,0)
            elif t<4.8:info=('GATEWAY','200','The response contains cart-v7.',MINT,1.6)
            elif t<8.9:
                _ring(im,1430,350,392,139,t,MINT)
                info=('CART HITS','1  +  1  =  2','The retest adds one visit to the cart log.',MINT,4.8)
            elif t<16.2:
                info=('SAME PATH','/checkout','Gateway response changed from 503 to 200.',BLUE,8.9)
            elif t<21.5:info=('VERIFIED','200','The same client reached the cart via the gateway.',MINT,16.2)
            else:
                _earlier_cart(im)
                info=('BOTH PATHS','cart-v7','The marker matches the earlier direct test.',MINT,21.5)
        _ticket(im,*info[:-1],t-info[-1])
    # Small time rail remains independent of the illustrated packets.
    rb(im,92,943,1731,7,3,EDGE)
    rb(im,92,943,round(1731*clamp(sec/z.d)),7,3,BLUE)
    return im
