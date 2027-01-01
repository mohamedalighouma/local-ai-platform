from draw import *

def heading(p,t,dark):
    box(0,0,W,H,white)
    box(0,0,W,245,ink)
    grid(848,20,208,206,23,steel)
    line([(49,49),(84,49)],mint,5)
    tx(101,58,'KUBERNETES  /  '+p['section'].upper(),25,'M',mint,'l',720,.65)
    right(1030,58,'%03d   /   260'%p['number'],23,'M',white)
    title=p['title']
    ss=split(title,77,'H',800)
    if len(ss)==1:
        tx(47,176,title,81,'H',white,'l',808)
    else:
        z=min(72,805/(max(width(a,'H',1,-.032) for a in ss)))
        tx(47,148-0.18*z,ss[0],z,'H',white,'l',805)
        tx(47,148+.87*z,ss[1],z,'H',mint,'l',805)
    mini(945,155,t*3,.83)

def glyphs(p):
    if p.get("icons"):return [ICONS[n] for n in p["icons"]]
    seq=[]
    for i,(l,d) in enumerate(p['lines']):
        g=icon_for(l)
        if g in seq or g==cube:
            alt=icon_for(d)
            if alt not in seq and alt!=cube:g=alt
        if g in seq:
            for alt in (icon_for(p['section']),icon_for(p['title']),[page,layers,cube][i],service,node):
                if alt not in seq:
                    g=alt;break
        seq.append(g)
    return seq

def flow(p,t,items,seq):
    y=371
    box(0,245,W,266,pale)
    grid(22,270,1044,222,25,'#bfded4')
    xs=[171,540,909]
    for i in [0,1]:
        a=xs[i]+79;b=xs[i+1]-79
        rail([(a,y),(b,y)],green,4,[10,9])
    u=(t*2+.037)%1
    for i,x in enumerate(xs):
        ph=u*2-i;gain=max(0,1-abs(ph)/.33)
        circ(x,y,76+9*gain,white,green if gain>.15 else rule,3.8)
        seq[i](x,y,93+24*gain,[BLUE,GOLD,MINT][i])
        mid(x,491,items[i][0],31,'B',ink,309)
    if u<.96:packet([(xs[0]+74,y),(xs[-1]-74,y)],u/.96,1.35)
    for i,(l,d) in enumerate(items):
        top=511+i*192
        active=abs(u-i*.5)<.225
        if i==1:box(0,top,W,192,paper)
        if active:box(0,top,10,192,green)
        line([(49,top),(1031,top)],rule,2)
        mid(91,top+105,'%02d'%(i+1),39,'M',green if active else steel)
        tx(159,top+59,l,43,'H',ink,'l',862)
        para(161,top+121,d,34,854)
def compare(p,t,items,seq):
    u=t*3
    for i,(l,d) in enumerate(items):
        y=245+i*280;cy=y+140;at=(u-i)%3
        high=0 if at>1 else lift(at)
        bg=[white,pale,white][i];col=[green,orange,steel][i];pal=[MINT,GOLD,BLUE][i]
        box(0,y,W,280,bg);line([(47,y),(1030,y)],rule,2)
        if p['number']%2==0:
            x=164
            for z in range(2):
                v=cy+52-z*15
                path([(x-102,v),(x,v+49),(x+102,v),(x,v-49)],pal[z],ink,2.7)
            seq[i](x,cy-24-15*high,121+8*high,pal)
            X=317
            tx(X,y+106,l,52,'H',ink,'l',703)
            para(X+1,y+185,d,35,702)
            rail([(X+1,y+47),(X+140,y+47)],col,3,None,False)
            circ(X+1+139*((t*3+i/3)%1),y+47,7+2*high,col)
            right(1026,y+56,'0'+str(i+1),26,'M',col)
        else:
            x=900
            circ(x,cy,95,white,rule,3)
            arc(x,cy,96,360*t*(1+i)-90,80+225*high,col,6)
            a=radians(360*t*(1+i)-10+225*high)
            circ(x+96*cos(a),cy+96*sin(a),10,amber,ink,2)
            seq[i](x,cy,124+14*high,pal)
            tx(49,y+56,'0'+str(i+1),28,'M',col)
            line([(105,y+47),(194,y+47)],col,3)
            tx(46,y+119,l,55,'H',ink,'l',689)
            para(49,y+193,d,35,679)
def timeline(p,t,items,seq):
    box(0,245,W,842,paper)
    box(0,245,238,842,ink)
    grid(15,266,205,817)
    yy=[387,666,945]
    u=t*2%1
    line([(122,267),(122,1062)],metal,3,[5,9])
    line([(122,267),(122,267+795*u)],mint,4)
    for i,((l,d),cy) in enumerate(zip(items,yy)):
        y=cy-140
        if i>0:line([(283,y),(1031,y)],rule,2)
        g=clamp(1-abs(u*3-i-.5)*1.75)
        circ(122,cy,77+6*g,white,[mint,amber,mint][i],4+4*g)
        seq[i](122,cy,95+14*g,[MINT,GOLD,BLUE][i])
        tx(293,y+60,'STEP  0'+str(i+1),25,'M',green)
        tx(290,y+129,l,51,'H',ink,'l',730)
        para(292,y+202,d,35,715)
    packet([(122,267),(122,1062)],u,1.25,amber,ink)
def checklist(p,t,items,seq):
    u=t*3
    for i,(l,d) in enumerate(items):
        y=245+280*i;cy=y+140;state=clamp((u-i-.38)*3)
        if i==1:box(0,y,W,280,'#f2f7f5')
        line([(48,y),(1032,y)],rule,2)
        x=145
        seq[i](x,cy,131,[BLUE,MINT,GOLD][i])
        if i<=u<=i+1:
            a=(u-i)*360
            arc(x,cy,99,a,120,teal,4)
            circ(x+99*cos(radians(a+120)),cy+99*sin(radians(a+120)),9,amber,ink,2)
        box(940,cy-34,68,68,green if state>.04 else white,16,green,3.5)
        if state>0:mark(974,cy,1.85*state,white)
        tx(289,y+74,'CHECK  0'+str(i+1),23,'M',green)
        tx(287,y+133,l,49,'H',ink,'l',605)
        para(289,y+204,d,33,600)
def stack(p,t,items,seq):
    box(0,245,W,842,white)
    box(0,245,364,842,pale)
    grid(24,266,320,786,26,'#aacdc4')
    for i,(l,d) in enumerate(items):
        y=245+i*280;cy=y+142
        if i>0:line([(402,y),(1030,y)],rule,2)
        x=181;xx=397
        q=(t*2-i/3)%1
        b=lift(q)*18
        v=cy+42-b
        pal=[MINT,GOLD,BLUE][i]
        path([(x-127,v),(x-127,v+23),(x,v+78),(x+127,v+23),(x+127,v)],pal[2],ink,3)
        path([(x-127,v),(x-127,v+23),(x,v+78),(x,v+55)],pal[1],ink,3)
        path([(x-127,v),(x,v+55),(x+127,v),(x,v-55)],pal[0],ink,3)
        seq[i](x,cy-27-1.6*b,124,pal)
        line([(x+76,cy-18),(xx+52,cy-18)],green,3,[7,9])
        packet([(x+76,cy-18),(xx+52,cy-18)],q,.9)
        tx(xx+78,y+62,'0'+str(i+1),26,'M',green)
        tx(xx+77,y+136,l,48,'H',ink,'l',560)
        para(xx+78,y+207,d,32,552)
def annual(p,t):
    f={'flow':flow,'compare':compare,'stack':stack,'timeline':timeline,'checklist':checklist}[p['kind']]
    heading(p,t,True)
    f(p,t,p['lines'],glyphs(p))
    take=p['takeaway']
    if take.startswith(('kubectl ','helm ','kustomize ')):
        box(0,1085,W,147,pale)
        tx(46,1129,'COMMAND',23,'M',green)
        if len(take)<=52:tx(45,1190,take,35,'M',ink,'l',991)
        else:para(47,1176,take,30,988,'M',ink,lineheight=1.1)
    else:tips('Field note',take,1085)
    foot()
