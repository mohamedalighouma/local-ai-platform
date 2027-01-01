"""V4.5 original motion layouts. No external media or network."""
from animate import *
from PIL import ImageChops
from functools import lru_cache
MINT='#64f7c7';ORANGE='#ff9869';Y='#ffe17b';BG='#0b1621';PANEL='#142838';EDGE='#355064';WHITE='#f6f7ed';MUTE='#a2bac5'
ACC=[MINT,Y,ORANGE,BLUE,MINT,Y,LILAC,MINT,ORANGE,BLUE]
@lru_cache(4)
def screen(ix):
    a=Image.new('RGB',(W,H),BG);d=ImageDraw.Draw(a)
    for i in range(H):
        f=math.sin(i/H*math.pi)
        d.line((0,i,W,i),fill=(9+int(f*6),20+int(f*13),31+int(f*14)))
    for x in range(0,W,44):
        for y in range(136,990,44): d.ellipse((x,y,x+2,y+2),fill='#2b4350')
    for r in range(120,1260,62):
        d.arc((1760-r,290-r,1760+r,290+r),80,248,fill='#1a3644',width=2)
    return a
def rail(im,z,t):
    n=z.j+1; a=ACC[z.ci]
    rb(im,0,985,W,95,0,BG)
    write(im,88,1026,'01    /    CHECKOUT',26,WHITE,'m',370,'lm')
    for k in range(10):
        x=450+105*k;f=clamp((z.j+t/z.d)/8-k)
        rb(im,x,1022,94,9,4,EDGE);rb(im,x,1022,round(94*f),9,4,a)
    write(im,1820,1026,'%02d   /   80     %02d:%02d'%(n,(z.tm['begin']+t)//60,(z.tm['begin']+t)%60),25,MUTE,'m',306,'rm')
def chip(im,x,y,s,c,w=220):
    rb(im,x,y,w,54,24,c)
    write(im,x+w//2,y+26,s,28,BG,'m',w-20)
def shell(z,config):
    im=screen(0).copy();a=ACC[z.ci]
    chip(im,86,44,'CASE  %02d'%(z.ci+1),a,185)
    write(im,302,70,config['chapters'][z.ci][1],35,WHITE,'b',895,'lm')
    write(im,1824,60,'MOHAMED ALI GHOUMA',31,WHITE,'b',510,'rm')
    write(im,1824,97,'DEVOPS ENGINEER',22,a,'m',420,'rm')
    return im
def titlebar(z,im,t):
    write(im,85+int(45*(1-ease(t/.45))),182,z.row['title'],81,WHITE,'b',1740,'lm')
def note(z,im,t):
    f=ease((t/z.d-.65)*16)
    if f:
        y=854+round(60*(1-f));rb(im,88,y,1744,100,23,'#193644');rb(im,89,y+11,8,78,4,MINT)
        write(im,129,y+48,z.row['take'],43,WHITE,'b',1656,'lm')
    else:
        write(im,95,905,'FOLLOW THE EVIDENCE',28,MUTE,'m',440,'lm')
        for k in range(3):rb(im,1495+115*k,899,100,10,5,MINT if t/z.d>=k*.2 else EDGE)
def opening(z,im,t):
    a=t/z.d
    rb(im,80,164,1015,770,42,'#112838',EDGE,3)
    write(im,134,231,'INCIDENT     /     001',32,ORANGE,'m',530,'lm')
    chip(im,763,205,'SALE  %02d:%02d'%divmod(max(0,60-int(t)),60),Y,278)
    for i,word in enumerate(['Checkout','is stuck.']):
        write(im,128+round(56*(1-ease((t-i*.25)/.58))),369+i*147,word,146,[WHITE,MINT][i],'b',919,'lm')
    line(im,133,639,1032,639,EDGE,3)
    write(im,133,724,'Restart the application?',60,WHITE,'b',900,'lm')
    phase=a>.53
    chip(im,134,806,('B   TRACE THE ROUTE' if phase else 'A   RESTART NOW'),MINT if phase else ORANGE,480)
    for i in range(2):disc(im,970+i*37,833,10,MINT if i==int(phase) else EDGE)
    x=1153;y=164+round(64*(1-ease(t/.6)))
    rb(im,x,y,679,534,34,WHITE)
    write(im,x+49,y+62,'Your cart',48,BG,'b',435,'lm')
    rb(im,x+42,y+116,592,137,19,'#e1e9e9')
    # A geometric shopping bag with a real arc handle
    rb(im,x+82,y+160,78,64,7,'#17506a');ImageDraw.Draw(im).arc((x+99,y+136,x+145,y+186),180,360,fill=BG,width=6)
    write(im,x+192,y+183,'1 item',41,BG,'b',240,'lm')
    write(im,x+592,y+183,'€24',43,BG,'m',160,'rm')
    rb(im,x+42,y+286,592,128,20,BG)
    for k in range(12):
        o=t*4.4+k*math.pi/6;disc(im,x+172+29*math.cos(o),y+350+29*math.sin(o),3+k*.48,MINT)
    write(im,x+232,y+348,'Processing',45,WHITE,'b',362,'lm')
    write(im,x+337,y+471,'SHOPPER VIEW',26,'#375569','m')
    if a>.25:
        y=730+round(100*(1-ease((a-.25)*18)))
        rb(im,x,y,679,204,31,'#103e3a',MINT,3)
        write(im,x+44,y+52,'DIRECT TEST',29,MINT,'m',460,'lm')
        write(im,x+44,y+128,'200   /cart',65,WHITE,'m',440,'lm')
        paste(im,byte('sus',170),x+475,y+18)
def tile(im,x,y,c,k):
    d=ImageDraw.Draw(im)
    for dy,col in [(20,'#081623'),(9,'#285663'),(0,c)]:
        d.polygon([(x-158,y+dy),(x,y-67+dy),(x+158,y+dy),(x,y+67+dy)],fill=col)
    if k==0:
        rb(im,x-92,y-130,184,121,13,WHITE,BG,6);rb(im,x-77,y-112,154,84,6,BG)
        line(im,x-92,y-7,x+92,y-7,BG,12);write(im,x,y-70,'>_',45,MINT,'m')
    if k==1:
        for i in (-1,1):
            rb(im,x+i*75-14,y-135,32,144,6,BG,WHITE,4)
        rb(im,x-108,y-154,216,49,10,WHITE)
        for k in range(3):disc(im,x-35+k*35,y-130,8,BG)
        for q in range(2):
            u=y-66+q*28
            line(im,x-43,u,x+43,u,BG,7);line(im,x+27,u-12,x+43,u,BG,7);line(im,x+27,u+12,x+43,u,BG,7)
    if k==2:
        for j in range(3):
            u=y-144+j*51;rb(im,x-92,u,184,48,9,BG,WHITE,3)
            disc(im,x-66,u+24,7,c);line(im,x-38,u+24,x+61,u+24,WHITE,4)
def route(z,im,t):
    n=z.j+1;p=t/z.d
    data={4:[('Internal test','Direct address'),('Front door','Skipped'),('Application','Responds')],
          73:[('Local client','GET /checkout'),('Gateway','Forward /cart'),('Cart','Local server')]}
    labels=data[n] if n in data else [pair(k) for k in z.it]
    for j in (0,1):
        x=340+620*j
        for k in range(13):
            rb(im,x+158+24*k,516,14,5,2,EDGE if n==4 else MUTE)
    if n==4:
        line(im,340,350,340,300,MINT);line(im,340,300,1580,300,MINT);line(im,1580,300,1580,350,MINT)
        disc(im,340+1240*((t*.24)%1),300,14,WHITE)
    for i,(l,r) in enumerate(labels):
        x=340+620*i;col=([MINT,Y,BLUE][i])
        if n==4 and i==1:col=MUTE
        if n==33 and i==2:col=ORANGE
        if n==80 and i==2:col=Y
        tile(im,x,516-round(5*math.sin(t*1.6+i)),col,i)
        write(im,x,673,l,47,WHITE,'b',520)
        if p>.15*i:
            tag(im,x-230,728,460,74,r,col,BG,36,'m')
    if n!=4:
        leg=(t*.34)%2;j=int(leg)
        xx=498+620*j+304*(leg-j)
        disc(im,xx,517,24,BG,MINT,4);disc(im,xx,517,10,MINT)
        if n==33 and leg>1.65:
            for a in [-1,1]:line(im,1400-18,517+a*18,1400+18,517-a*18,ORANGE,8)
    if n==4:chip(im,788,270,'DIRECT REQUEST',MINT,344)
def board(z,im,t):
    n=z.j+1; p=t/z.d
    pairs={8:('01','Reproduce','02','Retest'),14:('8080','Listening','8081','Reserved'),17:('80','Service port','?','Target port'),20:('8081','Configured target','8080','Listening socket'),25:('200','HTTP status','cart-v7','Body marker'),40:('8081','Fault','8080','Restore'),48:('shop','Known context','shops','New ticket'),49:('shop','Known context','shops','New ticket'),57:('shop','8080','stage','8081'),65:('/cart','Original path','/cash','New path'),66:('/cart','GET on 8080','/cash','GET on 8080')}
    a,b,c,d=pairs[n]
    for i,(label,v) in enumerate(((b,a),(d,c))):
        x=94+i*903;y=295+round(54*(1-ease((t-.18*i)/.52)))
        col=(MINT if i==0 else ORANGE) if n!=20 else (ORANGE if i==0 else MINT)
        if n in (25,8,40):col=(BLUE if not i else MINT)
        rb(im,x,y,826,490,34,PANEL,EDGE,3)
        write(im,x+53,y+70,label,44,WHITE,'b',692,'lm')
        line(im,x+53,y+140,x+770,y+140,EDGE,3)
        L=len(v);w=min(139,round(701/L));q=x+413-L*w/2
        for j,ch in enumerate(v):
            mask=n==20 and j==L-1 and p<.44
            hot=(n in [20,14,40] and j==L-1) or (n in [65,66] and j>=3) or (n in [48,49] and i==1 and j==L-1)
            y1=y+198+int(32*(1-ease((t-.35-j*.12)/.5)))
            rb(im,q+w*j,y1,w-9,174,16,col if hot and not mask else BG)
            write(im,q+w*(j+.5)-5,y1+80,'?' if mask else ch,113,BG if hot and not mask else WHITE,'m',w-14)
        rb(im,x+53,y+426,720,8,4,EDGE)
        rb(im,x+53,y+426,round(720*clamp((p-i*.23)*1.6)),8,4,col)
    disc(im,958,548,55,WHITE);write(im,958,548,'vs' if n not in (8,25) else '+',39,BG)
def replay(z,im,t):
    n=z.j+1;p=t/z.d
    seq={42:[('Baseline','8080','200'),('Fault','8081','Refused'),('Repair','8080','200')],
         69:[('Cases','6','Total'),('Attempts','4','Two stopped'),('Cart hits','3','One refused')]}
    for i,(actor,target,verdict) in enumerate(seq[n]):
        x=88+i*595;c=[MINT,ORANGE,BLUE][i];y=289
        rb(im,x,y,545,512,24,PANEL,EDGE,3)
        chip(im,x+37,y+37,actor,c,295)
        write(im,x+270,y+225,target,132,WHITE,'m',450)
        f=ease((p-.11-i*.234)*9)
        if f:tag(im,x+42,y+344+int(30*(1-f)),460,92,verdict,c,BG,47,'b')
        for k in range(6):
            disc(im,x+78+77*k,y+472,10,c if k<6*f else EDGE)

def receipt(z,im,t):
    n=z.j+1;p=t/z.d
    data={27:('200','BASELINE',MINT),34:('TCP','REFUSED',ORANGE),41:('200','REPAIRED',MINT),51:('0','CALLS',Y),61:('HOLD','MISSING INPUT',Y),67:('404','WRONG PATH',ORANGE),75:('503','GATEWAY',ORANGE),77:('200','GATEWAY',MINT)}
    status,who,c=data[n]
    rb(im,88,284,1110,532,28,'#060f18',EDGE,3)
    for i,col in enumerate((ORANGE,Y,MINT)):disc(im,136+i*34,333,10,col)
    write(im,260,333,'demo.py   /   recorded output',28,MUTE,'m',810,'lm')
    line(im,90,378,1196,378,EDGE,3)
    for i,row in enumerate(z.it):
        n1=clamp((p-.025-i*.083)*13)
        if n1:
            y=420+i*(365//len(z.it))
            write(im,128,y,'%02d'%(i+1),26,MUTE,'m',64,'lm')
            write(im,210,y,row[:math.ceil(n1*len(row))],39,c if i==len(z.it)-1 else WHITE,'m',934,'lm')
    rb(im,1247,284,580,532,30,PANEL,EDGE,3)
    angle=360*ease(p*1.72)
    draw=ImageDraw.Draw(im);bounds=(1371,351,1703,683)
    draw.ellipse(bounds,outline=EDGE,width=11)
    draw.arc(bounds,-90,-90+angle,fill=c,width=11)
    if p>.32:write(im,1537,511,status,113,c,'t',279)
    else:write(im,1537,511,'...',92,MUTE,'m')
    chip(im,1330,716,who if p>.32 else 'READING',c,418)
def predict(z,im,t):
    end=z.rev;a=t>=end
    for i,row in enumerate(z.it):
        x=90+int(60*(1-ease((t-i*.22)/.46)));y=290+i*177
        col=MINT if a and z.q[0]==i else Y if not a else MUTE
        rb(im,x,y,1240,148,25,MINT if a and z.q[0]==i else PANEL,EDGE,3)
        tag(im,x+19,y+20,109,108,chr(65+i),BG,col,56,'m')
        write(im,x+166,y+72,row,51,BG if a and z.q[0]==i else WHITE,'b',1026,'lm')
    disc(im,1590,514,192,BG,EDGE,10)
    ImageDraw.Draw(im).arc((1398,322,1782,706),-90,-90+360*clamp(t/end),MINT if a else Y,width=11)
    if a:write(im,1590,502,chr(65+z.q[0]),186,MINT,'b')
    else:paste(im,byte('ask' if t%3.8>.17 else 'blink',304),1438,357+6*math.sin(3*t))
    chip(im,1395,737,'ANSWER' if a else 'YOUR CALL',MINT if a else Y,390)
    if a:paste(im,z.note,70,850)
    else:write(im,90,905,'Choose A, B or C before the reveal.',42,MUTE,'b',1600,'lm')
def draw(z,t):
    n=z.j+1
    im=z.base.copy()
    if n==1:opening(z,im,t)
    else:
        titlebar(z,im,t)
        if z.k=='quiz':predict(z,im,t)
        else:
            if n==80:
                for i,(a,b,c) in enumerate([('Direct cart','200',MINT),('Gateway','503 then 200',BLUE),('Public path','Untested',Y)]):
                    x=90+596*i
                    rb(im,x,312,544,448,34,PANEL,EDGE,3)
                    write(im,x+272,398,a,49,WHITE,'b',475)
                    if t/z.d>.185*i:
                        write(im,x+272,551,b,76,c,'t',455)
                    rb(im,x+57,665,int(430*clamp((t/z.d-.185*i)*2)),8,4,c)
            elif n in [3,4,11,19,33,54,73]:route(z,im,t)
            elif n in [42,69]:replay(z,im,t)
            elif n in [27,34,41,51,61,67,75,77]:receipt(z,im,t)
            else:board(z,im,t)
            note(z,im,t)
    return im
SPECIAL={80,1,3,4,8,11,14,17,19,20,25,27,33,34,40,41,42,49,51,54,57,61,65,67,69,73,75,77}

