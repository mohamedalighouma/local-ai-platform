from draw import *

def traffic(t):
    head(1,'Networking',('How traffic reaches ','a Pod'),'Four logical routes to the same application',t*3)
    data=[
      ('ClusterIP','Inside the cluster',[(cube,'Client Pod',BLUE),(service,'Service IP',MINT)],'TCP'),
      ('NodePort','Through a port on a node',[(screen,'Client',BLUE),(node,'Node IP',GOLD)],'31080'),
      ('LoadBalancer','A node-based example',[(internet,'Client',BLUE),(cloud,'Cloud LB',MINT),(node,'NodePort',GOLD)],''),
      ('Ingress','Route by host and path',[(screen,'Browser',BLUE),(gate,'Controller',GOLD),(service,'Service',MINT)],'')]
    for j,(title,desc,things,tag) in enumerate(data):
        y=222+j*252;cy=y+143
        box(0,y,W,252,[white,paper,white,paper][j])
        line([(44,y),(1036,y)],rule,2)
        tx(48,y+56,'0'+str(j+1),31,'M',teal)
        tx(109,y+58,title,46,'H')
        right(1030,y+48,desc,30,'I',sub,528)
        coords=[109,517] if len(things)==2 else [109,381,654]
        q=t*6+.33*j+.11;part=q%1
        left=coords[-1];fork=(left+816)*.5
        for k,xx in enumerate(coords):
            if k+1<len(coords):
                rail([(xx+59,cy),(coords[k+1]-57,cy)],steel,3.8,[9,8])
        if tag:mid((109+517)/2,cy-19,tag,24,'M',green)
        if j==3:mid(245,cy-19,'/api',23,'M',green)
        line([(left+58,cy),(fork,cy)],steel,3.5)
        for k in range(2):
            dy=cy+(-46 if not k else 46)
            pts=[(fork,cy),(fork+50,dy),(860,dy)]
            active=(int(q)%2==k)
            rail(pts,teal if active else metal,3.6)
            if active:
                route=[(107,cy),(fork,cy)]+pts[1:]
                packet(route,part,1.23)
            act=1 if active and part>.84 else 0
            k0=clamp((part-.83)/.17)
            if act:circ(909,dy,37+10*k0,None,green,5*(1-k0)+1)
            cube(909,dy,60+act*8*lift(k0),MINT if active else PEARL)
            tx(954,dy+9,'Pod '+('A' if not k else 'B'),25,'B',green if active else sub,'l',94)
        for i,(ico,label,pal) in enumerate(things):
            xx=coords[i];d=abs(part*800-(xx-109))
            ico(xx,cy,81+9*(1-ease(d/68)),pal)
            mid(xx,y+226,label,30,'B',ink,212)
    foot()

def identity(t):
    head(2,'Workloads',('Is it the ','same Pod?'),'One deletion, two controllers, two naming rules',t*2)
    box(0,222,W,865,white)
    for j,(name,desc) in enumerate([('Deployment','Interchangeable replicas'),('StatefulSet','Stable ordinal per replica')]):
        x=278+j*524
        box(x-245,245,490,114,pale if not j else peach,16)
        mid(x,300,name,46,'H',green if not j else ink)
        mid(x,339,desc,27,'I',sub,460)
    line([(540,378),(540,1062)],rule,2)
    for k,(label,labels) in enumerate([
        ('01   BEFORE DELETION',[['…krf52','…wj9b2','…p8t4z'],['db-0','db-1','db-2']]),
        ('02   DELETE THE MIDDLE POD',[['…krf52','','…p8t4z'],['db-0','','db-2']]),
        ('03   REPLACEMENT',[['…krf52','…d8m6x','…p8t4z'],['db-0','db-1','db-2']])]):
        y=392+k*190
        line([(44,y),(1036,y)],rule,2)
        l=width(label,'M',23)+51;box(540-l/2,y-17,l,34,white)
        mid(540,y+8,label,23,'M',green)
        for j in range(2):
            x=278+j*524
            for i in range(3):
                X=x+(i-1)*155;Y=y+75
                at=t*2%1
                if k==1 and i==1:
                    circ(X,Y,39,peach)
                    arc(X,Y,42,t*720,254,orange,3)
                    mark(X,Y,1.6,orange,None,'x')
                    mid(X,y+150,'deleted',25,'B',orange)
                    if .24<at<.46:
                        z=(at-.24)/.22
                        for b in range(6):
                            ang=b*pi/3
                            circ(X+cos(ang)*(29+55*z),Y+sin(ang)*(29+35*z),7*(1-z),orange)
                    continue
                scale=81 if i==1 else 68
                if i==1:
                    if k==2:scale*=.30+.70*ease((at-.46)/.13) if .26<at<.59 else 1
                    if k==0:scale+=lift(at*4)*6 if at<.25 else 0
                    if k==2:
                        ellipse(X,Y+39,48,13,pale)
                        if .58<at<.78:arc(X,Y,46+18*(at-.58)/.2,-90,315,teal,3)
                cube(X,Y,scale,(GOLD if j else MINT) if i==1 else BLUE)
                mid(X,y+150,labels[j][i],26,'M',ink if i==1 else sub,150)
            if k<2:
                p=[(x+68,y+72),(x+68,y+207),(x+34,y+227)]
                rail(p,rule,2.4,[4,6])
                if k*.24<at<k*.24+.24:packet(p,(at-k*.24)/.24,.65)
    for j in range(2):
        x=278+j*524
        box(x-242,959,484,112,pale if not j else peach,16)
        if not j:layers(x-178,1015,68,MINT)
        else:disk(x-178,1015,68,GOLD)
        tx(x-122,1006,'New name' if not j else 'Same name',34,'H')
        tx(x-122,1045,'Same application role' if not j else 'db-1 reuses its PVC',26,'I',sub,'l',348)
    tips('What changes in both cases?', 'The replacement Pod gets a new UID, even if its name stays the same.')
    foot()

def probes(t):
    head(3,'Container health',('Which probe ','restarts it?'),'One container with all three probes configured',t*2)
    box(0,222,W,865,white)
    data=[('startupProbe','Has the application started?',['Wait','Wait','Pass'],'Readiness and liveness can now begin.',clock),
          ('readinessProbe','Should it receive traffic?',['Ready','Fail','Ready'],'Traffic pauses and returns. No restart.',service),
          ('livenessProbe','Can the process recover?',['Fail','Fail','Fail'],'Three failures trigger a container restart.',monitor)]
    for i,(name,desc,values,conclusion,ico) in enumerate(data):
        y=222+288*i;cy=y+140
        if i==1:box(0,y,W,288,'#eff7f3')
        line([(49,y),(1030,y)],rule,2)
        tx(48,y+60,name,44,'H')
        right(1030,y+56,desc,29,'I',sub,538)
        u=clamp(t*3-i)
        line([(146,cy),(928,cy)],metal,4,[8,9])
        if u>0:line([(146,cy),(146+780*u,cy)],green,4)
        ico(95,cy,87,[MINT,BLUE,GOLD][i])
        for j,v in enumerate(values):
            x=268+j*228;on=u>(x-146)/780;new=clamp((u-(x-146)/780)/.12)
            if 0<new<1:circ(x,cy,39+11*new,None,orange if v=='Fail' else green,3)
            if v=='Wait':col=steel;bg=faint;typ='pause'
            elif v=='Fail':col=orange;bg=peach;typ='x'
            else:col=green;bg=pale;typ='tick'
            circ(x,cy,31,col if on else bg,col,3)
            mark(x,cy,1.4,white if on else col,None,typ)
            mid(x,cy+74,v,29,'B',col)
        if u>.0 and u<1:packet([(146,cy),(925,cy)],u,1)
        if i==2:
            arc(963,cy,45,t*720,300,orange,4)
        size=65+lift(u)*12
        if i==2 and u>.79:size*=1-.8*lift((u-.79)/.21)
        cube(963,cy,size,GOLD if i==2 else MINT)
        mid(540,y+260,conclusion,32,'B',ink,970)
    tips('Example settings','Failure thresholds are 1 for readiness and 3 for liveness. The restart policy is Always.')
    foot()

def gitops(t):
    head(4,'GitOps',('Will Argo CD ','undo it?'),'Auto-sync is on. Someone scales the app by hand.',t*2)
    box(0,222,W,865,white)
    box(38,249,1004,226,ink,18);grid(68,271,938,185,24)
    git(131,344,105,GOLD)
    tx(216,325,'DESIRED IN GIT',24,'M',mint)
    tx(215,383,'3 replicas',54,'H',white)
    rail([(501,348),(693,348)],mint,3)
    packet([(501,348),(693,348)],(t*4)%1,1.2)
    for i in range(3):cube(754+i*95,347-8*sin(t*4*pi-i),80,MINT)
    mid(540,444,'Single source   /   No new commit   /   No autoscaler',24,'M',white,936)
    for j in (0,1):
        cy=503+288*j
        line([(48,cy),(1032,cy)],rule,2)
        tx(49,cy+54,'selfHeal',42,'H',ink)
        badge(231,cy+20,106,'true' if j else 'false',pale if j else peach,green if j else orange)
        right(1031,cy+51,'Automatic correction' if j else 'Drift detected',30,'I',sub,570)
        xs=[154,542,920];u=(t*2)%1
        for k in range(2):
            p=[(xs[k]+116,cy+149),(xs[k+1]-115,cy+149)]
            rail(p,teal if j or k==0 else orange,3.5,[9,7])
            start=k*.42
            if start<=u<=start+.38:packet(p,(u-start)/.38,1.12)
            mid((xs[k]+xs[k+1])/2,cy+119,'Edit' if k==0 else ('Sync' if j else 'Wait'),25,'M',green if k==0 or j else orange,130)
        for k,n in enumerate([3,5,3 if j else 5]):
            x=xs[k];yy=cy+150
            if k==1 and .39<u<.57:
                a=(u-.39)/.18
                for m in (-1,1):circ(x+58*m,yy-30,31+13*a,None,orange,3-2*a)
            for m in range(3):cube(x+(m-1)*61,yy+18,59,MINT)
            if n==5:
                for m in (-1,1):
                    cube(x+31*m,yy-37,56+lift(u*3)*6,GOLD)
            if j and k==2 and .7<u<.91:
                z=1-ease((u-.7)/.21)
                for m in (-1,1):cube(x+31*m,yy-37-22*(1-z),56*z,GOLD)
            mid(x,cy+256,['3 in sync','5 live','3 restored' if j else '5 stay live'][k],32,'B',orange if n==5 else green,285)
    tips('When Git owns the replica count','With selfHeal enabled, a permitted sync can restore the declared count.')
    foot()

FEATURES={'traffic':traffic,'identity':identity,'probes':probes,'gitops':gitops}
