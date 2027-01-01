"""Read the subset of ISO BMFF produced by this studio when ffprobe is unavailable.
Use sample counts, track headers and actual FFmpeg chapter maps. Only for local exports.
"""
import json,re,subprocess
from fractions import Fraction
from motion import packets
def uint(b,off,size=4):return int.from_bytes(b[off:off+size],'big')
def items(b):
    pos=0
    while pos<len(b):
        tag=b[pos+4:pos+8];n=uint(b,pos);start=8
        if n==1:n=uint(b,pos+8,8);start=16
        if n==0:n=len(b)-pos
        if n<start or pos+n>len(b):raise ValueError('invalid box')
        yield tag,b[pos+start:pos+n]
        pos+=n
def child(b,key):return next(payload for tag,payload in items(b) if tag==key)
def movie(f):
    with open(f,'rb') as src:
        while True:
            buf=src.read(8)
            if len(buf)!=8: raise ValueError('No movie header')
            n=uint(buf,0);hdr=8
            if n==1:n=uint(src.read(8),0,8);hdr=16
            if n<hdr:raise ValueError('Unsupported top level box')
            if buf[4:]==b'moov':
                if n>64*1024*1024:raise ValueError('large metadata')
                return src.read(n-hdr)
            src.seek(n-hdr,1)
def probe(f):
    moov=movie(f);mv=child(moov,b'mvhd')
    timescale=uint(mv,12+8*mv[0]);ns=4+4*mv[0]
    duration=uint(mv,16+8*mv[0],ns)/timescale
    streams=[]
    for typ,track in items(moov):
        if typ!=b'trak':continue
        tk=child(track,b'tkhd')
        md=child(track,b'mdia');hdr=child(md,b'mdhd')
        lang=uint(hdr,20+12*hdr[0],2)
        language=''.join(chr(((lang>>shift)&31)+96) for shift in (10,5,0))
        st=child(child(md,b'minf'),b'stbl')
        code=child(st,b'stsd')[12:16]
        kind={b'avc1':'video',b'mp4a':'audio',b'tx3g':'subtitle'}.get(code)
        if not kind:continue
        span=uint(tk,20+8*tk[0],4+4*tk[0])/timescale
        start=0
        if any(tag==b'edts' for tag,x in items(track)):
            ed=child(child(track,b'edts'),b'elst')
            size=4+4*ed[0]
            if uint(ed,8+size,size)==2**(8*size)-1:start=uint(ed,8,size)/timescale
        out=dict(codec_type=kind,duration=span,nb_frames=uint(child(st,b'stsz'),8),tags={'language':language},disposition={'default':tk[3]&1},start_time=start)
        if kind=='audio':out['sample_rate']=uint(child(st,b'stsd'),40,2)
        if kind=='video':
            out.update(width=uint(tk,len(tk)-8,2),height=uint(tk,len(tk)-4,2),codec_name='h264')
            assert packets(f)['streams'][0]['nb_frames']==out['nb_frames']
        streams.append(out)
    info=subprocess.check_output(['ffmpeg','-nostdin','-v','error','-i',f,'-map_chapters','0','-f','ffmetadata','-'],text=True,encoding='utf8')
    chapters=[]
    for ch in info.split('[CHAPTER]')[1:]:
        unit=Fraction(re.search('TIMEBASE=([0-9/]+)',ch).group(1))
        chapters.append(dict(start_time=float(unit*int(re.search('START=([0-9]+)',ch).group(1)))))
    return dict(format=dict(duration=duration),streams=streams,chapters=chapters)
