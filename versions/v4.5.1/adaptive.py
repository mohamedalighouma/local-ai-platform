"""Only reuse a static body when every active layer is in the same visual state."""
from animate import W,H,rb,disc,PAPER,clamp

def signature(sc,t):
    if hasattr(sc,"special"):return None
    d=sc.d
    if sc.k not in ('bars','code','terminal') or t<.95:return
    if sc.k=='terminal':
        if t<d*.76:return
        state=(t%1.3<.92,)
        start=.714*d
    else:
        v=t-sc.arrive
        if sc.k=='bars':
            if v<d*.185*(sc.n-1)+1.45:return
            state=()
        else:
            if v<(sc.n-1)*min(1.0,d*.28/sc.n)+.4:return
            u=clamp(v/(d*.78))*sc.n
            if u>=1 and u<sc.n and u-int(u)<.2:return
            state=(min(sc.n-1,int(u)),int(t*2)%2)
        start=min(.70*d,sc.beats[-1] if len(sc.beats)>1 else d*.64)
    if start<=t<start+.5:return
    return state+('note' if t>=start else int((t/start)*sc.n),)

class FrameWriter:
    def __init__(self,scene):
        self.sc=scene
        self.last=None
        self.hits=0
        self.strip=scene.base.crop((0,1000,W,H))
    def segments(self,t):
        key=signature(self.sc,t)
        if key is not None and key==self.last:
            b=self.strip.copy()
            rb(b,91,34,1737,10,5,'#435071')
            x=round(1737*(self.sc.tm['begin']+t)/self.sc.dur)
            rb(b,91,34,x,10,5,self.sc.ac);disc(b,91+x,38,10,PAPER)
            self.hits+=1
            return self.body,b.tobytes()
        frame=self.sc.frame(t).tobytes()
        if key is not None:self.body=memoryview(frame)[:1000*W*3]
        self.last=key
        return frame,
