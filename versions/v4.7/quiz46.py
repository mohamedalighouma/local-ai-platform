"""Episode 1 · bilingual quiz choreography. Speech times are relative to the scene."""
from functools import lru_cache
import math
from PIL import Image,ImageDraw
from animate import W,byte,clamp,disc,ease,font,line,paste,rb,write
from premium import BG,EDGE,MINT,MUTE,PANEL,WHITE,Y,screen

# Each explanation names the observed event, avoiding restatement of the option.
_REASONS = {
    'One direct test passed': ('The test skipped', 'the public route.'),
    'To control what can answer': ('No other app can', 'answer on that', 'reserved port.'),
    'The numeric target port': ('The client keeps', 'its port. The target', 'sets the next hop.'),
    'This test reached the cart': ('Only the direct', 'path was tested.'),
    'No web status': ('The connection', 'failed before an', 'HTTP response.'),
    'Expect the bad case to fail': ('A false success', 'on the bad port', 'exposes the bug.'),
    'The local rule stopped early': ('The lookup ended', 'before any', 'network call.'),
    'Ask for current listener evidence': ('The note may be', 'out of date. Check', 'the live port.'),
    'The recorded request for /cash': ('The handler wrote', 'the path it received', 'in its own log.'),
    'Whether shoppers can check out': ('The lab never ran', 'a real purchase.'),
}
_TOP=128
_X=88
_RX=1250
_CX=1540
_CH=149
_GAP=19
_CW=1136
_T=280
_NIGHT='#0a1a25'
_STROKE='#3a5567'
_INK='#09252c'
_TEAL='#11403d'
_CLOUD='#c2d6d9'


def window(z):
    """Use both voices. Never start the bar until the last prompt has ended."""
    end=z.rev
    starts=[]
    for lang,idx in zip(('en','fr'),z.q[1:3]):
        seq=z.tm.get(lang,())
        if 1<=idx<len(seq):
            starts.append(seq[idx-1][1])
    start=max(starts) if starts else end-2.2  # synthetic preflight clocks
    if start>=end: start=end-.1
    return start,end


@lru_cache(maxsize=3)
def _body(title,case):
    # The premium header and rail are deliberately outside this crop.
    image=screen(0).crop((0,_TOP,W,985))
    write(image,86,195-_TOP,title,75,WHITE,'b',1740,'lm')
    rb(image,_RX,_T-_TOP,580,485,26,'#102937',_STROKE,2)
    d=ImageDraw.Draw(image)
    for r in (116,146):
        d.ellipse((_CX-r,521-_TOP-r,_CX+r,521-_TOP+r),outline='#224353',width=2)
    write(image,_CX,333-_TOP,f'PREDICTION   {case:02d} / 10',29,Y,'m',505)
    write(image,_CX,703-_TOP,'What would you pick?',42,WHITE,'b',510)
    return image


@lru_cache(maxsize=12)
def _card(i,label,size,style):
    # Cache glyphs at display resolution. The indicator changes shape as well as color.
    im=Image.new('RGBA',(_CW,_CH))
    won=style=='won'
    quiet=style=='quiet'
    fg=_INK if won else '#abc3ce' if quiet else WHITE
    rb(im,0,0,_CW,_CH,25,MINT if won else '#0e202e' if quiet else PANEL,
       MINT if won else '#263e4d' if quiet else _STROKE,2)
    rb(im,27,24,101,101,20,_INK if won else _NIGHT, None if won else _STROKE,2)
    write(im,77,73,'ABC'[i],60,MINT if won else fg,'m',88)
    write(im,163,72,label,size,fg,'b',851,'lm')
    disc(im,_CW-63,74,25,_INK if won else None,_INK if won else _STROKE,4)
    if won:
        ImageDraw.Draw(im).line([(_CW-76,73),(_CW-67,83),(_CW-49,65)],MINT,6,joint='curve')
    return im


@lru_cache(maxsize=3)
def _why(letter,lines):
    im=Image.new('RGBA',(580,485))
    rb(im,0,0,580,485,26,_TEAL,MINT,3)
    disc(im,77,82,39,MINT)
    write(im,77,81,letter,50,_INK,'m',72)
    write(im,145,82,'WHY IT FITS',32,MINT,'m',386,'lm')
    line(im,40,152,540,152,'#307265',2)
    size=min(53,int(494*50/max(font(50,'b').getlength(s) for s in lines)))
    for i,s in enumerate(lines):
        write(im,43,305+(i-(len(lines)-1)/2)*68,s,size,WHITE,'b',496,'lm')
    return im


@lru_cache(maxsize=10)
def _size(items):
    return min(58,int(844*50/max(font(50,'b').getlength(s) for s in items)))


def paint(im,z,t):
    """Replace only the main stage of a 1080p quiz frame. Return the same image."""
    if z.k!='quiz':return im
    if len(z.it)!=3 or z.q[0] not in range(3):raise ValueError('Three options required')
    start,end=window(z)
    settled=t>=end
    im.paste(_body(z.row['title'],z.ci+1),(0,_TOP))
    chosen=z.q[0]
    size=_size(tuple(z.it))
    for i,text in enumerate(z.it):
        state=('won' if i==chosen else 'quiet') if settled else 'ready'
        # Identical entrance and spacing for all choices, independent of the key.
        dx=-round(35*(1-ease((t-.085*i)/.49)))
        paste(im,_card(i,text,size,state),_X+dx,_T+(_CH+_GAP)*i)
    if settled:
        lines=_REASONS.get(z.it[chosen])
        if lines is None:
            words=z.row['take'].split()
            lines=tuple(' '.join(words[i:i+4]) for i in range(0,len(words),4))
        paste(im,_why('ABC'[chosen],lines),_RX,_T)
        # A short underline drawing in, with no delay before the text appears.
        rb(im,_RX+44,_T+439,round(138*ease((t-end)/.46)),6,3,MINT)
        write(im,_X,864,'ANSWER   '+'ABC'[chosen],34,MINT,'m',355,'lm')
        write(im,451,861,z.row['take'],45,WHITE,'b',1374,'lm')
    else:
        # Keep motion away from the words so that the choices stay readable.
        for k,r in enumerate((116,146)):
            angle=(.58*t+1.2) if k else (3.8-.48*t)
            disc(im,_CX+r*math.cos(angle),521+r*math.sin(angle),7,Y if k else MINT)
        paste(im,byte('blink' if (t+1.1)%4.8<.12 else 'ask',260),_CX-130,391+6*math.sin(1.63*t))
        active=t>=start
        write(im,_X,864,'YOUR TURN' if active else 'READ THE OPTIONS',33,Y if active else _CLOUD,'m',358,'lm')
        x=469;w=1355
        rb(im,x,855,w,20,10,'#314e5e')
        if active:
            pct=clamp((t-start)/(end-start))
            pos=round((w-18)*pct)
            rb(im,x,855,pos+18,20,10,Y)
            disc(im,x+9+pos,864,16,WHITE)
        else:
            # Muted progress across the spoken prompt, distinct from the think timer.
            pos=round((w-18)*clamp(t/max(.05,start)))
            rb(im,x,855,pos+18,20,10,'#7798a7')
    return im
