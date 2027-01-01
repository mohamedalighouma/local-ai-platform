'use strict';
const fs=require('fs'),cp=require('child_process');
const sr=32000,cap=x=>Math.min(1,Math.max(0,x));
const ff=(args)=>cp.execFileSync('ffmpeg',['-hide_banner','-v','error','-threads','1','-filter_threads','1',...args],{maxBuffer:60e6,windowsHide:true});
function buf(args,channels=2){
 let b=ff([...args,'-ac',''+channels,'-ar',''+sr,'-f','f32le','-']);
 return new Float32Array(b.buffer,b.byteOffset,b.byteLength/4)
}
let opening=buf(['-i','opening.mp4','-vn','-t','25','-af','volume=-1.4dB']),fx=buf(['-i','assets/fx.mp3']),bed=[buf(['-i','reef.mp3']),buf(['-i','tide.mp3']),buf(['-i','assets/score.mp3'])];
const effects={ping:[0,1.35,-15],jet:[3.2,5.9,-12],lock:[8.7,9.95,-16],buzz:[11,11.9,-20],tick:[13.95,14.3,-21],glow:[14.35,16,-14]};
const atlas=[[0,0,29.8],[0,30,59.8],[0,60,89.8],[0,90,119.9],[1,0,29.95],[1,30,59.83],[1,60,89.9],[1,90,119.9],[2,0,21.1],[2,24,47.9],[2,48,71.9],[2,72,95.67]];
const plans=[
 [0,5,6,2,10,1,4,9,3],
 [5,1,0,10,8,2,5,1,6],
 [6,5,2,4,0,8,3,10,1],
 [1,10,0,2,4,9,5,6,3],
 [6,9,1,2,0,10,5,3,6],
 [9,1,5,6,10,2,8,3,0],
 [1,5,10,0,2,4,8,3,6],
 [3,0,6,7,4,11,1,5,8]
];
const cues=[ [[0,'ping'],[17,'jet'],[38,'lock'],[87,'tick'],[206,'glow']],
 [[0,'lock'],[21,'tick'],[48,'glow'],[120,'buzz'],[195,'tick']],
 [[1,'jet'],[14,'lock'],[102,'buzz'],[213,'ping']],
 [[1,'tick'],[64,'lock'],[81,'tick'],[197,'lock'],[210,'glow']],
 [[0,'jet'],[10,'lock'],[29,'buzz'],[70,'lock'],[180,'glow']],
 [[2,'lock'],[41,'tick'],[118,'tick'],[207,'buzz']],
 [[1,'glow'],[61,'tick'],[105,'tick'],[187,'lock'],[216,'ping']],
 [[3,'tick'],[46,'lock'],[64,'jet'],[74,'glow'],[83,'ping'],[209,'buzz'],[218,'ping']]
];
let fd=fs.openSync('frames/sound.raw','w');
function write(raw,seconds,apply=true){
 let data=Buffer.alloc(seconds*sr*4);
 for(let i=0;i<seconds*sr*2;i++){
  let x=raw[i]??0;if(!Number.isFinite(x))throw Error('mix sample');
  data.writeInt16LE(apply?Math.round(28700*Math.tanh(x*1.17)):Math.round(30900*Math.max(-1,Math.min(x,1))),i*2);
 }
 fs.writeFileSync(fd,data)
}
write(opening,25,false);
for(let ch=0;ch<8;ch++){
 let intro=ch===0?10:0,seconds=220+intro+(ch===7?5:0),len=seconds*sr;
 let mix=new Float32Array(2*len),duck=new Float32Array(len);
 let sec=JSON.parse(fs.readFileSync('frames/'+(ch+1)+'.json','utf8'));
 let v=buf(['-f','s16le','-ar','24000','-ac','1','-i','frames/'+(ch+1)+'.pcm'],1);
 function place(src,when,start,end,db,fi,fo,music,pan=0){
  let x=Math.round(start*sr),n=Math.min((end-start)*sr|0,Math.floor(src.length/2)-x),peak=0,ms=0;
  for(let i=2*x;i<2*(x+n);i++){let y=src[i];peak=Math.max(peak,Math.abs(y));ms+=y*y}
  let mult=Math.min(10**(db/20)/(music?Math.sqrt(ms/(n*2)):peak),.49/peak);
  for(let j=0,k=Math.round(when*sr);j<n&&k<len;j++,k++){
   if(k<0)continue;
   let fade=cap(Math.min(j/(sr*fi),(n-j)/(sr*fo))),g=mult*fade*(music?1-.59*duck[k]:1-.28*duck[k]);
   mix[2*k]+=src[(x+j)*2]*g*(1-pan);
   mix[2*k+1]+=src[(x+j)*2+1]*g*(1+pan);
  }
 }
 for(let q of sec.lines){
  let a=(intro+q.t)*sr|0,b=(intro+q.end)*sr|0;
  for(let i=a-16000;i<b+17500&&i<len;i++)duck[i]=Math.max(duck[i],cap(Math.min((i-a+16000)/12500,(b+17500-i)/14000)));
  for(let i=a-1360;i<b+1700;i++){
   let x=i-intro*sr;
   let base=v[x]*1.09+(v[x-2313]||0)*(q.id==='Luma'?.094:.026);
   mix[2*i]+=base;mix[2*i+1]+=base
  }
  if(q.clue==='QUIZ'){place(fx,intro+q.end+.09,14.35,16,-17,.02,.1,false);place(fx,intro+q.end+6.6,13.95,14.3,-17,.02,.04,false)}
  else if(q.clue&&q.t>15)place(fx,intro+q.t-.31,13.95,14.3,-24,.02,.05,false,(q.t%1-.5)*.8)
 }
 let when=0;
 if(!ch){place(bed[1],0,87,98.6,-22,.37,1.9,true);when=10}
 for(let id of [...plans[ch].slice(0,1),...plans[ch].slice(1).map(j=>j<8?(j+2*(Number(sec.module)%4))%8:8+(j-8+Number(sec.module))%4),8,3,7]){
  if(when>=seconds)break;
  let [track,s,e]=atlas[id];let last=e-s+when>seconds;
  place(bed[track],when,s,Math.min(e,s+seconds-when),ch===7&&id===7?-22:-25.5,1.36,last?2.45:1.55,true);
  when+=e-s-1.18
 }
 for(let [t,k] of cues[ch]){let [a,b,db]=effects[k];place(fx,t+intro,a,b,db,.02,.08,false,.13*sinval(t))}
 function sinval(x){return Math.sin(x*.12)}
 if(ch===7)for(let j=0;j<sr*1.4;j++)for(let k=1;k<=2;k++)mix[mix.length-2*j-k]*=j/(sr*1.4);
 write(mix,seconds);console.log(ch+1,seconds)
}
fs.closeSync(fd);
if(fs.statSync('frames/sound.raw').size!==4*sr*1800)throw Error('length')
ff(['-f','s16le','-ar','32000','-ac','2','-i','frames/sound.raw','-ar','48000','-c:a','aac','-b:a','144k','-movflags','+faststart','-y','mix.m4a']);
fs.unlinkSync('frames/sound.raw');
