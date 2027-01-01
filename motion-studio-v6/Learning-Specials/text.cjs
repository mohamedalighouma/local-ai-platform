'use strict';
const fs=require('fs');
const data=Array.from({length:8},(_,i)=>require('./frames/'+(i+1)+'.json'));
const stamp=t=>new Date(Math.round(t*1000)).toISOString().slice(11,23).replace('.',',');
const mm=t=>new Date(Math.round(t*1000)).toISOString().slice(14,19);
let srt=fs.readFileSync('opening.srt','utf8').replace(/\r/g,'').trim()+'\n\n',count=7,last=24.636;
let ff=';FFMETADATA1\ntitle=The Queue Beneath the Waves | Ollama and vLLM\nartist=Mohamed Ali Ghouma\nshow=The Kubernetes Adventures\n';
let transcript='# Module 03 · The Queue Beneath the Waves\n\n**Local models with Ollama and vLLM**  \nThe Kubernetes Adventures · Mohamed Ali Ghouma · 30:00\n\nA story inspired by pages 7 and 8 of the Agentic DevOps Visual Handbook. Results and prices belong to this fictional case. They are illustrative.\n\n';
function wrap(s){
 if(s.length<=43)return s;
 let ws=s.split(' '),best=1,d=1000;
 for(let j=1;j<ws.length;j++){
  let a=ws.slice(0,j).join(' '),b=ws.slice(j).join(' '),x=Math.abs(a.length-b.length);
  if(x<d){best=j;d=x}
 }
 return ws.slice(0,best).join(' ')+'\n'+ws.slice(best).join(' ')
}
function sub(t,e,x){
 if(t<last-.0001||e<=t||e>1800)throw Error('timing '+[t,e,last,x]);
 srt+=String(++count)+'\n'+stamp(t)+' --> '+stamp(e)+'\n'+wrap(x)+'\n\n';last=e;
}
function chapter(t,e,s){ff+='[CHAPTER]\nTIMEBASE=1/1000\nSTART='+t*1000+'\nEND='+e*1000+'\ntitle='+s+'\n'}
chapter(0,35,'Signal Flight and the dive');
sub(25.15,30.5,'[Kestrel dives below Cluster City]');
for(let [n,ch] of data.entries()){
 let base=35+220*n;
 chapter(base,n===7?1800:base+220,ch.title+' - '+ch.topic);
 transcript+='## '+mm(base)+' · '+ch.title+'\n\n'+ch.topic+'\n\n';
 for(let q of ch.lines){
  let t=q.t+base,e=q.end+base+.14,words=q.text.replaceAll('V L L M','vLLM').replaceAll('A P I','API').replaceAll('C P U','CPU').replaceAll('G P U','GPU');
  transcript+='**'+mm(t)+' · '+q.id+'**  \n'+words+'\n\n';
  let text=q.id+': '+words;
  if(text.length<80)sub(t,e,text);
  else{
   let list=text.split(' '),best=1,score=1e6;
   for(let j=3;j<list.length-1;j++){
    let left=list.slice(0,j).join(' '),right=list.slice(j).join(' ');
    let d=Math.abs(left.length-right.length)+Math.max(0,Math.max(left.length,right.length)-80)*10-(/[,.?!]$/.test(left)?16:0);
    if(d<score){score=d;best=j}
   }
   let p=t+(e-t)*(best-1)/(list.length-1);sub(t,p-.035,list.slice(0,best).join(' '));sub(p,e,list.slice(best).join(' '));
  }
  if(q.clue==='QUIZ')transcript+='*Choose before reading on.* '+ch.question+'  \nA. '+(ch.flip?ch.other:ch.correct)+'  \nB. '+(ch.flip?ch.correct:ch.other)+'\n\n'
 }
}
sub(1795.23,1799.22,'[A new signal pulses inside the envelope]');
fs.writeFileSync('Module-03.en.srt',srt);
fs.writeFileSync('chapters.ffmeta',ff);fs.writeFileSync('Transcript.md',transcript);
console.log(count,'cues',data.reduce((s,q)=>s+q.spoken,0),'seconds spoken');
