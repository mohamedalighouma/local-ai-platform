"""A/B reel using original speech, full-screen clips and real paired excerpts from two cases."""
from pathlib import Path
import subprocess as sp,sys,json
from PIL import Image,ImageDraw,ImageFont
from functools import lru_cache
R=Path(__file__).parent.resolve()
orig,new,out=map(lambda x:Path(x).resolve(),sys.argv[1:4])
tmp=out.parent/'reel-work';tmp.mkdir(exist_ok=True,parents=True)
files=[orig/'01-EN-FR.mp4',new/'Episode-11-V5.0-EN-FR.mp4',new/'Episode-11-V5.0-FR.mp4']
tm=[json.loads((x/'timing.json').read_bytes()) for x in [orig,new/'Studio/release']]
M='#4DF1CC';V='#C6B9FF';D='#061220';W='#F0F6FF';S='#BBD1E4'
def run(*a):
 sp.run(['ffmpeg','-nostdin','-v','error','-xerror','-threads','2','-filter_threads','1','-filter_complex_threads','1','-y',*map(str,a)],check=True)
@lru_cache(maxsize=32)
def f(sz,mono=False):
 return ImageFont.truetype(str(R.parent/'fonts'/('DMMono_400Regular.ttf' if mono else 'DMSans_700Bold.ttf')),sz)
def text(x,y,s,size=32,color=W,mono=False,anchor='lm'):
 dr.text((x,y),s,font=f(size,mono),fill=color,anchor=anchor)
def panel():
 global dr,canvas
 canvas=Image.new('RGB',(1920,1080),D);dr=ImageDraw.Draw(canvas)
plan=[
 (0,1,'en',5,'The incident','Should you restart checkout?'),
 (1,1,'en',6,'The release','Would you ship this build?'),
 (0,3,'fr',3,'Le trajet','Par où passe la requête ?'),
 (2,53,'fr',3,'La réponse','Quel Pod a vraiment répondu ?'),
 (0,7,'en',3,'First decision','What can you report?'),
 (1,4,'en',3,'First decision','Is the Pod ready for traffic?'),
 (2,40,'fr',3,'Le verdict','La bonne version a-t-elle répondu ?')]
order=[];total=0
for j,(which,scene,lang,n,topic,hook) in enumerate(plan):
 row=tm[int(which>0)][scene-1];ss=row['begin']
 cut=row[lang][n-1][1];after=row[lang][n][0]
 frames=round(24*(cut+min(.3,(after-cut)*.55)));d=frames/24
 col=V if which==0 else M
 panel()
 dr.rounded_rectangle((56,22,413,97),20,fill=col)
 text(235,59,('V4.7   /   EP 01' if not which else 'V5.0   /   EP 11'),31,D,True,'mm')
 text(456,60,hook,42)
 text(1865,61,lang.upper()+'   '+('%02d:%02d'%(ss//60,ss%60))+'    /    0'+str(j+1),32,col,True,'rm')
 dr.line((0,117,1920,117),fill=col,width=4)
 for i in range(7):
  dr.rounded_rectangle((41,362+i*56,48,405+i*56),radius=3,fill=col if j==i else '#29435b')
 matte=tmp/f'{j}.png';canvas.save(matte)
 a=0 if which==2 else int(lang=='fr')
 graph=f'[1:v]scale=1696:954:flags=lanczos,setsar=1,format=yuv420p[v];[0:v][v]overlay=112:122:shortest=1,format=yuv420p[p];[1:a:{a}]aresample=48000,atrim=duration={d},asetpts=PTS-STARTPTS,afade=t=out:st={d-.065}:d=0.06[a]'
 seg=tmp/f'part-{j}.mkv'
 run('-loop','1','-framerate',24,'-i',matte,'-ss',ss,'-t',d,'-i',files[which],'-filter_complex',graph,'-map','[p]','-map','[a]','-map_chapters','-1','-threads','3','-c:v','libx264','-preset','veryfast','-crf',17,'-c:a','pcm_s16le','-t',d,seg)
 order+=['file '+seg.name];total+=frames
 print(j+1,topic,round(d,2),flush=True)
panel()
text(42,56,'ON-CALL LAB     /     MOHAMED ALI GHOUMA',27,S,True)
text(1876,56,'30:00    •    1080p    •    EN + FR',27,S,True,'rm')
text(42,139,'Two checkout investigations',64)
text(1876,144,'Deux enquêtes côté paiement',39,S,False,'rm')
for x,col,head,topic,stats in [(40,V,'V4.7    /    EP 01','Trace the failed request','10 chapters     80 scenes     10 quizzes'),(984,M,'V5.0    /    EP 11','Check who answered','15 chapters     75 scenes      8 quizzes')]:
 text(x,244,head,33,col,True)
 dr.rectangle((x,286,x+895,290),fill=col)
 text(x,868,topic,47,col)
 text(x,936,stats,30,W,True)
dr.line((42,995,1876,995),fill='#2b435a',width=2)
text(42,1038,'V5.0     /     English and French visuals',30,M,True)
text(1876,1038,'Visuels en anglais et en français',30,S,False,'rm')
board=tmp/'end.png';canvas.save(board)
graph='[1:v]scale=896:504:flags=lanczos,setsar=1[a];[2:v]scale=896:504:flags=lanczos,setsar=1[b];[0:v][a]overlay=40:292:shortest=1[u];[u][b]overlay=984:292:shortest=1,format=yuv420p[v]'
run('-loop','1','-framerate',24,'-i',board,'-ss',tm[0][2]['begin']+6,'-t',6,'-i',files[0],'-ss',tm[1][52]['begin']+7,'-t',6,'-i',files[2],'-f','lavfi','-i','anullsrc=r=48000:cl=mono','-filter_complex',graph,'-map','[v]','-map','3:a','-map_chapters','-1','-threads','3','-c:v','libx264','-preset','veryfast','-crf',17,'-c:a','pcm_s16le','-t','6',tmp/'end.mkv')
total+=144;order+=['file end.mkv']
lst=tmp/'cuts.txt';lst.write_text('\n'.join(order)+'\n')
part=tmp/'edition.mp4'
run('-f','concat','-safe','1','-i',lst,'-c:v','copy','-c:a','aac','-b:a','160k','-movflags','+faststart','-metadata','title=On-Call Lab | Motion Studio V4.7 and V5.0','-metadata','artist=Mohamed Ali Ghouma',part)
run('-i',part,'-map','0:v','-map','0:a','-f','null','-')
assert not out.exists();part.replace(out)
print('Comparison decoded',round(total/24,2),'s',out.stat().st_size,flush=True)
