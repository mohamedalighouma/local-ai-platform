'use strict';
const fs=require('fs'),cp=require('child_process');
const sr=24000,FPS=24,clip=x=>Math.max(0,Math.min(1,x));
function build(i){
 let ch=JSON.parse(fs.readFileSync('speech/'+i+'.json','utf8')),speed=Math.min(1.04,Math.max(.845,ch.talk/163));
 const b=cp.execFileSync('ffmpeg',['-v','error','-i','speech/'+i+'.opus','-af','atempo='+speed,'-ac','1','-ar','24000','-f','f32le','-'],{maxBuffer:40e6});
 const src=new Float32Array(b.buffer,b.byteOffset,b.length/4),dst=new Float32Array(sr*220);
 let weight=ch.lines.map((l,n)=>[3,8,14,19,23].includes(n)?1.46:.88),elapsed=5;
 let gap=(220-5-7-2.2-ch.talk/speed)/weight.reduce((x,y)=>x+y);
 for(let [j,q] of ch.lines.entries()){
  let from=Math.round(q.t*sr/speed),len=Math.round((q.end-q.t)*sr/speed),offset=Math.round(elapsed*sr);
  let sample=src.subarray(from-1050,from+len+1500);
  dst.set(sample,offset-1050);
  q.t=+elapsed.toFixed(3);q.end=+(elapsed+len/sr).toFixed(3);
  elapsed+=len/sr+weight[j]*gap+(q.clue==='QUIZ'?7:0);
 }
 if(elapsed<217.7||elapsed>217.95||gap<0.7||gap>4.5)throw Error('timing '+[i,gap,elapsed]);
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
