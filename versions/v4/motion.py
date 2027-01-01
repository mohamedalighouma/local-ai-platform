"""V2 adapter for image builds with FFmpeg but without ffprobe."""
import render,sys,subprocess,re,shutil
from fractions import Fraction
from pathlib import Path
def packets(f):
    listing=subprocess.check_output(['ffmpeg','-nostdin','-v','error','-xerror','-i',f,'-map','0:v:0','-c:v','copy','-f','framecrc','-'],text=True)
    tb=Fraction(re.search(r'#tb 0:\s+([0-9/]+)',listing).group(1))
    assert '#dimensions 0: 1920x1080' in listing and '#codec_id 0: h264' in listing
    data=[tuple(map(int,x.split(',')[2:4])) for x in listing.splitlines() if x.startswith('0,')]
    assert len(data)>0 and all(pts*tb*render.FPS==i and dt*tb*render.FPS==1 for i,(pts,dt) in enumerate(sorted(data))),'presentation time mismatch'
    return {'streams':[dict(nb_frames=len(data),duration=len(data)/render.FPS,width=1920,height=1080,codec_type='video',codec_name='h264')]}
def draw(cfg,dst,out):
    if not shutil.which('ffprobe'):render.probe=packets
    render.render(cfg,dst,out)
if __name__=='__main__':draw(sys.argv[1],Path(sys.argv[2]),Path(sys.argv[3]))
