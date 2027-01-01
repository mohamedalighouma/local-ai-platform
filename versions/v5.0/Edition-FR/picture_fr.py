"""Motion Studio V5.0. Evidence-led, native 1920x1080 artwork."""
import math, json, re
from pathlib import Path
from functools import lru_cache
from PIL import Image,ImageDraw,ImageFont,ImageColor
import numpy as np
import snippets,topology_fr as topology
R=Path(__file__).resolve().parent
W=1920;H=1080
M='#4DF1CC';A='#ffba72';B='#8ccaff';V='#c2abff';C='#ff8075';WHT='#f2f7fa';SOFT='#afc2d2';INK='#091728';PAPER='#faf6eb';O='#122840';LINE='#30485e';DEEP='#071220'
def clamp(z):return max(0.,min(1.,z))
def ease(t):return 1-(1-clamp(t))**3
def co(c):return ImageColor.getrgb(c)
def tint(a,b,f):return tuple(round(x+clamp(f)*(y-x)) for x,y in zip(co(a),co(b)))
@lru_cache(maxsize=256)
def font(sz,k='b'):
    return ImageFont.truetype(str(R/'fonts'/dict(b='DMSans_700Bold.ttf',m='DMMono_400Regular.ttf',t='BarlowCondensed_700Bold.ttf')[k]),sz,layout_engine=ImageFont.Layout.BASIC)
def tx(d,x,y,s,z=38,c=WHT,k='b',an='lm',fit=None):
    s=str(s).replace('→','›').replace('≠','!=').replace('’',"'").replace('“','"').replace('”','"')
    f=font(z,k)
    if fit and f.getlength(s)>fit:
        z=int(z*fit/max(f.getlength(s),1))
        while font(z,k).getlength(s)>fit:z-=1
        assert z>=19,(s,z)
        f=font(z,k)
    d.text((int(x),int(y)),s,font=f,fill=c,anchor=an)
def box(d,x,y,w,h,fill=O,b=LINE,r=22,sw=2):
    d.rounded_rectangle((x,y,x+w,y+h),radius=r,fill=fill,outline=b,width=sw)
def disk(d,x,y,r,c):d.ellipse((int(x)-r,int(y)-r,int(x)+r,int(y)+r),fill=c)
def tick(d,x,y,val,c,s=18):
    if val:d.line([(x-s,y),(x-s//4,y+s*3//4),(x+s,y-s*3//4)],fill=c,width=6,joint='curve')
    else:
        for i in [-1,1]:d.line([(x-s,y+i*s),(x+s,y-i*s)],fill=c,width=5)
@lru_cache(maxsize=4)
def back(key):
    yy,xx=np.mgrid[:135,:240]
    a=np.exp(-(((xx-190)/90)**2+((yy-28)/62)**2))
    b=np.exp(-(((xx-18)/104)**2+((yy-98)/55)**2))
    p=np.array([9,19,34])+a[:,:,None]*np.array(co(key))*.14+b[:,:,None]*np.array([8,14,24])
    im=Image.fromarray(p.astype('uint8')).resize((W,H),Image.Resampling.BICUBIC)
    d=ImageDraw.Draw(im,'RGBA')
    for i in range(-1200,2050,90):d.line([(i,0),(i+1150,1080)],fill=(120,170,190,10),width=1)
    for i in range(0,2000,44):
        for j in range(110,930,44):disk(d,i,j,1,(185,206,222,21))
    return im
@lru_cache(maxsize=20)
def mascot(e,size):
    return Image.open(R/'art'/('byte-'+e+'.webp')).convert('RGBA').resize((size,size),Image.Resampling.LANCZOS)
def byte(im,x,y,s,t,e):
    y=int(y+6*math.sin(2.5*t))
    col='blink' if (t+.65)%4.8<.16 else e
    pic=mascot(col,s)
    im.paste(pic,(int(x-s/2),int(y-s/2)),pic)
CAM={1:('DÉPLOIEMENT','1 POD EN MARCHE','0 DESTINATION PRÊTE','ON DÉPLOIE ?',C),16:('RELÈVE','5 SECONDES','AUCUN RÉSULTAT','RELEVÉ SUIVANT',B),25:('LE PIÈGE DU DÉLAI','20 SECONDES','1 TICKET','EST-CE SUFFISANT ?',A),36:('ET SI…','UN CADEAU','0,00 EUR','VÉRIFIEZ LA RÈGLE',M),45:('ROUTAGE','r41 A RÉPONDU','ANCIEN CHEMIN ?','RETROUVEZ LA TRACE',A),51:('CLÉ DE CHAMBRE','BON HÔTEL','MAUVAISE CHAMBRE','QUI A RÉPONDU ?',V),58:('ESSAI','COPIEZ LE FICHIER','MODIFIEZ UN CHAMP','QUEL RÉSULTAT ?',M),75:('PROCHAINE ENQUÊTE','release.zip','release.zip','QUELLE VERSION ?',B)}
DUO={
9:('5 SECONDES','Running','ready = false','20 SECONDES','Running','ready = true',C,M),
14:('AUCUNE ENTRÉE','[  ]','Aucune destination prête','DEUX ENTRÉES','[ 1, 2 ]','Hors du cadre de ce TP',C,A),
20:('CIBLE DU SERVICE','pod-7','Destination prête','RÉPONSE','pod-7','Version r42',B,M),
28:('01   DELAYED','BLOCAGE','Changement en mémoire','02   LATE','FEU VERT','Relecture du fichier',C,M),
35:('DELAYED','TEST IGNORÉ','Condition non remplie','BAD CHECKOUT','TEST REJOUÉ','Contenu non conforme',A,C),
40:('VERSION PRÉVUE','r42','Cible','APERÇU','r41','Version observée',M,C),
47:('DESTINATION','PRÊTE','Une seule cible admissible','APERÇU','INCONNU','Aucune preuve',M,A),
56:('CAISSE   /   A','r42','Lecteur opérationnel','CAISSE   /   B','r42','Lecteur non testé',M,A),
60:('RÉFÉRENCE','12,99 EUR','1 299 centimes','COPIE MODIFIÉE','12,99 USD','1 299 centimes',M,C),
64:('RÉFÉRENCE','3 champs','Contenu identique','HYPOTHÈSE','4 champs','Clé supplémentaire',M,A),
69:('BOOLÉEN','true','Type attendu','ENTIER','1','Refusé ici',M,C)}
@lru_cache(maxsize=5)
def skyline(k):return Image.open(R/'art'/(k+'.webp')).convert('RGB').resize((1800,1013),Image.Resampling.LANCZOS).crop((0,300,1800,780))
class Shot:
 def __init__(self,n,r,tm,c,evidence):
    self.n=n;self.r=r;self.tm=tm;self.length=tm['end']-tm['begin'];self.case=r['case'];self.ev=evidence[self.case];self.db=evidence
    self.k=k=r['kind'];self.index=(n-1)//5;self.chap=c['chapters'][self.index][2]
    self.ac=ac=dict(story=A,terminal=M,clock=A,quiz=V,receipt=M,map=B,inspect=B,compare=A)[k]
    self.quiz=c['quiz'].get(str(n));self.answer=tm.get('answer_fr',0)
    self.base=im=back(ac).copy();d=ImageDraw.Draw(im)
    box(d,70,48,142,52,ac,None,26);tx(d,141,74,'LAB 011',27,INK,'m','mm')
    tx(d,242,73,'%02d   /   '%(self.index+1)+self.chap.upper(),28,ac,'m',fit=850)
    tx(d,1848,56,'Mohamed Ali Ghouma',30,WHT,'b','rm');tx(d,1848,94,'INGÉNIEUR DEVOPS',21,SOFT,'m','rm')
    tx(d,68,181,r['title'],81,WHT,fit=1550)
    tx(d,1848,182,'%02d / 75'%n,28,SOFT,'m','rm')
    for j in range(15):
        x=72+j*119;box(d,x,1017,108,7,ac if j<self.index else '#2b4457',None,3)
    self.foot=im.crop((0,798,1920,970))
    self.caches={}
 def panel(self,step):
    if step in self.caches:return self.caches[step]
    n,r,k,ac=self.n,self.r,self.k,self.ac
    p=Image.new('RGB',(1800,480),INK);d=ImageDraw.Draw(p)
    if k=='map':
        for y in range(20,471,48):
            for x in range(20,1790,48):disk(d,x,y,1,'#305064')
    elif k=='story':
        tag,one,two,three,col=CAM[n]
        p=skyline(['night','purple','sea','rose'][n%4]).copy();d=ImageDraw.Draw(p)
        box(d,24,21,1115,438,'#0c1a2c','#355067',24)
        tx(d,78,79,tag+'    /    '+('VERSION A     VERSION B' if n==75 else 'SIMULATION'),28,col,'m')
        for j,(l,q) in enumerate([(one,M if n==1 else WHT),(two,col)]):
            y=188+j*125
            if step>=j:
                box(d,79,y-12,22,22,q,None,5)
                tx(d,129,y-4,l,107,q,'t',fit=935)
        if step>=2:tx(d,79,409,three,38,SOFT,'m',fit=970)
        tx(d,1460,432,'BYTE   /   D’ASTREINTE',25,PAPER,'m','mm')
    elif k=='compare':
        aa,x1,y1,bb,x2,y2,c1,c2=DUO[n]
        for j,(head,big,sub,col) in enumerate([(aa,x1,y1,c1),(bb,x2,y2,c2)]):
            x=22+911*j
            box(d,x,23,843,432,'#12273b',col if step==j else LINE,25,3)
            tx(d,x+46,88,head,32,col,'m')
            d.line((x+44,140,x+790,140),LINE,width=2)
            if step>=j:
                tx(d,x+421,238,big,113,col,'b','mm',fit=760);tx(d,x+421,373,sub,42,WHT,'b','mm',fit=753)
            else:tx(d,x+421,252,'?',130,SOFT,'b','mm')
        if step==2:disk(d,899,239,37,A);tx(d,899,237,'vs',33,INK,'b','mm')
    elif k=='quiz':
        tx(d,66,55,'À VOUS DE JOUER    /    UN SEUL CHOIX',28,V,'m')
        for j,v in enumerate(r['items']):
            y=102+j*120
            hit=step==3 and j==self.quiz[0]
            box(d,55,y,1310,102,'#153e39' if hit else '#192940',M if hit else LINE,19)
            box(d,76,y+17,68,68,M if hit else V,None,15);tx(d,110,y+50,chr(65+j),36,INK,'m','mm')
            tx(d,180,y+50,re.sub('^[ABC][ .·]+','',v),43,WHT,fit=1050)
            if hit:tick(d,1302,y+52,True,M,21)
        tx(d,1570,426,'RÉPONSE' if step==3 else 'VOTRE CHOIX',28,M if step==3 else V,'m','mm')
    elif k=='receipt':
        x=1095
        box(d,x,18,667,432,PAPER,None,19)
        for u in range(x+4,x+660,28):disk(d,u+10,452,9,INK)
        tx(d,x+46,75,'COMMANDE    /    017',34,INK,'m')
        for u in range(x+41,x+615,23):d.line((u,127,u+10,127),'#89999c',width=3)
        tx(d,x+46,178,'ATTENDU' if n==2 else 'APERÇU',26,'#49616a','m')
        v='0.00' if n==32 else '12.99'
        if n==31:v='?.??'
        tx(d,x+46,244,v.replace('.',',')+' EUR',77,'#ae3132' if n==32 else INK,'b')
        for j in range(102):
            b=(j*31+17)%11
            if b<8:d.rectangle((x+48+5*j,333,x+48+5*j+max(1,b//2),380),fill=INK)
        tx(d,x+44,410,'cart-17  /  simulation',22,INK,'m')
        tag,main,note={2:('PANIER TÉMOIN','AUCUN DÉBIT','Aperçu en lecture seule'),21:('CENTIMES ENTIERS','1299','12,99 EUR'),31:('STATUT HTTP','200','Et le montant ?'),32:('ATTENDU   /   12,99 EUR','0,00 EUR','Montant incorrect'),39:('VERSION OBSERVÉE','r41','Vérifiez la cible'),65:('FICHIER INITIAL','FEU VERT','Retour à l’euro'),74:('RELEVÉ À 20 S','r42','Contrôles locaux réussis')}[n]
        tx(d,90,94,tag,34,SOFT,'m');tx(d,86,217,main,142,C if n==32 else M,'t',fit=900)
        if step>=1:tx(d,94,374,note,50,WHT,fit=930)
    elif k=='inspect':
        file,start,lines,marks=snippets.get(n)
        box(d,0,0,1800,480,DEEP,None,0)
        box(d,0,0,1800,72,'#20364a',None,0)
        for i,col in enumerate((C,A,M)):disk(d,45+i*33,35,9,col)
        tx(d,180,35,file,32,WHT,'m');tx(d,1752,35,'SOURCE    /    L%d–%d'%(start,start+len(lines)-1),24,B,'m','rm')
        q=math.floor(390/len(lines));y0=76+q//2
        for j,line in enumerate(lines):
            y=y0+j*q
            highlight=j==marks[min(len(marks)-1,step*len(marks)//3)]
            if highlight: box(d,22,y-q//2+2,1754,q-4,'#19364d',None,9);box(d,21,y-q//2+4,6,q-8,B,None,3)
            tx(d,105,y,str(start+j),25,B if highlight else SOFT,'m','rm')
            size=36 if len(lines)<6 else 34
            tx(d,150,y,line,size,M if highlight else WHT,'m',fit=1594)
            if n in (8,52) and 'pod-7' in line and step>=1:
                if font(size,'m').getlength(line)>1594:
                    size=int(size*1594/font(size,'m').getlength(line))
                    while font(size,'m').getlength(line)>1594:size-=1
                pos=150+font(size,'m').getlength(line.split('pod-7')[0]);end=pos+font(size,'m').getlength('pod-7')
                d.ellipse((pos-18,y-33,end+18,y+33),outline=B,width=5)
    elif k=='terminal':
        box(d,0,0,1800,480,DEEP,None,0);box(d,0,0,1800,70,'#20364a',None,0)
        for i,col in enumerate((C,A,M)):disk(d,45+i*33,35,9,col)
        tx(d,180,35,'Python    /    '+('copie modifiée' if n==62 else 'TP hors ligne'),27,WHT,'m')
        tx(d,1750,35,'SORTIE ENREGISTRÉE',24,M,'m','rm')
        if step>0:
            if n==66:
                for i,item in enumerate(self.ev['groups']):
                    tx(d,67,211+57*i,item,35,WHT,'m');tx(d,1190,211+57*i,'ok',34,M,'m','rm')
                if step>1:tx(d,1710,293,'4 / 4',95,M,'t','rm')
            elif n==71:
                for i,example in enumerate(('late','early')):
                    for j,lang in enumerate(('en','fr')):
                        tx(d,65,215+i*131+j*54,self.db['wrong-revision' if (i==1 and j==0) else example][lang],32,M if i==0 else A,'m',fit=1620)
            else:
                col=M if self.ev['code']==0 else A
                tx(d,69,219,self.ev['fr'],39,col,'m',fit=1652)
                if step>=2:
                    if n==15:
                        tx(d,69,316,'> $LASTEXITCODE',36,B,'m');tx(d,69,390,str(self.ev['code']),40,A,'m')
                    else:
                        tx(d,69,313,'> '+self.ev['cmd'],32,B,'m')
                        tx(d,69,387,self.ev['en'],35,WHT,'m',fit=1650)
    elif k=='clock':
        left,mid,right,info={6:('5 s','Écart de 15 s','20 s','Aucun relevé entre ces deux instants'),24:('DÉBUT','ATTENTE','20 s','À la fin du délai, il faut encore vérifier'),29:('20 s','CONTRÔLE','ARRÊT','Fixez une limite avant de réessayer'),48:('t05','15 s','t20','Les identifiants des relevés diffèrent'),73:('RELEVÉ','ÂGE ?','MAINTENANT','Quelle horloge fait foi ?')}[n]
        for i,label in enumerate((left,mid,right)):
            tx(d,[184,895,1608][i],111,label,67,[B,WHT,A][i],'b','mm',fit=345 if i!=1 else 456)
        d.line((171,240,1615,240),LINE,width=10)
        for j in range(41):
            x=180+j*36;h=20 if j%5==0 else 10;d.line((x,240-h,x,240+h),SOFT,width=2)
        tx(d,900,382,info,44,WHT,'b','mm')
    else:raise ValueError(k)
    self.caches[step]=p
    return p
 def frame(self,t):
    n,r,k,ac=self.n,self.r,self.k,self.ac
    d=self.length;u=t/d
    im=self.base.copy()
    # Independent question and evidence clocks. No reveal before both narrations ask.
    times=(0,.32*d,.57*d)
    if n==1:times=(0,3.98,6.1)
    if k=='terminal':times=(0,1.9,6.6)
    if k=='compare':times=(0,{14:12.0,20:8.0,35:8.0,40:3.58,56:10.0,60:3.4,64:4.2}.get(n,4.0),.64*d)
    if k=='quiz':times=(0,0,0,self.answer)
    step=max(i for i,v in enumerate(times) if t>=v)
    pic=self.panel(step).copy();dr=ImageDraw.Draw(pic)
    if k=='map':topology.draw(pic,n,t,d)
    if k=='story':
        byte(pic,1455,215,405,t,('joy' if n==75 else 'sus' if n in [16,36,45] else 'ask') if (u>.44) else ('panic' if n in [1,51] else 'calm'))
        for i in range(3):disk(dr,1020+28*i,70,7,ac if step>=i else LINE)
    if k=='quiz':
        byte(pic,1570,212,350,t,'joy' if step==3 else 'ask')
        if step!=3:
            delta=self.answer-t
            if delta<2.8:
                dr.arc((1388,29,1752,393),-90,-90+int(360*delta/2.8),fill=A,width=7)
    if k=='receipt':
        x=1142+round(523*(.5+.5*math.sin(1.3*t)))
        dr.line((x,319,x,393),fill='#e05e3f',width=4)
        if n==21 and u<.42:
            box(dr,86,171,565,160,INK,None,4)
            tx(dr,90,221,str(round(1299*ease((t-1)/5.5))),142,M,'t')
    if k=='clock':
        x=180+1440*ease((u-.04)/.64)
        dr.line((180,240,x,240),M,width=8)
        disk(dr,x,240,23,INK);disk(dr,x,240,15,M)
        for xx,col in [(180,B),(1620,A)]:dr.ellipse((xx-27,213,xx+27,267),outline=col,width=4)
    if k=='terminal':
        cmd=self.ev['cmd']+(' --lang fr' if n!=66 else '') if n!=71 else 'python -B -m unittest -v  # extraits du test CLI'
        v=cmd[:int(ease(t/1.82)*len(cmd))]
        tx(dr,65,136,'> '+v,38,B,'m')
        if t%1.14<.7:box(dr,72+font(38,'m').getlength('> '+v),118,15,37,M,None,1)
    if k=='inspect':
        file,start,lines,marks=snippets.get(n)
        y=76+195//len(lines)+marks[min(len(marks)-1,step*len(marks)//3)]*(390//len(lines))
        x=146+int(min(1550,font(33,'m').getlength(lines[marks[min(len(marks)-1,step*len(marks)//3)] ]))*ease((t-times[step])/3.6))
        dr.line((146,y+25,x,y+25),fill=B,width=3)
    if k=='compare' and step:
        box(dr,970,430,int(736*clamp((t-times[1])/4))+2,5,DUO[n][-1],None,2)
    if k=='compare' and step==1 and t-times[1]<.44:
        # Reveal the second observation as the narrator reaches it.
        q=ease((t-times[1])/.44)
        card=pic.crop((925,20,1790,465))
        pic.paste(Image.blend(self.panel(0).crop((925,20,1790,465)),card,q),(925,20))
    if k=='compare' and n in (40,60,69) and t>times[1]+1.8:
        # Mark the exact difference in the two values.
        width={40:61,60:160,69:80}[n]
        center={40:1411,60:1500,69:1354}[n]
        end=width*ease((t-times[1]-1.8)/.74)
        dr.line((center-width//2,311,center-width//2+end,311),fill=C,width=6)
    if t<.51 and n>1:
        # Iris opens on the actual subject, using the full-resolution image.
        left=round((1-ease((t+.15)/.66))*720)
        im.paste(pic.crop((left,0,1800-left,480)),(60+left,273))
    else:im.paste(pic,(60,273))
    dr=ImageDraw.Draw(im)
    dr.rounded_rectangle((60,272,1860,753),radius=22,outline=LINE,width=3)
    answer=self.answer if k=='quiz' else .755*d
    if t<answer:
        for i,l in enumerate(r['items']):
            xx=65+i*604;sel=step==i and k!='quiz'
            fill=tint('#152b40',ac,.13 if sel else 0)
            box(dr,xx,803,580,105,fill,ac if sel else LINE,18)
            if k!='quiz':
                tx(dr,xx+19,827,'0'+str(i+1),22,ac if sel else SOFT,'m')
                tx(dr,xx+23,868,l,32,WHT if sel else '#c1d5e0','b',fit=535)
            else:
                tx(dr,xx+290,855,['01   /   LISEZ LES INDICES','02   /   CHOISISSEZ','03   /   JUSTIFIEZ'][i],27,V,'m','mm')
        if k!='quiz':
            st=min(2,step);en=times[st+1] if st<2 else answer
            xx=65+st*604
            box(dr,xx+19,903,2+540*clamp((t-times[st])/(en-times[st])),4,ac,None,2)
    else:
        z=int(18*(1-ease((t-answer)/.48)))
        box(dr,67,801+z,1786,111,'#162f42',LINE,18)
        box(dr,87,820+z,179,73,ac,None,13)
        tx(dr,176,856+z,'RÉPONSE' if k=='quiz' else 'À RETENIR',28,INK,'m','mm')
        tx(dr,299,856+z,r['take'],43,WHT,fit=1506)
    frac=(self.n-1)%5+u
    x=72+self.index*119
    box(dr,x,1017,round(108*frac/5)+2,7,ac,None,3)
    disk(dr,x+round(108*frac/5),1020,8,WHT)
    return im
