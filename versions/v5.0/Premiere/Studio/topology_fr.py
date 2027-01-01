"""Episode 11. Isometric evidence maps. Moving pulses represent inspection order."""
from functools import lru_cache
from pathlib import Path
from math import sin, pi
from PIL import Image,ImageDraw,ImageFont

FT=Path(__file__).parent/'fonts'
M='#4df1cc';A='#ffb364';R='#ff796f';B='#86c6ff';W='#ecf7ff';K='#0a1627'
# Top label, memorable field, architecture icon, accent.
TAGS={'READ': 'LECTURE', 'OFFLINE': 'HORS LIGNE', 'SCOPE': 'CIBLE', 'LABEL': 'LABEL', 'MATCH': 'LIEN', 'CHECK': 'TEST', 'REQUEST': 'REQUÊTE', 'PREVIEW': 'APERÇU', 'COPY': 'COPIE', 'MISMATCH': 'ÉCART', 'NO MATCH': 'ÉCART', 'TRACE': 'TRACE', 'FIND': 'CHERCHER', 'LINK': 'RELIER', 'OBSERVED': 'OBSERVÉ', 'NO TEST': 'NON TESTÉ'}
MAPS={
 3:(('Fichier de test','replay.json','data',B),('Décision','gate.py','gate',M),('Production','inchangée','rack',A),('READ','OFFLINE')),
 7:(('Espace de noms','shop','scope',B),('Service','checkout','switch',M),('EndpointSlice','checkout-demo','data',B),('SCOPE','LABEL')),
 12:(('Instantané','run17-t05','data',B),('Référence','pod-7','pod',M),('Condition','ready = false','halt',R),('MATCH','CHECK')),
 19:(('Méthode','GET','call',B),('Chemin','/checkout/preview','switch',M),('Panier','cart-17','cart',A),('REQUEST','PREVIEW')),
 42:(('Réponse','r41','data',B),('Cible copiée','r41','copy',A),('Version prévue','r42','plan',M),('COPY','MISMATCH')),
 53:(('Destination prête','pod-7','pod',M),('Réponse reçue','pod-2','pod',R),('Aperçu','cart-17','cart',B),('NO MATCH','TRACE')),
 57:(('Requête','ID de requête','call',B),('Trace du service','recherche','trace',A),('Auteur de la réponse','ID du composant','pod',M),('FIND','LINK')),
 72:(('Un aperçu','un résultat','cart',B),('Réplique A','répond','pod',M),('Réplique B','non testée','pod',A),('OBSERVED','NO TEST')),
}
@lru_cache(maxsize=32)
def _font(s,mono):
    return ImageFont.truetype(str(FT/('DMMono_400Regular.ttf' if mono else 'DMSans_700Bold.ttf')),s*2)

def _mix(a,b,t):
    return tuple(round(int(a[i:i+2],16)*(1-t)+int(b[i:i+2],16)*t) for i in (1,3,5))

@lru_cache(maxsize=12)
def _sprite(name,value,icon,c):
    img=Image.new('RGBA',(1000,940))
    g=ImageDraw.Draw(img)
    def p(x,y):return round((250+x)*2),round(y*2)
    def poly(a,col,edge=None,lw=2):
        pts=[p(*u) for u in a]
        g.polygon(pts,fill=col)
        if edge:g.line(pts+[pts[0]],fill=edge,width=lw*2,joint='curve')
    def line(a,col,w=2):g.line([p(*u) for u in a],fill=col,width=w*2,joint='curve')
    def dot(x,y,r,z):g.ellipse((p(x-r,y-r),p(x+r,y+r)),fill=z)
    def tx(y,v,z,size,mono=False):
        f=_font(size,mono)
        while g.textlength(v,font=f)>930:size-=1;f=_font(size,mono)
        g.text(p(0,y),v,fill=z,font=f,anchor="mm")
    def slab(x,y,w,h,t,u,v,edge=None):
        # y marks the centre of the diamond lid
        a,b,d,e=(x-w,y),(x,y-w*.46),(x+w,y),(x,y+w*.46)
        poly([a,e,(x,e[1]+h),(x-w,y+h)],u)
        poly([e,d,(x+w,y+h),(x,e[1]+h)],v)
        poly([a,b,d,e],t,edge)
        line([e,(x,e[1]+h)],_mix(c,K,.53),1)
    tone=lambda z:_mix(c,K,z)
    tx(37,name,W,36)
    # Low, stacked platform with illuminated rim and three small edge indicators
    slab(0,265,157,12,'#102038','#16283d','#0e1e33','#203955')
    slab(0,259,155,5,tone(.62),tone(.39),tone(.55))
    slab(0,243,162,14,'#1a3450','#294d6b','#142d46','#4681a5')
    for j in range(3):dot(114+j*10,275-j*4.6,2.4,c)
    for j in range(4):
        xx=-138+j*11
        line([(xx,250+.46*(xx+140)),(xx+6,253+.46*(xx+140))],'#18293e',3)
    for i in (-1,1):
        for j in range(3):
            x=92+j*15
            line([(x*i,237),(i*(x+12),243),(x*i,249)],tone(.59),2)
    if icon in ('data','copy','plan','scope'):
        for j in (2,1,0):
            y=152+34*j
            slab(0,y,86,16,tone(.60) if j==0 else '#1f3851',tone(.36),tone(.66),c if j==0 else tone(.35))
            for k in range(3):dot(46+k*9,y+26-4*k,2.1,W if k==1 else c)
        if icon=='scope':
            for dx,dy in ((-32,148),(32,148),(0,164)):slab(dx,dy-24,24,24,tone(.03),tone(.27),tone(.54))
        elif icon=='plan':
            line([(-32,151),(-5,164),(32,133)],c,9)
        elif icon=='copy':
            for i in (1,0):
                dx,dy=12*i,12*i
                poly([(-38+dx,147+dy),(-2+dx,131+dy),(30+dx,146+dy),(-6+dx,163+dy)],tone(.65),c,3)
        else:
            for j in range(3):
                x=-40+j*16
                line([(x,150+j*7),(x+40,132+j*7)],c,4)
    elif icon in ('pod','gate','halt'):
        # Open cage and solid core
        slab(0,238,89,10,tone(.62),tone(.34),tone(.58),tone(.4))
        for x,y in [(-77,238),(0,202),(77,238)]:
            line([(x,y),(x,y-112)],tone(.47),3)
        slab(0,156,56,66,tone(.08),tone(.33),tone(.61),c)
        for j in range(3):
            line([(-46,177+j*10),(-13,192+j*10)],tone(.65),4)
        for j in range(2):dot(20+j*12,221-5.5*j,3,c)
        poly([(-77,126),(0,91),(77,126),(0,161)],None,c,3)
        line([(0,161),(0,274)],tone(.19),3)
        for x,y in [(-77,126),(0,91),(77,126),(0,161)]:dot(x,y,5,c)
        if icon!='pod':
            g.rounded_rectangle((p(-42,160),p(42,219)),radius=17,fill=K,outline=c,width=6)
            if icon=='gate':
                line([(-22,181),(-10,190),(-22,199)],W,5)
                line([(-3,200),(19,200)],c,5)
            else:line([(-20,190),(20,190)],c,8)
    elif icon=='rack':
        for x,y,z in [(0,202,4),(-50,228,3),(50,228,3)]:
            for a in range(z):
                slab(x,y-a*28,46,22,tone(.47),'#49708a','#21405c',tone(.25))
                line([(x-37,y-a*28+14),(x-11,y-a*28+26)],K,4)
                dot(x+24,y-a*28+20,2.8,c)
    elif icon=='cart':
        # The basket is open at the top and holds two packages.
        for x in (-48,46):
            dot(x,252,11,tone(.6));dot(x,252,6,c)
        line([(-98,130),(-81,130),(-50,237),(60,237)],W,7)
        slab(-23,144,42,49,tone(.03),tone(.35),tone(.62))
        slab(30,159,38,38,'#b2d8fa','#72a8e1','#4777a6')
        poly([(-76,164),(90,164),(65,222),(-57,222)],tone(.63),c,5)
        for x in range(-48,65,21):line([(x,175),(.8*x,211)],c,5)
    elif icon in ('trace','switch'):
        slab(0,210,91,36,tone(.55),tone(.28),tone(.61),c)
        for j in range(4):dot(29+j*13,256-j*6,3,c)
        if icon=='switch':
            for sign in (-1,1):
                line([(sign*30,212+sign*10),(sign*30,132),(sign*61,116)],c,6)
                slab(61*sign,106,23,20,c,tone(.29),tone(.51))
            slab(0,173,29,39,'#c2e6ff','#729fc4','#45719b')
        else:
            for j,(x,w) in enumerate([(-73,131),(-51,50),(-16,83),(22,46)]):
                y=94+24*j
                line([(x,y),(x+w,y)],c if j in (0,2) else W,9)
                if j:line([(x-11,y-13),(x-11,y),(x-3,y)],'#6a8fae',3)
    else:
        slab(0,228,87,16,tone(.53),'#537793','#2c4962',c)
        g.rounded_rectangle((p(-89,105),p(89,217)),radius=19,fill=K,outline=c,width=7)
        line([(-88,134),(88,134)],tone(.24),3)
        for j in range(3):dot(-73+j*13,120,3,c)
        line([(-49,157),(-28,174),(-49,191)],W,6)
        line([(-12,191),(21,191)],c,6)
    tx(408,value,c,43,True)
    return img.resize((500,470),Image.Resampling.LANCZOS)

def draw(im,n,t,d):
    row=MAPS[n]
    u=min(1.,max(0.,t/max(.1,d)))
    dr=ImageDraw.Draw(im)
    # Evidence paths are distinct from literal request traffic. Only a
    # comparison is drawn where the sources cannot be linked.
    for j in range(2):
        tag=row[3][j]
        err=tag in ('OFFLINE','NO MATCH','NO TEST','MISMATCH')
        accent=R if tag in ('NO MATCH','MISMATCH') else A if err else row[j+1][3]
        center=584+632*j
        x1,x2=center-171,center+171
        y=248
        onset=(.40,.07)[j] if n==53 else (.07,.40)[j]
        phase=max(0.,(u-onset)/.20)
        color=_mix('#426684',accent,min(1.,phase))
        if err:
            for x in range(x1,x2,19):
                if abs(x+5-center)>36:dr.line((x,y,x+9,y),fill='#567a98',width=4)
            if tag=='NO MATCH':
                for a in (-1,1):
                    dr.line((center+a*38,y,center+a*20,y+a*16,center-a*12,y+a*16),fill=color,width=5)
                    dr.ellipse((center-a*12-5,y+a*16-5,center-a*12+5,y+a*16+5),fill=color)
            else:
                dr.line((center-13,y-13,center+13,y+13),fill=color,width=5)
                dr.line((center-13,y+13,center+13,y-13),fill=color,width=5)
        else:
            dr.line((x1,y,x2,y),fill='#24415a',width=8)
            dr.line((x1,y,x2,y),fill=_mix(K,accent,min(.64,phase)),width=3)
            sign=-1 if n==53 else 1
            for delta in (-95,0,95):
                x=center+delta
                dr.line([(x-8*sign,y-8),(x+2*sign,y),(x-8*sign,y+8)],fill=color,width=4)
        # Repeated locator packets stop before an unverified jump.
        if phase>0:
            f=min(1.,phase) if phase<=1 else ((t-d*(onset+.20))%3.3)/3.3
            if err:
                x=int((x2-(x2-center-46)*f) if n==53 else (x1+(center-x1-46)*f))
            else:x=int(x1+(x2-x1)*(1-f if n==53 else f))
            for rad,v in [(15,.2),(10,.6),(7,1),(3,None)]:
                dr.ellipse((x-rad,y-rad,x+rad,y+rad),fill=_mix(K,accent,v) if v else W)
        dr.text((center,198),TAGS[tag],anchor='mm',font=_font(14,True),fill=color)
    for i,x in enumerate((268,900,1532)):
        a=_sprite(*row[i])
        im.paste(a,(x-250,0),a)
        f=1-abs(u-[.12,.47,.81][i])/.26
        if f>0:
            w=round(96*min(1,f*2))
            dr.rounded_rectangle((x-w,450,x+w,454),radius=2,fill=_mix(K,row[i][3],min(1,f*1.7)))
