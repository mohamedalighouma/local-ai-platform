"""Cut seven matched excerpts from finished masters, with edition labels and original sound."""
from pathlib import Path
import math, json,subprocess,sys,hashlib,time
from PIL import Image,ImageDraw,ImageFont
from io import BytesIO
root=Path(__file__).parent.resolve()
orig=Path(sys.argv[1]) if len(sys.argv)>1 else root/'director/exports/01'
new=Path(sys.argv[2]) if len(sys.argv)>2 else root/'fwork/release'
name=Path(sys.argv[3]) if len(sys.argv)>3 else Path('/mnt/data/Compare-V4.7-V5.0.mp4')
folder=Path('comparison50');folder.mkdir(exist_ok=True)
def font(px,mono=False):
    return ImageFont.truetype(str((root/'five/fonts' if (root/'five/fonts').is_dir() else root.parent/'fonts')/('DMMono_400Regular.ttf' if mono else 'DMSans_700Bold.ttf')),px)
def at(v,i):
    return json.loads(((orig if v==4 else new)/'timing.json').read_text())[i-1]
plan=[
 (4,1,'en',5,'The opening  /  Restart the app?'),
 (5,1,'en',6,'The opening  /  Would you ship it?'),
 (4,3,'fr',3,'Réseau  /  Suivre la requête'),
 (5,53,'fr',3,'Réseau  /  Identifier le bon Pod'),
 (4,75,'en',3,'Diagnosis  /  Direct vs gateway'),
 (5,34,'en',4,'Diagnosis  /  A real terminal replay'),
 (5,40,'fr',5,'Le verdict  /  Deux versions différentes')]
def run(*a):subprocess.run(['ffmpeg','-nostdin','-v','error','-xerror','-threads','2','-filter_threads','1','-filter_complex_threads','1','-y',*map(str,a)],check=True)
order=[];total=0
for j,(v,idx,l,num,t) in enumerate(plan):
    tm=at(v,idx)
    cut=tm[l][num-1][1]
    end=(tm[l][num][0] if num<len(tm[l]) else tm['end']-tm['begin'])
    frames=round(24*(cut+min(.275,(end-cut)/2)))
    duration=frames/24
    old=v==4
    path=orig/'01-EN-FR.mp4' if old else new/'11-EN-FR.mp4'
    col='#c4b8ff' if old else '#4df1cc'
    im=Image.new('RGB',(1280,720),'#061322')
    d=ImageDraw.Draw(im);d.rounded_rectangle((64,12,322,59),12,fill=col)
    d.text((193,35),('V4.7  /  EP 01' if old else 'V5.0  /  EP 11')+'  '+l.upper(),font=font(22,True),anchor='mm',fill='#081828')
    d.text((347,36),t,font=font(26),anchor='lm',fill='#f2f9fa')
    d.text((1215,37),f'0{j+1} / 07',font=font(22,True),anchor='rm',fill=col)
    d.rectangle((0,69,1280,71),fill=col)
    p=folder/f'{j}.png';im.save(p)
    seg=folder/f'clip-{j}.mkv'
    filt=f'[1:v]scale=1152:648:flags=lanczos,setsar=1,format=yuv420p[v];[0:v][v]overlay=64:72:shortest=1,format=yuv420p[p];[1:a:{int(l=="fr")}]aresample=48000,atrim=duration={duration},asetpts=PTS-STARTPTS,afade=t=out:st={duration-.055}:d=0.05[a]'
    run('-loop','1','-framerate',24,'-i',p,'-ss',tm['begin'],'-t',duration,'-i',path,'-filter_complex',filt,'-map','[p]','-map','[a]','-map_chapters','-1','-threads','3','-c:v','libx264','-preset','veryfast','-crf',18,'-c:a','pcm_s16le','-t',duration,seg)
    order+=['file '+seg.name]
    total+=frames
    print(j+1,t,round(duration,2),flush=True)
# Show two decisions next to one another. Keep the end card quiet.
board=Image.new('RGB',(1280,720),'#061322')
p=ImageDraw.Draw(board)
p.text((28,32),'ON-CALL LAB     /     MOHAMED ALI GHOUMA',font=font(19,True),fill='#9db9ca')
p.text((26,67),'Your first decision   /   À vous de choisir',font=font(38),fill='#f3f6fa')
for old,idx,x,col,label,what in [(True,7,28,'#c4b8ff','V4.7   /   EP 01','Reconstruct a failed checkout'),(False,4,652,'#4df1cc','V5.0   /   EP 11','Decide whether a release can ship')]:
    stamp=at(4 if old else 5,idx)['begin']
    movie=orig/'01-EN-FR.mp4' if old else new/'11-EN-FR.mp4'
    shot=Image.open(BytesIO(subprocess.check_output(['ffmpeg','-nostdin','-v','error','-ss',str(stamp+6),'-threads','2','-i',str(movie),'-frames:v','1','-filter_threads','1','-vf','scale=600:338:flags=lanczos','-threads','1','-c:v','png','-f','image2pipe','-'])))
    p.text((x,141),label+'     '+('%02d:%02d' % (stamp//60,stamp%60)),font=font(23,True),fill=col)
    p.rectangle((x,182,x+599,184),fill=col)
    board.paste(shot,(x,186))
    p.text((x,544),what,font=font(26),fill=col)
    p.text((x,590),('10 chapters  /  80 scenes  /  10 quizzes' if old else '15 chapters  /  75 scenes  /  8 quizzes'),font=font(20,True),fill='#d3e2ed')
p.text((28,662),'Both episodes   /   30 min      •      English + français      •      1080p',font=font(23),fill='#a4bdce')
board.save(folder/'pair.png')
run('-loop','1','-framerate',24,'-i',folder/'pair.png','-f','lavfi','-i','anullsrc=r=48000:cl=mono','-map','0:v','-map','1:a','-t','5','-threads','3','-c:v','libx264','-preset','veryfast','-crf',18,'-pix_fmt','yuv420p','-c:a','pcm_s16le',folder/'end.mkv')
total+=120
order+=['file end.mkv']
lst=folder/'list.txt';lst.write_text('\n'.join(order)+'\n')
run('-f','concat','-safe','1','-i',lst,'-c:v','copy','-c:a','aac','-b:a','160k','-movflags','+faststart',name)
run('-i',name,'-map','0:v','-map','0:a','-f','null','-')
print('done',round(total/24,2),'s',name.stat().st_size)
