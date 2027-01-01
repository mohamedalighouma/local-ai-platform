"""Episode 1 cold open. Render on the existing cue sheet without changing the mix."""
from functools import lru_cache
import math
from PIL import Image, ImageDraw
from animate import line, rb, disc, write, clamp, ease, paste, canvas
from premium import screen, MINT, Y, BG, PANEL, EDGE, WHITE, MUTE, ORANGE

_DARK = '#0a1922'
_LAV = '#c9bdff'
_CREAM = '#fffdf5'
_APRICOT = '#ffac79'
_MID = '#405666'
_TINT = '#d9f9e9'

def _arc(im,x,y,r,first,last,col,width):
    ImageDraw.Draw(im).arc((x-r,y-r,x+r,y+r),first,last,fill=col,width=width)

@lru_cache(1)
def _product():
    """Layered original retail illustration. Antialias the product once."""
    art=canvas(660,600)
    rb(art,0,0,660,600,94,_LAV)
    d=ImageDraw.Draw(art)
    d.ellipse((91,84,569,562),fill='#e1d9ff')
    for radius in (194,225):
        _arc(art,330,319,radius,153,354,'#eee8ff',5)
    d.ellipse((168,492,484,524),fill='#b0a1ed')
    # A sprung band, a second inset cushion and two extension rails.
    for r,colour,w in [(211,_DARK,59),(201,'#475171',34),(175,'#151c38',25),(191,'#7080a2',7)]:
        _arc(art,330,277,r,168,372,colour,w)
    for reflected in (False,True):
        cup=canvas(252,294)
        rb(cup,45,0,67,140,21,_DARK)
        rb(cup,60,7,30,110,12,'#bec9d6')
        rb(cup,68,8,7,106,3,'#ffffff')
        rb(cup,7,95,158,147,62,'#0e2031')
        rb(cup,16,107,114,124,48,'#384665')
        rb(cup,23,123,55,80,23,'#7083a5')
        rb(cup,33,125,17,60,8,'#929fbd')
        rb(cup,85,80,55,177,23,_MINT_INK)
        rb(cup,99,81,18,173,9,MINT)
        rb(cup,126,56,110,222,39,'#111a30')
        rb(cup,136,68,88,198,28,'#34425a')
        rb(cup,149,79,12,174,6,'#65748e')
        if reflected:cup=cup.transpose(Image.Transpose.FLIP_LEFT_RIGHT)
        cup=cup.rotate(14 if not reflected else -14,resample=Image.Resampling.BICUBIC)
        paste(art,cup,62 if not reflected else 346,216)
    for x,y,k in ((566,129,28),(598,180,13),(76,419,18)):
        d.polygon([(x,y-k),(x+k*.28,y-k*.27),(x+k,y),(x+k*.28,y+k*.27),(x,y+k),
                   (x-k*.28,y+k*.27),(x-k,y),(x-k*.28,y-k*.27)],fill=_CREAM)
    return art.resize((220,200), Image.Resampling.LANCZOS)

_MINT_INK='#18736c'

@lru_cache(1)
def _canvas():
    im=screen(0).copy()
    # Leave the series credits and chapter timeline untouched.
    rb(im,86,310,844,468,32,_CREAM)
    rb(im,990,310,844,468,32,'#102b38','#3a5d69',3)
    rb(im,130,345,17,17,8,'#c74c2e')
    write(im,166,354,'SHOPPER',31,_MID,'m',584,'lm')
    # Original cart icon.
    line(im,819,337,831,337,_MID,4)
    line(im,830,337,839,358,_MID,4)
    line(im,838,358,868,358,_MID,4)
    line(im,867,358,874,340,_MID,4)
    line(im,874,340,834,340,_MID,4)
    for x in (844,863):disc(im,x,369,4,_MID)
    line(im,130,395,886,395,'#d4dce0',2)
    paste(im,_product(),130,419)
    write(im,390,470,'Headphones',57,_DARK,'b',491,'lm')
    write(im,391,556,'In your cart',38,_MID,'b',484,'lm')
    rb(im,130,642,756,98,21,_DARK)
    write(im,378,689,'Processing',50,_CREAM,'b',415,'lm')
    for j,c in enumerate([MINT,'#4e7e87','#4e7e87']):
        disc(im,1051+27*j,354,8,c)
    write(im,1139,354,'ENGINEER',31,'#b4d2da','m',488,'lm')
    write(im,1786,351,'>_',33,MINT,'m',88,'rm')
    line(im,1034,395,1790,395,'#335463',2)
    return im.crop((0,125,1920,985))

def _cue(z,i,fallback):
    spans=[z.tm[lang][i][0] for lang in ('en','fr') if len(z.tm.get(lang,()))>i]
    return sum(spans)/len(spans) if len(spans)==2 else z.d*fallback

def _timer(im,t):
    left=max(0,60-t)
    rb(im,1322,163,509,107,52,'#233342','#415262',2)
    disc(im,1381,216,34,None,'#49525a',5)
    if left>0:_arc(im,1381,216,34,-90,-90+6*left,Y,6)
    a=math.radians(-90+6*left)
    line(im,1381,216,1381+19*math.cos(a),216+19*math.sin(a),Y,4)
    disc(im,1381,216,4,Y)
    write(im,1441,216,'SALE IN',31,Y,'m',155,'lm')
    write(im,1788,214,'%02d:%02d'%divmod(math.ceil(left),60),55,WHITE,'m',197,'rm')

def _wait(im,clock):
    a=clock*189
    disc(im,318,689,26,None,'#314450',7)
    _arc(im,318,689,26,a,a+119,_APRICOT,7)
    _arc(im,318,689,26,a+117,a+186,WHITE,7)

def _pending(im,t):
    # No result until the engineer reports a direct response.
    write(im,1036,494,'$  GET /cart',60,WHITE,'m',730,'lm')
    rb(im,1036,574,752,152,23,_DARK)
    write(im,1080,647,'Checking',45,MUTE,'m',523,'lm')
    for i in range(3):
        q=max(0,math.sin(t*4.2-i*.78))
        disc(im,1538+54*i,650-round(q*12),10,MINT if q>.4 else '#577983')

def _result(im,t):
    p=ease(t/.45)
    write(im,1037,468,'$  GET /cart',55,WHITE,'m',735,'lm')
    y=545+round(33*(1-p))
    rb(im,1035,y,754,180,24,'#0b433e','#308571',2)
    disc(im,1115,y+89,40,MINT)
    line(im,1095,y+88,1110,y+103,'#0a403b',8)
    line(im,1109,y+103,1136,y+74,'#0a403b',8)
    write(im,1184,y+86,'200 OK',83,MINT,'m',342,'lm')
    write(im,1745,y+91,'cart-v7',38,_TINT,'m',198,'rm')

def _trace(im,t,skip):
    # Both diagrams describe the requested paths. The shopper's outcome is unknown.
    rb(im,127,411,758,220,16,_CREAM)
    rb(im,1028,411,763,220,16,'#102b38')
    for x,col,ink,muted,labels in [
        (130,'#e8e4fa',_DARK,'#8277ac',('You','?','Cart')),
        (1037,'#194753',_TINT,MINT,('Test','Cart'))]:
        y=493;w=748
        for i in range(len(labels)-1):
            a=x+93+round((w-186)*i/(len(labels)-1))
            b=x+93+round((w-186)*(i+1)/(len(labels)-1))
            line(im,a,y,b,y,muted,5)
            if x>1000 or not i:
                disc(im,mixpos(a,b,(t/2.1)%1),y,10,muted)
        for i,lbl in enumerate(labels):
            cx=x+93+round((w-186)*i/(len(labels)-1))
            hot=lbl=='?'
            rb(im,cx-93,y-55,186,110,24,Y if hot else col)
            write(im,cx,y-2,lbl,56 if hot else 44,ink)
        write(im,x+374,593,'Public route' if x<1000 else 'Direct route',33,ink,'m',710)
    rb(im,1036,642,752,98,21,'#0b483e')
    write(im,1412,689,'200 OK',54,MINT,'m',661)
    if skip:
        rb(im,411,438,186,110,24,_LAV)
        write(im,504,491,'Entry',43,_DARK)

def mixpos(a,b,v):
    return int(a+(b-a)*clamp(v))

def _message(im,small,text,accent,time):
    y=868+round(23*(1-ease(time/.4)))
    rb(im,87,y-41,333,84,40,accent)
    write(im,253,y-1,small,31,BG,'m',296)
    write(im,466,y-3,text,61,WHITE,'b',1364,'lm')

def paint(im,z,t):
    """Overlay only the opening pair. The two clocks stay continuous through the cut."""
    if z.j not in (0,1):return im
    im.paste(_canvas(),(0,125))
    clock=z.tm['begin']+t
    _timer(im,clock)
    if z.j==0:
        restart=_cue(z,2,.22)
        test=min(6.6,_cue(z,3,.35))
        question=_cue(z,4,.5)
        digit=_cue(z,5,.62)
        final=_cue(z,6,.86)
        title='Checkout is stuck.'
        if t<restart:
            msg=('THE CASE','60 seconds to the sale. Restart now?',_APRICOT,t)
        elif t<test:
            msg=('TEAMMATE','“Restart the application.”',_LAV,t-restart)
        elif t<question:
            msg=('THE TWIST','The cart answered.',MINT,t-test)
        elif t<digit:
            msg=('YOUR CALL','Would you still restart it?',Y,t-question)
        elif t<final:
            msg=('ONE DIGIT','Can we fix it without a restart?',_LAV,t-digit)
        else:
            msg=('YOUR CALL','Which screen would you trust?',Y,t-final)
        if t<test:_pending(im,t)
        else:_result(im,t-test)
    else:
        right=_cue(z,1,.16)
        direct=_cue(z,3,.55)
        q=_cue(z,4,.67)
        check=_cue(z,5,.86)
        title='Two screens. One cart.'
        if t<right:msg=('LEFT','The shopper is waiting.',_APRICOT,t)
        elif t<direct:msg=('RIGHT','The test ran from inside.',MINT,t-right)
        elif t<q:msg=('THE CLUE','The engineer called the cart directly.',MINT,t-direct)
        elif t<check:msg=('YOUR CALL','Which step did the test skip?',Y,t-q)
        else:msg=('THE GAP','The public entrance is still untested.',_LAV,t-check)
        if t<direct:_result(im,1.)
        else:_trace(im,t-direct,t>=check)
        x=86 if t<right else 990
        if t<q:rb(im,x-7,303,858,482,38,None,_APRICOT if x==86 else MINT,6)
    write(im,84,210,title,97,WHITE,'b',1203,'lm')
    _wait(im,clock)
    _message(im,*msg)
    return im
