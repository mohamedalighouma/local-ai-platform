const fs=require('node:fs'),path=require('node:path'),os=require('node:os');
const {execFileSync:exec}=require('node:child_process');
const entries=[
  [
    "v3",
    "Synchronize two narrations",
    "A shared clock gives English and French viewers time to read the same clue."
  ],
  [
    "v4",
    "Explain a refused connection",
    "A running application can still refuse a request sent to the wrong port."
  ],
  [
    "v4.3",
    "Recover one chapter",
    "Independent project inputs let an operator recover one chapter at a time."
  ],
  [
    "v4.5.1",
    "Make evidence readable",
    "The redesigned opening asks for a prediction before revealing the evidence."
  ],
  [
    "v4.6",
    "Direct attention to the route",
    "Directed cues guide the eye from the opening question to the route."
  ],
  [
    "v4.7",
    "Replay a gateway failure",
    "Direct traffic succeeds while the gateway returns 503. Check the upstream first."
  ],
  [
    "v5.0",
    "Decide whether to release",
    "A running Pod alone cannot justify a release. Inspect readiness before shipping."
  ],
  [
    "v6.0",
    "Stage a character scene",
    "The director combines sets, camera moves and characters into a timed scene."
  ]
];
const dir=fs.mkdtempSync(path.join(os.tmpdir(),'studio-tour-'));
console.log(dir);
process.chdir(dir);
fs.copyFileSync(path.resolve(__dirname,'../versions/v3/fonts/DMSans_700Bold.ttf'),'title.ttf');
const sources=process.argv.slice(2);
if(sources.length!==8) throw Error('Supply eight absolute MP4 paths in version order');
const clips=[];
for (const [i,[version,title,line]] of entries.entries()){
 if (!line || line.trim().length<30 || !line.endsWith('.')) throw Error('Missing explanation for '+version);
 const src=sources[i];
 if(path.basename(src)!==version+'.mp4') throw Error('Expected '+version+'.mp4');
 const filter="scale=1152:648,pad=1280:720:64:0:color=0x071328,"+
 "drawtext=fontfile=title.ttf:text='"+version+"':fontcolor=0x63efd4:fontsize=19:x=6:y=20,"+
 "drawtext=fontfile=title.ttf:text='"+line+"':fontcolor=white:fontsize=23:x=(w-text_w)/2:y=672";
 exec('ffmpeg',['-v','error','-i',src,'-vf',filter,'-c:v','libx264','-threads','2','-crf','19','-pix_fmt','yuv420p',i+'.mp4']);
 exec('ffmpeg',['-v','error','-ss','4','-i',i+'.mp4','-frames:v','1','-vf','scale=800:450','-q:v','3',version+'.jpg']);
 clips.push("file '"+i+".mp4'");
 console.log(title);
}
fs.writeFileSync('clips.txt',clips.join('\n')+'\n');
exec('ffmpeg',['-v','error','-f','concat','-i','clips.txt','-c','copy','-movflags','+faststart','Motion-Studio-Tour.mp4']);
const [s]=JSON.parse(exec('ffprobe',['-v','error','-count_frames','-show_streams','-of','json','Motion-Studio-Tour.mp4'])).streams;
if(+s.duration!==120 || +s.nb_read_frames!==1440) throw Error('Tour duration or frame count mismatch');
console.log('Verified',s.duration,s.nb_read_frames);
