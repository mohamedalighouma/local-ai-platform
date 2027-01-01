'use strict';
const fs=require('node:fs'),{createCanvas}=require('@napi-rs/canvas'),{spawn}=require('node:child_process'),{once}=require('node:events');
// A direct pilot command takes the same finishing route as npm run pilot.
if(process.argv[2]==='pilot'&&process.argv[3]!=='--story-stage'){
 require('node:child_process').execFileSync(process.execPath,[require.resolve('./pipeline.cjs'),'pilot'],{cwd:__dirname,stdio:'inherit',windowsHide:true});
 process.exit(0);
}
const {shots,frame}=require('./director.cjs');
const cv=createCanvas(1920,1080),c=cv.getContext('2d');
const mode=process.argv[2]||'preview',start=Date.now();
if(mode==='board'){
 const thumb=createCanvas(480,270),b=thumb.getContext('2d');fs.mkdirSync('work/boards',{recursive:true});
 for(let s of shots){
  const n=Math.floor((s.t*.46+s.end*.54)*24); frame(c,n);
  b.drawImage(cv,0,0,480,270);fs.writeFileSync('work/boards/'+String(s.i+1).padStart(2,'0')+'.jpg',thumb.toBuffer('image/jpeg',92))
 }
 console.log(shots.length,'boards')
}else if(mode==='still'){
 frame(c,Math.round(Number(process.argv[3])*24));fs.writeFileSync('work/still.png',cv.toBuffer('image/png'));
}else encode().catch(e=>{console.error(e);process.exitCode=1});
async function encode(){
 const pilot=mode==='pilot';
 if(!pilot&&mode!=='preview')throw Error('Use pilot or preview');
 const from=pilot?0:96*24,total=pilot?7200:24*7,stem='work/'+mode;
 if(pilot&&fs.existsSync(stem+'.mp4'))throw Error('Archive previous cut before rendering');
 const proc=spawn('ffmpeg',['-hide_banner','-loglevel','error','-y','-f','rawvideo','-pix_fmt','rgba','-s','1920x1080','-r','24','-i','pipe:0',...(!pilot?['-ss','96','-t','7']:[]),'-i','work/mix.m4a',...(pilot?['-i','work/E01.en.srt']:[]),'-map','0:v','-map','1:a',...(pilot?['-map','2:s','-c:s','mov_text','-metadata:s:s:0','language=eng','-disposition:s:0','default']:[]),'-metadata:s:a:0','language=eng','-metadata','title=The Kubernetes Adventures - The CrashLoopBackOff Mystery','-metadata','artist=Mohamed Ali Ghouma','-filter_threads','1','-c:v','libx264','-preset','veryfast','-threads','2','-crf','18','-pix_fmt','yuv420p','-g','48','-c:a','copy','-movflags','+faststart',stem+'.part.mp4'],{stdio:['pipe','ignore','inherit'],windowsHide:true});
 const finished=once(proc,'close');proc.stdin.on('error',()=>{});
 for(let i=0;i<total;i++){
  frame(c,from+i);
  if(!proc.stdin.write(cv.data()))await once(proc.stdin,'drain');
  if((i+1)%240===0){
   const msg={frames:i+1,seconds:(Date.now()-start)/1000,rss:Math.round(process.memoryUsage().rss/1048576)};
   fs.writeFileSync(stem+'.status',JSON.stringify(msg));console.log(msg);
   if(require('node:os').freemem()<1.6*1024**3&&process.platform==='win32'){proc.stdin.end();throw Error('Host pressure')}
  }
 }
 proc.stdin.end();let [code]=await finished;
 if(code!==0)throw Error('ffmpeg '+code);
 fs.renameSync(stem+'.part.mp4',stem+'.mp4');
 console.log('Done',mode,total,(Date.now()-start)/1000)
}
