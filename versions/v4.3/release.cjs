// Read-only gate over ten releases and the actual project and engine inputs.
// Generates aggregate tables and the player. Does not launch any renderer.
'use strict';
const fs=require('node:fs'),path=require('node:path'),crypto=require('node:crypto'),assert=require('node:assert/strict');
const loc=(...names)=>path.join(__dirname,...names);
const read=(...names)=>JSON.parse(fs.readFileSync(loc(...names),'utf8'));
const hash=(...names)=>crypto.createHash('sha256').update(fs.readFileSync(loc(...names))).digest('hex');
const match=(...ns)=>{for(const n of ns)assert(n!==''&&n!=='..'&&!n.includes('\\')&&!n.includes(':')&&!path.isAbsolute(n))};
function save(file,content){
 if(fs.existsSync(loc(file)))assert(fs.readFileSync(loc(file),'utf8')===content,'Earlier file differs '+file);
 else fs.writeFileSync(loc(file),content,{flag:'wx'})
}
const ids=Array.from({length:10},(_,i)=>String(i+1).padStart(2,'0'));
function integrity(ids){
 const engine=read('engine.json'),pin=hash('engine.json');
 for(const [f,digest] of Object.entries(engine)){
   const names=f.split('/');match(...names);assert.equal(hash(...names),digest,'Engine changed '+f)
 }
 const logs=fs.readdirSync(loc('logs'));
 const all=new Set();
 for(const id of ids){
  const exp=(...x)=>['exports',id,...x],proj=(...x)=>['projects',id,...x];
  const ev=read(...exp('evidence.json')),rev=read(...proj('review.json'));
  assert.equal(ev.slot,'class-2027-01-'+id);
  assert.deepEqual(rev,read(...exp('review.json')));assert.deepEqual(ev.inputs,rev.inputs);
  assert.equal(ev.slot,rev.slot);
  assert.deepEqual(ev.measurements,read(...proj('expected.json')));assert.deepEqual(ev.sources,read(...proj('sources.json')));
  for(const [key,d] of Object.entries(rev.inputs)){match(key);assert.equal(hash(...proj(key)),d)}
  assert.deepEqual(read(...proj('lesson.json')),read(...exp('lesson.json')));
  const m=read(...exp('media.json'));assert(!all.has(m.sha256));all.add(m.sha256);
  const receipts=logs.filter(f=>f.startsWith(id+'-')&&f.endsWith('.json')).map(f=>read('logs',f));
  assert(receipts.some(v=>v.exit===0&&v.enginePin===pin&&v.movie===m.sha256&&v.id===id),'Missing completed job '+id);
  const scenes=read(...exp('timing.json')),course=read(...exp('course.json'));
  assert.equal(scenes.length,80);assert.equal(course.chapters.length,10);
  assert.equal(Object.keys(course.quiz).length,10);
  for(const [key,q] of Object.entries(course.quiz)){
   const sc=scenes[Number(key)-1],stop=Math.min(sc.answer_en,sc.answer_fr)-.95;
   assert(sc.type==='quiz'&&stop>0&&stop<sc.end-sc.begin,'Invalid pause');
  }
 }
 console.log('Engine, projects, experiments, unique media references, quiz timing and receipts verified for',ids.length,'episodes.')
}
function resources(entries,input){
 const cols=['Episode','Samples','Renderer memory.peak high water B','Windows free RAM minimum B','Windows drive free minimum B','Sampled job maximum B','Job B at export','Sampled tmp maximum B','First UTC','Last UTC'];
 const rows=[cols];
 for(const row of entries){
  const id=row.id;
  const samples=input.filter(s=>s.id===id&&s.utc>=row.start&&s.utc<=row.finish).sort((a,b)=>a.utc.localeCompare(b.utc));
  const size=read('exports',id,'benchmark.json').bytes.workspace;
  const stat=(k,fn=Math.max)=>{if(!samples.length)return '';
    const n=samples.map(x=>x[k]);assert(n.every(y=>Number.isSafeInteger(y)&&y>=0));return fn(...n)};
  rows.push([id,samples.length,stat('peak'),stat('ram_free',Math.min),stat('drive_free',Math.min),stat('work'),size,stat('tmp_used'),samples[0]?.utc||'',samples.at(-1)?.utc||''])
 }
 return rows.map(a=>a.map(v=>'"'+v+'"').join(',')).join('\r\n')+'\r\n'
}
function main(){
 integrity(ids);
 require('./collection.cjs');
 const prod=read('Production.json');
 assert.equal(prod.films,10);assert.equal(prod.media_hours,5);assert.equal(prod.distinct_fr,800);assert.equal(prod.distinct_en,800);
 const src=loc('logs','resource-samples.ndjson');
 const data=fs.existsSync(src)?fs.readFileSync(src,'utf8').trim().split(/\r?\n/).filter(Boolean).map(s=>JSON.parse(s)):[];
 save('Resources.csv',resources(prod.entries,data));
 require('./report.cjs')
}
if(require.main===module)main()
module.exports={integrity,resources}

