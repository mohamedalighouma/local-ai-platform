"""Directed teaching beats in a single visual language. One cue at a time."""
from premium import *
from functools import lru_cache
import math
chapters=['THE INCIDENT','THE LAB','PORTS','THE CONTROL','THE FAULT','THE FIX','IDENTITY','EVIDENCE','HTTP','THE RETEST']
pathlabels=['Find the missing hop','Isolate a test server','Compare the ports','Prove the baseline','Break one thing','Reverse the change','Check the namespace','Question the note','Trace the response','Test the full route']
def lower(im,z,t):
    # The rail reflects the real duration of every segment including quiz holds.
    c=z.ci
    co=ACC[c]
    rb(im,0,981,W,99,0,BG)
    now=z.tm['begin']+t
    write(im,90,1030,'%02d   /   %s'%(c+1,chapters[c]),29,co,'m',396,'lm')
    for i in range(10):
        x=524+111*i
        f=clamp((now-z.bounds[i])/(z.bounds[i+1]-z.bounds[i]))
        rb(im,x,1026,97,9,4,EDGE);rb(im,x,1026,round(f*97),9,4,co if i==c else MUTE)
        if i==c:disc(im,x+round(f*97),1030,9,co)
    write(im,1824,1029,'%02d:%02d'%divmod(int(now),60),31,WHITE,'m',170,'rm')
def beat(z,i,fallback):
    return sum(z.tm[l][i][0] for l in ['en','fr'])/2 if all(len(z.tm.get(l,()))>i for l in ('en','fr')) else z.d*fallback
def pointer(im,x,y,col):
    d=ImageDraw.Draw(im);d.polygon([(x,y),(x+18,y+47),(x+25,y+28),(x+45,y+22)],fill=col,outline=BG,width=3)
def footer(im,text,col=MINT):
    rb(im,88,839,1744,98,24,'#1b3341')
    disc(im,136,889,13,col)
    write(im,180,888,text,42,WHITE,'b',1595,'lm')
def outline(im,x,y,w,h,co):
    rb(im,x,y,w,h,31,PANEL,co,3)
def ribbon(im,x,y,w,active,col,txt):
    rb(im,x,y,w,64,16,col if active else '#263f50')
    write(im,x+w//2,y+31,txt,30,BG if active else WHITE,'m',w-26)
def digit(im,x,y,ch,w,h,col,op=True):
    rb(im,x,y,w,h,17,col if op else BG)
    write(im,x+w/2,y+h/2-5,ch,round(w*1.14),BG if op else WHITE,'m',w-16)
def compare(z,im,t,n):
    # Hide the discriminating character until the spoken cue.
    left,right,a,b,hint={
    14:('8080','8081','Cart listener','Reserved port','The second port is reserved without a listening server.'),
    20:('8081','8080','Configured target','Observed listener','Keep the listener fixed. Which field would you edit?'),
    49:('shop','shops','Known namespace','New ticket','One extra letter changes the lookup key.'),
    65:('/cart','/cash','Working path','New path','Same destination. Will the handler run?'),
    66:('/cart','/cash','Original request','New request','Only the path changed. Both requests go to port 8080.')
    }[n]
    at=beat(z,2,.4) if n in [20,49] else beat(z,3,.50) if n==65 else beat(z,1,.28)
    for k,(value,name) in enumerate([(left,a),(right,b)]):
        col=(ORANGE if not k else MINT) if n==20 else (MINT if not k else ORANGE)
        x=88+k*900
        outline(im,x,296,844,479,col if t>=at else EDGE)
        write(im,x+53,368,name,50,WHITE,'b',732,'lm')
        w=130 if len(value)==4 else 118;step=w+12;cx=x+(844-step*len(value))//2+6
        for j,ch in enumerate(value):
            selected=(j==3 if n in (20,14) else j>=3 if n in (65,66) else k==1 and j==4)
            show=(not selected or t>=at or (k==0 and n!=20))
            amt=ease((t-at)/.42)
            y=442+round(22*(1-amt)) if selected and show and t>=at else 442
            digit(im,cx+j*step,y,ch if show else '?',w,185,col,selected and show)
            if selected:
                rb(im,cx+j*step,642,round(w*amt),7,3,col)
        status={14:['LISTENING','NO LISTENER'],20:['RULE','RUNTIME'],49:['KNOWN','VERIFY FIRST'],65:['GET   /   8080','GET   /   8080'],66:['GET   /   8080','GET   /   8080']}[n][k]
        write(im,x+422,705,status,31,col,'m',690)
    if t<at:
        footer(im,{14:'Predict the outcome on the second port.',20:'Look at the last digit of each port.',49:'Find the added letter.',65:'Keep port 8080. What else can change?',66:'Compare the two paths.'}[n],Y)
    else:
        footer(im,hint)
        if t-at<3:pointer(im,1570+round(46*(1-ease((t-at)/.6))),590+round(5*math.sin(4*t)),WHITE)
def service(z,im,t,n):
    focus=1 if t>beat(z,2,.42) else 0
    if n==18 and t>beat(z,4,.83):focus=0
    if n==24:focus=1
    outline(im,88,298,875,487,EDGE)
    if n==24:
        rows=[('PROPOSED DIFF',MUTE),('- targetPort: 8081',ORANGE),('+ targetPort: 8080',MINT),('  port: 80',WHITE)]
        for i,(s,c) in enumerate(rows):
            if i==2 and t<1.6:continue
            write(im,144,370+106*i,s,53 if i else 30,c,'m',765,'lm')
    elif n==17:
        for i,(label,num,c) in enumerate([('PUBLIC NUMBER','80',BLUE),('EXTENSION','?',Y)]):
            y=340+207*i;rb(im,132,y,784,179,25,BG)
            write(im,170,y+90,label,36,c,'m',489,'lm')
            write(im,852,y+83,num,112,WHITE,'t',176,'rm')
    else:
        for i,x in enumerate(z.it):
            y=365+i*85
            if i==3+focus:rb(im,128,y-38,795,78,15,'#184646')
            write(im,146,y,x,44,MINT if i==3+focus else MUTE if i==0 else WHITE,'m',735,'lm')
    x=1030
    outline(im,x,298,802,487,EDGE)
    for j,(label,num,c) in enumerate([('Service port','80',BLUE),('Target port','?' if n==17 else '8080' if n==24 and t>=1.6 else '8081',MINT if n==24 else Y)]):
        y=350+j*218
        rb(im,x+38,y,728,164,22,c if j==focus else BG)
        write(im,x+78,y+81,label,44,BG if j==focus else WHITE,'b',378,'lm')
        write(im,x+674,y+71,num,95,BG if j==focus else c,'t',290,'rm')
    line(im,1426,514,1426,568,EDGE,7);disc(im,1426,518+42*((t*.68)%1),8,WHITE)
    footer(im,'The client keeps the same number.' if n==17 else 'Read port first. Follow targetPort to the backend.' if n==18 else 'Illustrative diff only. Do not paste the signs into YAML.',Y if n==24 else MINT)
def steps(z,im,t,n):
    seq={
    8:[('01','Reproduce','See the failure'),('02','Reverse','Undo one change'),('03','Retest','Use the same path')],
    40:[('A','8080','cart-v7'),('B','8081','Refused'),('A','8080','Predict the body')],
    41:[('A','8080','cart-v7'),('B','8081','Refused'),('A','8080','cart-v7')],
    80:[('01','Direct','200   /cart'),('02','Gateway','503  to  200'),('03','Store','Still untested')]}[n]
    for j,(tagnum,name,ans) in enumerate(seq):
        x=88+j*598;co=(MINT,BLUE,MINT)[j] if n==8 else (MINT,ORANGE,Y if n!=41 else MINT)[j]
        delay=j*.22 if n!=40 else (0,.48,beat(z,1,.35))[j]
        f=ease((t-delay)/.45)
        if not f:continue
        y=309+int(35*(1-f));outline(im,x,y,545,441,co)
        disc(im,x+80,y+78,42,co);write(im,x+80,y+78,tagnum,35,BG,'m')
        write(im,x+272,y+205,name,98,WHITE,'t',475)
        ribbon(im,x+27,y+323,491,True,co,ans)
        if j<2:
            line(im,x+545,y+211,x+598,y+211,EDGE,6);disc(im,x+545+round(53*((t*.66)%1)),y+211,8,co)
    text={8:'What result would convince you to close the incident?',40:'Same server. What do you expect on the third call?',41:'The marker returns when the original target returns.',80:'Retest the journey that failed before closing the ticket.'}[n]
    footer(im,text,Y if n==40 else MINT)
def close(z,im,t):
    a=beat(z,3,.58)
    if t<a:return steps(z,im,t,80)
    f=ease((t-a)/.45);y=311+int(54*(1-f))
    outline(im,88,y,1744,470,MINT)
    write(im,155,y+86,'NEXT INVESTIGATION',33,MINT,'m',950,'lm')
    write(im,148,y+202,'One book. Two searches.',92,WHITE,'b',1150,'lm')
    write(im,151,y+337,'Staff can open it. The kiosk cannot find it.',43,MUTE,'b',1142,'lm')
    for j,c in enumerate([BLUE,MINT,Y]):
        x=1389+j*98;ty=y+135-22*j
        rb(im,x,ty,82,262,12,c)
        for k in (22,201,220):rb(im,x+12,ty+k,58,8,3,BG)
    bx=1540+int(70*math.sin((t-a)*1.45));by=y+208
    disc(im,bx,by,93,None,WHITE,15);line(im,bx+66,by+66,bx+157,by+157,WHITE,20)
    footer(im,'Which request would you trace first?',Y)
mine={8,14,17,18,20,24,40,41,49,65,66,80}
def stage(im,z,t):
    n=z.j+1
    titlebar(z,im,t)
    if n in {14,20,49,65,66}:compare(z,im,t,n)
    elif n in {17,18,24}:service(z,im,t,n)
    elif n==80:close(z,im,t)
    else:steps(z,im,t,n)
    # Shift the viewer's attention as the scene changes from observation to decision.
    cues={
    8:('Can you trigger the same failure on demand?','Now undo one change and repeat the original test.'),
    14:('Two neighboring ports. Only one accepts a connection.','A reserved socket keeps another application out.'),
    17:('The customer always calls the published number.','The extension selects where the call goes next.'),
    18:('The client calls port 80. Follow the blue field.','The backend target is 8081. Is a server listening there?'),
    20:('Compare the shared prefix. What can the last digit tell us?','One number comes from the rule. One comes from the server.'),
    24:('Read the minus and plus signs as a before and an after.','Change one argument in the local test.'),
    40:('A pass and a failure. Can the first result be repeated?','Switch back to the original target without a restart.'),
    41:('The response body is cart-v7 again.','Same method. Same path. Same process.'),
    49:('Read the short name first. Where does it end?','This ticket adds an s to the namespace name.'),
    65:('Can the server receive a request and still return an error?','Keep the target. Change the last two letters of the path.'),
    66:('Same host and port. Look at what comes after the slash.','The client requests a different resource on the same server.')}
    if n in cues and t<.69*z.d:
        mark=beat(z,2,.43)
        step=int(t>=mark)
        footer(im,cues[n][step],(BLUE,Y)[step])
        rb(im,181,921,round(355*ease((t-(mark if step else 0))/.75)),5,2,(BLUE,Y)[step])
