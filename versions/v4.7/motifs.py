"""Motion Studio V4. Three additional scene designs on the shared V3 clock."""
import math
import re
from PIL import ImageDraw

from animate import (Scene, BLUE, DARK, GRAY, ICE, INK, LIGHT, LILAC, PAPER,
                     PINK, SUN, canvas, clamp, disc, ease, font, line,
                     paste, rb, tag, write)


_SURFACE = '#091528'
_BORDER = '#304a72'
_MUTED = '#93b5da'
_PALETTE = (BLUE, ICE, SUN)


def _fit(image, x, y, text, size, colour, face, width, anchor='mm'):
    """Fit the real face, including its rounding, before drawing any glyph."""
    while size > 15 and font(size,face).getlength(text) > width:
        size -= 1
    return write(image,x,y,text,size,colour,face,width,anchor)


def _pair(raw, a, b):
    fields = [x.strip() for x in raw.split(' | ')]
    if len(fields)!=2 or not (0<len(fields[0])<=a and 0<len(fields[1])<=b):
        raise ValueError('Expected two nonempty fields within the scene limits')
    return fields


def _xy(x,y,r,angle):
    v=math.radians(angle)
    return (round(x+r*math.cos(v)), round(y+r*math.sin(v)))


def _arc(image,x,y,r,start,sweep,colour,width=6):
    if sweep>0:
        ImageDraw.Draw(image).arc((x-r,y-r,x+r,y+r),start,start+sweep,
                                  fill=colour,width=width)


def _direction(image,x,y):
    # A reading direction marker on the route, independent of status colours.
    line(image,x-12,y-11,x,y,_MUTED,5)
    line(image,x-12,y+11,x,y,_MUTED,5)


def _route_symbol(image,x,y,idx,colour):
    # Each symbol is static within its rotating inspection ring.
    pen=ImageDraw.Draw(image)
    if idx==0:
        rb(image,x-59,y-44,118,78,12,INK,colour,7)
        line(image,x,y+34,x,y+48,colour,8)
        line(image,x-33,y+48,x+33,y+48,colour,8)
        pen.line([(x-34,y-19),(x-18,y-5),(x-34,y+9)],PAPER,6)
        line(image,x-5,y+10,x+23,y+10,PAPER,5)
    elif idx==1:
        for dy in (-37,37):
            line(image,x-16,y,x+25,y+dy,colour,8)
            disc(image,x+36,y+dy,17,INK,colour,7)
        disc(image,x-32,y,23,INK,colour,8)
        disc(image,x-32,y,7,PAPER)
    else:
        for dy in (-25,25):
            rb(image,x-57,y+dy-20,114,40,9,INK,colour,6)
            disc(image,x-34,y+dy,6,PAPER)
            for i in range(3):
                line(image,x+10+i*12,y+dy-6,x+10+i*12,y+dy+6,colour,4)


def _observation(text):
    if re.search(r'\b(?:fail(?:ed|ure)?|refused|timeout|timed out|error|blocked|unreachable|closed|mismatch|503|502|504|404)\b',text,re.I):
        return PINK
    if re.search(r'\bHOLD\b',text):
        return SUN
    if re.search(r'\bHTTP 200\b',text):
        return ICE
    return None


class MotionScene(Scene):
    """Previous scene kinds are delegated without changing their output."""
    def __init__(self,j,config,story,times):
        super().__init__(j,config,story,times)
        self.base=premium.shell(self,config)
        if self.k not in ('route','timeline','terminal'):
            return
        if self.d<=0:
            raise ValueError('Scene duration must be positive')
        if self.k!='terminal' and self.n!=3:
            raise ValueError('Three observations required')
        if self.k=='route':
            self.entries=[_pair(v,20,24) for v in self.it]
            self._prepare_route()
        elif self.k=='timeline':
            self.entries=[_pair(v,16,56) for v in self.it]
            self._prepare_timeline()
        else:
            if not (3<=self.n<=6 and all(0<len(v)<=60 for v in self.it)):
                raise ValueError('Terminal needs 3 to 6 lines of up to 60 characters')
            self._prepare_terminal()

    def _prepare_route(self):
        im=self.base
        rb(im,86,273,1748,535,32,_SURFACE,_BORDER,3)
        for x in range(112,1824,32):
            for y in range(301,796,32):
                disc(im,x,y,1,'#2d425e')
        self.xs=(384,960,1536)
        for i,(label,value) in enumerate(self.entries):
            x=self.xs[i]
            colour=_PALETTE[i]
            _fit(im,x,337,label,52,PAPER,'b',504)
            disc(im,x,514,111,'#12253e',_BORDER,3)
            _route_symbol(im,x,514,i,colour)
            badge=canvas(528,106)
            rb(badge,6,8,516,92,18,_observation(value) or colour)
            _fit(badge,264,52,value,55,INK,'m',484)
            self.layers.append(badge)
            if i<2:
                for h in range(x+124,x+448,23):
                    line(im,h,514,h+11,514,_BORDER,5)
                for pos in (202,296,390):
                    _direction(im,x+pos,514)

    def _route(self,im,t,p):
        progress=clamp(p/.80)*3
        focus=min(2,int(progress))
        for i,x in enumerate(self.xs):
            spin=24*t-90+40*i
            colour=_PALETTE[i]
            active=focus==i
            for turn in (0,180):
                _arc(im,x,514,124,spin+turn,69,colour if active else _BORDER,9 if active else 4)
            if active:
                disc(im,*_xy(x,514,120,spin+69),8,PAPER)
            tag(im,x-39,594,78,44,'%02d'%(i+1),colour,z=29,f='m')
            # Reveal early enough to compare the values while narration continues.
            step=ease((t-i*min(1.55,self.d*.14))/.44)
            if step>0:
                y=660+round(21*(1-step))
                paste(im,self.layers[i],x-264,y)
                if active:
                    rb(im,x-266,y,532,108,24,None,PAPER,4)
            if i<2:
                # The moving diamond identifies the section under inspection.
                travel=clamp((progress-i-.23)/.77)
                if travel>0:
                    left=x+132
                    here=left+round(311*travel)
                    thick=7 if travel<1 else 4
                    line(im,left,514,here,514,colour,thick)
                    if travel<1:
                        for z in range(1,4):
                            if here-z*21>left:
                                disc(im,here-z*21,514,9-2*z,PAPER)
                        ImageDraw.Draw(im).polygon([(here-18,514),(here,496),(here+18,514),(here,532)],PAPER)
                        disc(im,here,514,6,INK)
        return focus

    def _prepare_timeline(self):
        b=self.base
        x,y=345,540
        disc(b,x,y,243,_SURFACE,_BORDER,3)
        disc(b,x,y,191,INK,_BORDER,2)
        for i in range(60):
            angle=6*i-90
            line(b,*_xy(x,y,176,angle),*_xy(x,y,157 if i%5==0 else 168,angle),
                 _MUTED if i%5==0 else _BORDER,4)
        write(b,x,y-85,'EVENT',28,_MUTED,'m',141)
        write(b,x,y+90,'OF 03',28,_MUTED,'m',141)
        line(b,660,366,660,714,_BORDER,8)
        self.ys=(366,540,714)
        for i,(stamp,event) in enumerate(self.entries):
            view=canvas(1110,148)
            rb(view,3,7,1104,136,18,_SURFACE,_BORDER,3)
            _fit(view,38,44,stamp,31,_PALETTE[i],'m',930,'lm')
            write(view,1068,44,('%02d'%(i+1)),28,_MUTED,'m',65,'rm')
            _fit(view,38,97,event,45,PAPER,'b',1032,'lm')
            self.layers.append(view)

    def _timeline(self,im,t,p):
        progress=clamp(p/.87)*3
        index=min(2,int(progress))
        for i,y in enumerate(self.ys):
            x=345
            start=120*i-90
            _arc(im,x,540,216,start+2,116,_BORDER,14)
            _arc(im,x,540,216,start+2,116*clamp(progress-i),_PALETTE[i],14)
            if i>0:
                f=clamp(progress-(i-1))
                if f>0:line(im,660,y-174,660,y-174+round(174*f),_PALETTE[i-1],8)
            if i>index:
                disc(im,660,y,16,_SURFACE,_MUTED,4)
                rb(im,719,y-68,1102,136,18,INK,_BORDER,2)
                write(im,760,y,'%02d'%(i+1),38,_MUTED,'m',100,'lm')
                for k in range(3):disc(im,960+k*28,y,6,_MUTED)
            else:
                disc(im,660,y,23,_PALETTE[i],DARK,5)
                disc(im,660,y,9,INK)
                f=ease((progress-i)*6)
                left=715+round(28*(1-f))
                paste(im,self.layers[i],left,y-74)
                if i==index:
                    rb(im,left-3,y-74,1116,148,23,None,_PALETTE[i],5)
                    _arc(im,660,y,35,85*t,145,PAPER,5)
        xx,yy=_xy(345,540,209,progress*120-90)
        disc(im,xx,yy,13,PAPER,DARK,4)
        write(im,345,536,'%02d'%(index+1),137,_PALETTE[index],'t',185)
        return index

    def _prepare_terminal(self):
        b=self.base
        rb(b,89,266,1742,555,25,'#060f20',_BORDER,4)
        tag(b,114,285,87,52,'>_',ICE,z=30,f='m')
        write(b,228,309,'TERMINAL',30,PAPER,'m',610,'lm')
        write(b,1780,309,'LAB TRACE',26,_MUTED,'m',560,'rm')
        line(b,94,352,1825,352,_BORDER,3)
        line(b,210,356,210,812,_BORDER,2)
        self.stride=round(436/self.n)
        self.ends=[]
        for i,raw in enumerate(self.it):
            layer=canvas(1552,self.stride)
            # No input text is interpreted as code or a shell command.
            colour=_observation(raw) or (ICE if raw.lstrip().startswith(('$ ','> ','python ','kubectl ','curl ')) else LIGHT)
            used=_fit(layer,0,self.stride//2,raw,min(53,round(.65*self.stride)),colour,'m',1500,'lm')
            self.ends.append(round(used))
            self.layers.append(layer)
            write(b,152,366+(i+.5)*self.stride,'%02d'%(i+1),31,_MUTED,'m',76)

    def _terminal(self,im,t,p):
        phase=clamp(p/.76)*self.n
        focus=min(int(phase),self.n-1)
        for i,layer in enumerate(self.layers):
            y=366+i*self.stride
            if i>focus:break
            # Cap typing time and leave the full line available for inspection.
            f=clamp((phase-i)*max(2.1,.76*self.d/(self.n*1.35)))
            if i==focus:
                rb(im,220,y+4,1591,self.stride-8,11,'#172f4d')
                rb(im,219,y+5,9,self.stride-10,4,self.ac)
            # Snap to mono glyph boundaries. Never display a partial character.
            chars=round(len(self.it[i])*f)
            if f<1:
                width=round(self.ends[i]*chars/len(self.it[i]))
                if width:paste(im,layer.crop((0,0,width,self.stride)),252,y)
            else:
                paste(im,layer,252,y)
                width=self.ends[i]
            if i==focus and (f<1 or (t%1.3)<.92):
                rb(im,257+width,y+self.stride//2-20,15,40,2,self.ac)
        return focus

    def frame(self,t):
        if self.k not in ('route','timeline','terminal'):
            return super().frame(t)
        im=self.base.copy()
        p=clamp(t/self.d)
        paste(im,self.top,80+round(54*(1-ease(t/.45))),116)
        draw=getattr(self,'_'+self.k)
        index=draw(im,t,p)
        note_at=self.d*.714
        if t>=note_at:
            paste(im,self.note,70,841+round(52*(1-ease((t-note_at)/.45))))
        else:
            for i in range(self.n):
                rb(im,92+i*86,918,72,10,5,self.ac if i<=index else '#596381')
            cue={'route':'FOLLOW THE REQUEST','timeline':'READ IN ORDER','terminal':'FOLLOW THE OUTPUT'}[self.k]
            write(im,1824,920,cue,28,GRAY,'m',700,'rm')
        rb(im,91,1034,1737,10,5,'#435071')
        x=round(1737*clamp((self.tm['begin']+t)/self.dur))
        rb(im,91,1034,x,10,5,self.ac)
        disc(im,91+x,1038,10,PAPER)
        return im

import cluster47,terminal47,premium,stage46,intro46,quiz46,gateway46
StandardScene=MotionScene
class MotionScene(StandardScene):
    def __init__(self,j,config,story,times):
        super().__init__(j,config,story,times)
        self.special=j+1 in premium.SPECIAL or self.k=='quiz'
        self.bounds=[times[a-1]['begin'] for a,*_ in config['chapters']]+[self.dur]
        self.shell=premium.shell(self,config)
        self.capture=config['capture']
    def frame(self,t):
        n=self.j+1
        if n in cluster47.MINE or n in terminal47.spec:
            im=self.shell.copy()
            (cluster47 if n in cluster47.MINE else terminal47).paint(im,self,t)
        elif n in (1,2) or self.k=='quiz' or 73<=n<=77 or n in stage46.mine:
            im=self.shell.copy()
            if n<=2:intro46.paint(im,self,t)
            elif self.k=='quiz':quiz46.paint(im,self,t)
            elif n in stage46.mine:stage46.stage(im,self,t)
            else:gateway46.paint(im,self,t)
        else:
            im=premium.draw(self,t) if self.special else super().frame(t)
        stage46.lower(im,self,t)
        return im
