'use strict';
const fs=require('node:fs'), P=require('node:path'), assert=require('node:assert/strict'), crypto=require('node:crypto');
const root=__dirname, catalog=require('./season.json');
const sha=x=>crypto.createHash('sha256').update(x).digest('hex');
function parse(id){
 let meta=catalog[id];assert(meta,'unknown module');
 let txt=fs.readFileSync(P.join(root,'catalog',id+'.txt'),'utf8').replace(/^\uFEFF/,'').replace(/\r/g,'');
 let ch=[],q,unique=new Set();
 for(let row of txt.split('\n')){
  if(!row.trim())continue;
  const a=row.trim().split('|').map(v=>v.trim());
  if(a[0].startsWith('#')){
   assert(a.length===6&&a.every(Boolean)&&a[3]!==a[4],row);
   q={...meta,title:a[0].slice(1),topic:a[1],question:a[2],correct:a[3],other:a[4],why:a[5],lines:[]};
   assert(q.question.length<=89&&q.correct.length<=40&&q.other.length<=40,row);
   ch.push(q);
  }else{
   const [id,mood,text,clue='']=a;
   assert(q&&/^(Pip|Rin|Luma|Sol)$/.test(id)&&/^(joy|fear|shock|sad|neutral|think|angry)$/.test(mood)&&text&&text.length<=214&&a.length<=4,row);
   q.lines.push({id,mood,text,clue});unique.add(text.toLowerCase());
  }
 }
 assert.equal(ch.length,8,'chapters');
 for(let c of ch){
  const n=c.lines.map(l=>l.text).join(' ').split(/\s+/).length;
  assert(c.lines.length===24&&n>=285&&n<=476,c.title+' '+c.lines.length+' lines, '+n+' words');
  assert.equal(c.lines.filter(t=>t.clue==='QUIZ').length,1,c.title);
  const j=c.lines.findIndex(t=>t.clue==='QUIZ');assert(j>1&&j<22,c.title+' quiz');
 }
 assert(unique.size>=186&&new Set(ch.map(c=>c.question)).size===8);
 return ch
}
function prepare(id){
 const data=JSON.stringify(parse(id),null,1);
 const dir=P.join(root,'Module-'+id);
 fs.mkdirSync(dir,{recursive:true});
 if(fs.existsSync(P.join(dir,'QA-PASS.json')))throw Error('Verified work is immutable');
 const dest=P.join(dir,'script.json');
 if(fs.existsSync(dest))assert.equal(sha(fs.readFileSync(dest)),sha(data),'different script already staged');
 else fs.writeFileSync(dest,data,{flag:'wx'});
 for(const f of fs.readdirSync(P.join(root,'engine'),{withFileTypes:true})){
  const src=P.join(root,'engine',f.name),to=P.join(dir,f.name);
  if(f.isDirectory()&&f.name==='assets')fs.cpSync(src,to,{recursive:true,force:false});
  if(f.isFile()&&/\.(?:mp4|mp3|srt|html|py|cjs)$/.test(f.name)){
   if(!fs.existsSync(to)||!/\.(?:mp4|mp3)$/.test(f.name))fs.copyFileSync(src,to);
  }
 }
 for(const sub of ['frames','speech'])fs.mkdirSync(P.join(dir,sub),{recursive:true});
 return dir
}
module.exports={sha,parse,prepare};
if(require.main===module){
 for(const id of process.argv.slice(2)){
  let ch=parse(id);
  console.log(id,ch.map(c=>c.lines.map(x=>x.text).join(' ').split(/\s+/).length).join(' '),'words',sha(JSON.stringify(ch)).slice(0,8))
 }
}
