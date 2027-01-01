'use strict';
const fs=require('node:fs'),cp=require('node:child_process'),{createCanvas}=require('@napi-rs/canvas'),{once}=require('node:events');
const {draw}=require('./action.cjs'),ch=Array.from({length:8},(_,i)=>require('./frames/'+(i+1)+'.json'));
const fps=12,w=1920,h=1080,cv=createCanvas(w,h),c=cv.getContext('2d');
const os=require('os');
const mode=process.argv[2]||'full';
let start=Date.now();
async function run(){
 const path='frames/film.mp4',all=mode==='full',N=all?1775*fps:fps*10;
 let out=all?path:'frames/sample.mp4';
 if(all&&fs.existsSync(out))throw Error('Use an empty output path');
 let proc=cp.spawn('ffmpeg',['-hide_banner','-v','error','-y','-f','rawvideo','-pix_fmt','rgba','-s','1920x1080','-framerate',String(fps),'-i','pipe:0','-an','-filter_threads','2','-pix_fmt','yuv420p','-threads','4','-c:v','libx264','-preset','veryfast','-crf','22','-tune','animation','-g','36','-video_track_timescale','24000',out+'.tmp.mp4'],{stdio:['pipe','ignore','inherit']});
 let finished=once(proc,'close');
 for(let i=0;i<N;i++){
  if(i%240===0&&os.freemem()<2.3*2**30){
   console.log('Low memory, waiting',i);
   while(os.freemem()<3.2*2**30)Atomics.wait(new Int32Array(new SharedArrayBuffer(4)),0,0,30000);
  }
  draw(c,(all?25:73)+i/fps,ch);
  if(!proc.stdin.write(cv.data()))await once(proc.stdin,'drain');
  if((i+1)%240===0||i+1===N)console.log(i+1,N,Date.now()-start,Math.round(process.memoryUsage().rss/1e6));
 }
 proc.stdin.end();let [code]=await finished;if(code)throw Error('ffmpeg '+code);
 fs.renameSync(out+'.tmp.mp4',out)
}
run().catch(e=>{console.error(e);process.exitCode=1});
