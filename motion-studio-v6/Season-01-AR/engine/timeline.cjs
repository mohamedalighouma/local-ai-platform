'use strict';
const fs=require('fs'),cp=require('child_process');
const sr=24000,FPS=24,clip=x=>Math.max(0,Math.min(1,x));
function build(i){
 let ch=JSON.parse(fs.readFileSync('speech/'+i+'.json','utf8')),speed=1;
 const b=cp.execFileSync('ffmpeg',['-v','error','-i','speech/'+i+'.opus','-ac','1','-ar','24000','-f','f32le','-'],{maxBuffer:40e6});
 const src=new Float32Array(b.buffer,b.byteOffset,b.length/4),dst=new Float32Array(sr*220);
 if(src.length!==dst.length)throw Error('Incorrect source length');
 dst.set(src);
 for(let q of ch.lines){
  let a=Math.floor(q.t*sr),b=Math.floor(q.end*sr),m=0;
  for(let n=a;n<b;n++)m+=dst[n]*dst[n];
  if(Math.sqrt(m/(b-a))<.010||q.end<=q.t||q.end>219)throw Error('quiet or mistimed speech '+i+' '+q.text);
 }
 const wav=Buffer.alloc(220*sr*2);for(let n=0;n<dst.length;n++)wav.writeInt16LE(Math.round(32767*Math.min(.999,Math.max(-.999,dst[n]))),2*n);
 fs.writeFileSync('frames/'+i+'.pcm',wav);
 let code='',hi=0;
 for(let f=0;f<220*FPS;f++){
  let en=0,h=0,l=0,z=0;
  for(let n=f*1000;n<(f+1)*1000;n++){let x=dst[n];z+=.18*(x-z);l+=z*z;h+=(x-z)**2;en+=x*x}
  let open=clip((Math.sqrt(en/1000)-.007)*5.5);
  code+='abcdefghijklmnopqrstuvwxyzABCDEFGHIJKLMNOPQRSTUVWXYZ'[Math.round(open*15)+(l>h*1.25?16:h>l*.84?32:0)];
 }
 ch.lips=code;ch.stretch=speed;ch.n=i;ch.spoken=+ch.lines.reduce((a,b)=>a+b.end-b.t,0).toFixed(1);
 ch.flip=[true,false,true,false,false,true,true,false][(i+Number(ch.module)-1)%8];
 console.log(i,'speech',ch.spoken,'s');fs.writeFileSync('frames/'+i+'.json',JSON.stringify(ch));
}
for(let i=1;i<=8;i++)if(fs.existsSync('speech/'+i+'.json')&&!fs.existsSync('frames/'+i+'.json'))build(i)
