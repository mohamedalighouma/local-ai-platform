"""Mux one already-rendered M03 and check video, subtitles and chapter timing."""
import sys, subprocess as sp, json, re
from pathlib import Path
out=Path(sys.argv[1] if len(sys.argv)>1 else 'Module-03-Ollama-and-vLLM.mp4')
if out.exists():raise FileExistsError(out)
def ff(*args):
 sp.run(['ffmpeg','-nostdin','-v','warning',*args],check=True)
# Use the same dimensions, pixel format and video timescale for each H.264 segment.
ff('-i','opening.mp4','-map','0:v:0','-an','-sn','-video_track_timescale','24000','-c:v','libx264','-threads','3','-preset','veryfast','-crf','22','-tune','animation','-pix_fmt','yuv420p','-g','48','-y','frames/intro.mp4')
Path('frames/concat.txt').write_text("file 'intro.mp4'\nduration 25.000\nfile 'film.mp4'\nduration 1775.000\n")
# Preserve exact presentation times. Keep the two-frame 12fps decoder lead
# throughout, including the 24fps intro, so decoding never goes backwards.
clock="setts=pts=PTS:dts='if(lt(N,600),1000*N-4000,600000+2000*(N-600)-4000)':duration='if(lt(N,600),1000,2000)'"
ff('-f','concat','-safe','0','-i','frames/concat.txt','-i','mix.m4a','-i','Module-03.en.srt','-f','ffmetadata','-i','chapters.ffmeta','-map','0:v:0','-map','1:a:0','-map','2:s:0','-map_metadata','3','-map_chapters','3','-metadata:s:a:0','language=eng','-metadata:s:s:0','language=eng','-disposition:s:0','default','-c:v','copy','-bsf:v',clock,'-c:a','copy','-c:s','mov_text','-movflags','+faststart','-video_track_timescale','24000','-n',str(out))
data=json.loads(sp.check_output(['ffprobe','-v','error','-show_entries','stream=codec_type,codec_name,duration,width,height,nb_frames,r_frame_rate:stream_tags=language:format=duration','-show_chapters','-of','json',str(out)]))
print(data['streams'],data['format'],flush=True)
Path('frames/probe.json').write_text(json.dumps(data,indent=2))
v,a,s=data['streams'][:3]
assert (v['width'],v['height'],int(v['nb_frames']),a['tags']['language'],s['tags']['language'])==(1920,1080,21900,'eng','eng')
assert all(abs(float(z['duration'])-1800)<.001 for z in [v,a,data['format']])
assert [float(x['start_time']) for x in data['chapters']]==[0]+[35+220*i for i in range(8)]
ff('-i',str(out),'-map','0:s:0','-f','srt','-y','frames/extract.srt')
def cues(path):
 return [re.sub(r'\s+',' ',x.strip()) for x in Path(path).read_text(encoding='utf-8-sig').strip().split('\n\n')]
t,c=cues('Module-03.en.srt'),cues('frames/extract.srt')
assert len(t)==len(c)==389
assert t==c,[(x,y) for x,y in zip(t,c) if x!=y][:3]
print('All streams, times, chapters and captions verified',flush=True)
with open('frames/verify.log','w') as log:
 sp.run(['ffmpeg','-threads','4','-nostdin','-hide_banner','-nostats','-xerror','-i',str(out),'-filter_threads','1','-map','0:v:0','-map','0:a:0','-vf','scale=320:180,blackdetect=d=0.8:pix_th=0.09,freezedetect=n=-55dB:d=2','-fps_mode','passthrough','-f','null','-'],check=True,stderr=log)
print('Decode complete. Inspect frames/verify.log for warnings and scene holds.')
