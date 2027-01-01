'use strict';
const fs=require('node:fs'),cp=require('node:child_process');
const cues=require('./audio/cues.json'),sr=32000,N=300*sr;
const ff=(args,m)=>cp.execFileSync('ffmpeg',['-nostdin','-v','error','-threads','1',...args],{maxBuffer:140e6,...m});
function read(f,ch=2){const b=ff(['-i','audio/'+f,'-ar',''+sr,'-ac',''+ch,'-f','f32le','-']);return new Float32Array(b.buffer,b.byteOffset,b.byteLength/4)}
const lim=x=>Math.max(0,Math.min(x,1));
function clock(t){return new Date(Math.round(t*1000)).toISOString().slice(11,23).replace('.',',')}
function wrap(txt){let parts=txt.split(' '),i=0;
 if(txt.length<43)return txt;
 while(parts.slice(0,i).join(' ').length<txt.length/2-3)i++;
 return parts.slice(0,i).join(' ')+'\n'+parts.slice(i).join(' ')
}
const foley=[[4.1,5.48,'[alarm pulses three times]'],[18,19.65,'[three faint pings]'],[60.1,62.2,'[engines surge]'],[70.1,71.5,'[metal clatters]'],[97,98.5,'[toaster pops]'],[244.1,246.1,'[beacon hum rises]'],[260.2,262,'[three answering pings]'],[278,280,'[a distant reply]'],[296,297.6,'[signal repeats]']];
function prep(){
 const rows=fs.readFileSync('story.txt','utf8').trim().split(/\r?\n/);
 if(rows.length!==cues.length)throw Error('recast after script change');
 const lines=cues.map((q,i)=>{
  if([q.t,q.id,q.mood,q.text].join('|')!==rows[i]||q.end<=q.t||q.end>(cues[i+1]?.t??300)-.12)throw Error('check voice timing '+i);
  return [q.t,q.end,q.id+': '+q.text.replace('Git Ops','GitOps')]
 });
 for(let b of foley)if(!lines.some(a=>a[0]<b[1]&&a[1]>b[0]))lines.push(b);
 lines.sort((a,b)=>a[0]-b[0]);
 fs.writeFileSync('work/E01.en.srt',lines.map(([s,e,x],i)=>{
  let end=Math.min((lines[i+1]?.[0]??300)-.065,Math.max(e+.18,s+Math.max(1.15,x.length/18)));
  return (i+1)+'\n'+clock(s)+' --> '+clock(end)+'\n'+wrap(x)+'\n'
 }).join('\n'));
 const speech=read('dialogue.opus',1),score=read('score.mp3'),fx=read('fx.mp3');
 if(speech.length!==N || score.length<sr*190)throw Error('Missing audio');
 const shape=[];
 for(let fi=0;fi<7200;fi++){
  let a=0,lo=0,hi=0,z=0;
  let st=Math.floor(fi*sr/24),stop=Math.min(N,st+1400);
  for(let i=st;i<stop;i++){
   let x=speech[i];z+=.18*(x-z);lo+=z*z;hi+=(x-z)**2;a+=x*x;
  }
  shape.push([Math.round(100*lim((Math.sqrt(a/1400)-.008)*5.45)),lo>hi*1.35?'round':hi>lo*.85?'wide':'rest'])
 }
 fs.writeFileSync('work/lips.json',JSON.stringify(shape));
 const bed=new Float32Array(2*N), duck=new Float32Array(N);
 for(let q of cues){
  for(let i=Math.max(0,(q.t-.38)*sr|0);i<Math.min(N,(q.end+.55)*sr);i++)duck[i]=Math.max(duck[i],Math.min(lim((i/sr-q.t+.38)/.34),lim((q.end+.55-i/sr)/.45)));
 }
 function place(buf,at,a,b,target,fadeIn,fadeOut,pan=0,rate=1,music=false){
  let l=Math.round(a*sr),n=Math.floor((b-a)*sr/rate),e=0,pk=0;
  for(let i=2*l;i<2*l+n*rate;i++){let x=buf[i];e+=x*x;pk=Math.max(pk,Math.abs(x))}
  let gain=10**(target/20)/(music?Math.sqrt(e/(n*rate)):pk||1);
  for(let i=0,idx=Math.round(at*sr);i<n&&idx+i<N;i++){
   let g=gain*Math.min(lim(i/sr/fadeIn),lim((n-i)/sr/fadeOut))*(music?1-.6*duck[idx+i]:1-.20*duck[idx+i]);
   let p=2*(l+Math.floor(i*rate)),u=2*(idx+i),x=i/n;
   let panNow=Array.isArray(pan)?pan[0]+x*(pan[1]-pan[0]):pan;
   bed[u]+=buf[p]*g*Math.sqrt(1-panNow);bed[u+1]+=buf[p+1]*g*Math.sqrt(1+panNow);
  }
 }
 // Parallel strings and mallets answer a lighthouse pulse. Cut to near silence before first light.
 for(let [at,a,b,db,fi,fo] of [
 [0,0,20.8,-25,.4,1.8],[18.6,24,46.6,-23,.45,2.4],[39,3,21.8,-26,1.4,1.8],
 [55,24,48,-23,1.35,1.6],[77.4,50,71.8,-24,1,1.65],[98,48,69.3,-25,.4,1.5],
 [118,72,95,-27,1.7,2.4],[139.4,2,21.6,-25,1.4,1.5],[158,49,71.5,-25,.8,1.9],
 [178.8,4,22,-26,1.4,1.3],[195.1,50,60.9,-26,1.3,1.1],[204.1,25,48,-24,.7,1.7],
 [225.5,4,21.5,-25,1.5,2.4],[243.25,72,95.7,-23,1,2.3],[265.2,54,67,-27,1,1.6],
 [278.8,0,21.15,-26,1.8,2.1]]) place(score,at,a,b,db,fi,fo,0,1,true);
 const effects={ping:[0,1.35,-14],jet:[3.2,5.9,-10],lock:[8.7,9.95,-13],buzz:[11,11.9,-16],tick:[13.95,14.3,-16],glow:[14.35,16,-14]};
 for(let [what,at,pan=0,rate=1,vol=0] of [
 ['buzz',.22,.3],['ping',4.05],['buzz',7.9,.3,.85],['jet',9.4,[.6,-.6],.75,-6],
 ['ping',17.6,-.16],['jet',19.1,[-.65,.6]],['glow',22.4],['tick',26.5],['ping',30.3,.21,1.21,-4],['tick',36,.33],['ping',40.75,0,1.25,-5],
 ['jet',44.3,[-.5,.5],.76,-4],['lock',51.15],['glow',55.95,.32],['jet',59.25,[-.75,.65],.75],['jet',63.35,[.55,-.65],1.22,-4],['jet',67.5,[-.35,.72],1.18,-4],['lock',70.1],['buzz',71,.5,.75],['lock',77.03,0,.8],['buzz',86.42],['tick',91,.1],['tick',93.57,-.3],['lock',96.85],['buzz',100.6,.15],['buzz',104.88,-.3,.64],['tick',113.4],['jet',122,[-.55,.65],.69,-13],['tick',140.35],['tick',145.1,.42],['buzz',148.55],['tick',156.95],['tick',161.65,-.27],['glow',164.8],['tick',170.12],['tick',176.5],['glow',178.2,.3,.8,-5],['buzz',192.3],['jet',202.8,[.4,-.7],.78],['lock',212.2],['tick',218.2],['tick',222.8],['lock',228.65],['glow',232],['tick',237.9],['buzz',241.7,0,.63,-2],['glow',243.85,.1,.59,3],['ping',250],['jet',255.6,[-.6,.6],.65,-4],['ping',260.2],['ping',265.65,.5,1.17,-2],['lock',270.05],['buzz',274],['ping',277.87,-.23,.7],['buzz',283.23],['tick',288.5],['ping',295.96,0,.69,1],['buzz',298,.1,.53]]) {
  const [a,b,db]=effects[what];place(fx,at,a,b,db+vol,.023,.06,pan,rate,false)
 }
 const dst=Buffer.alloc(4*N);let q=0;
 for(let i=0;i<N;i++){
  while(q<cues.length-1&&cues[q+1].t<=i/sr)q++;
  const ai=cues[q].id==='Luma',v=speech[i],echo=speech[i-2250]||0;
  for(let ch=0;ch<2;ch++){
   let y=bed[2*i+ch]+v*1.05+echo*(ai?.1:.035)+(ai?.05*(speech[i-560]||0):0);
   if(!Number.isFinite(y))throw Error('bad mix');
   dst.writeInt16LE(Math.round(29600*Math.tanh(1.23*y)*lim((N-i)/sr/.38)),4*i+2*ch)
  }
 }
 ff(['-f','s16le','-ar','32000','-ac','2','-i','-','-ar','48000','-c:a','aac','-b:a','160k','-y','work/mix.m4a'],{input:dst});
 console.log('Prepared',cues.length,'lines,',lines.length,'captions,',shape.length,'mouth frames');
}
module.exports={prep};
if(require.main===module)prep();
