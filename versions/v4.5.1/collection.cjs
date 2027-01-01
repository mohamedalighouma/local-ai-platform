// Read-only collection builder, given finished releases and their Windows receipts.
const {aggregate}=require('./handoff.cjs'),fs=require('node:fs'),path=require('node:path'),crypto=require('node:crypto'),assert=require('node:assert/strict');
const root=__dirname, get=p=>JSON.parse(fs.readFileSync(p,'utf8'));
const dig=d=>crypto.createHash('sha256').update(d).digest('hex');
function clock(s){const [h,m,b]=s.replace(',','.').split(':').map(Number);return h*3600+m*60+b}
function cues(f){return fs.readFileSync(f,'utf8').trim().split(/\r?\n\r?\n/).map(x=>{let [i,t,...a]=x.split(/\r?\n/);return [...t.split(' --> ').map(clock),a.join(' ')]})}
function offsets(f){
 const fd=fs.openSync(f,'r'),b=Buffer.alloc(5000000);fs.readSync(fd,b);fs.closeSync(fd);
 const tracks=[];for(let i=b.indexOf('trak');i>=0;i=b.indexOf('trak',i+4))if(b.toString('ascii',i+8,i+12)==='tkhd')tracks.push(i);
 assert.deepEqual(tracks.map(i=>b.readUInt32BE(i+24)),[1,2,3,4,5,6]);
 return tracks.slice(1,3)
}
function main(){
 let list=[],seen=new Set(),titles=new Set(),scripts={en:new Set(),fr:new Set()};
 for(let i=1;i<=10;i++){
  const id=String(i).padStart(2,'0'),f=path.join(root,'exports',id),read=name=>get(path.join(f,name+'.json'));
  if(!fs.existsSync(path.join(f,'seal.json')))continue;
  const {size,movie,sha256,timing,receipts}=aggregate(id);
  const c=read('course'),s=read('lesson'),t=read('timing'),m=read('media'),qa=read('qa'),b=read('benchmark');
  assert(!seen.has(sha256)&&!titles.has(c.name));seen.add(sha256);titles.add(c.name);
  for(const row of s)for(const l in scripts){
    let h=dig(row[l].normalize('NFKC').toLowerCase().replace(/[\p{P}\s]+/gu,' ').trim());assert(!scripts[l].has(h),'Repeated narration '+id+' '+l);scripts[l].add(h)
  }
  const questions=Object.entries(c.quiz).map(([k,q])=>{
   const j=Number(k)-1,x=t[j];return {at:x.begin,stop:x.begin+Math.min(x.answer_en,x.answer_fr)-.95,end:x.end,options:s[j].items,answer:q[0],take:s[j].take,title:s[j].title,explain:{en:s[j].en,fr:s[j].fr}}});
  const entry={id,file:movie,name:c.name,about:c.subtitle,slot:c.slot,chapters:c.chapters.map(([a,en,fr],i)=>({en,fr,at:m.chapter_starts[i]})),questions,
   sha256,size,tracks:offsets(path.join(f,movie)),seconds:timing.host_seconds,start:timing.started,finish:timing.finished,attempts:receipts.length,stages:b.stages_s,
   frames:m.frames,captions:m.captions,narration:qa.audio,layouts:[...new Set(s.map(v=>v.kind))],reused:b.attempts.flatMap(a=>a.chapters_reused||[]),reading:qa.captions,
   cues:{en:cues(path.join(f,'en.srt')),fr:cues(path.join(f,'fr.srt'))}};
  for(let l of ['en','fr'])assert.equal(entry.cues[l].length,m.captions[l]);
  list.push(entry);
 }
 assert(list.length>0);
 const total=(fn)=>list.reduce((a,b)=>a+fn(b),0);
 const data={films:list.length,seconds:total(i=>i.seconds),bytes:total(i=>i.size),media_hours:list.length/2,publications:0,
 distinct_en:scripts.en.size,distinct_fr:scripts.fr.size,entries:list.map(({questions,cues,...r})=>r)};
 const table=[['Episode','Title','Started UTC','Completed UTC','Host seconds','Speech s','Alignment s','Recovery trial s','Render s','Master s','Extra QA s','Frames','English cues','French cues','Bytes','SHA256'],
 ...list.map(i=>[i.id,i.name,i.start,i.finish,i.seconds,...['speech','align','recovery_trial','render','master','verification'].map(k=>i.stages[k]),i.frames,i.captions.en,i.captions.fr,i.size,i.sha256])];
 const t=fs.readFileSync(path.join(root,'player.template.html'),'utf8');
 const files={'Watch.html':t.replace('/*LIST*/[]',()=>JSON.stringify(list).replace(/</g,'\\u003c')),
 'Production.json':JSON.stringify(data,null,2),'Generation-times.csv':'\ufeff'+table.map(a=>a.map(v=>'"'+String(v).replaceAll('"','""')+'"').join(',')).join('\r\n')+'\r\n'};
 for(let [k,v] of Object.entries(files)){
  let dest=path.join(root,k);
  if(fs.existsSync(dest))assert.equal(dig(fs.readFileSync(dest)),dig(v),'Keep earlier report '+k);
  else fs.writeFileSync(dest,v,{flag:'wx'})
 }
 console.log(data.films,'verified films',data.seconds,'seconds',data.bytes,'bytes',scripts.en.size,'distinct scenes per language')
}
main()

