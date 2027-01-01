'use strict';
// Checks the source catalog and simulates failures in temporary folders. Does not launch any episode.
const fs=require('node:fs'),path=require('node:path'),os=require('node:os'),vm=require('node:vm'),assert=require('node:assert/strict');
const {parse,sha}=require('./compile.cjs'),season=require('./season.json');
const ids=Object.keys(season).sort();
assert.deepEqual(ids,['01','02','04','05','06','07','08','09','10','11','12','13','14','15']);
const available=ids.filter(id=>fs.existsSync(path.join(__dirname,'catalog',id+'.txt'))&&fs.readFileSync(path.join(__dirname,'catalog',id+'.txt'),'utf8').trim().split(/\r?\n/).length>=200);
if(process.argv[2]!=='--partial')assert.equal(available.length,14);
let hashes=new Set(),questions=new Set();
for(const id of available){
 const raw=parse(id),sig=sha(JSON.stringify(raw));assert(!hashes.has(sig));hashes.add(sig);
 for(let c of raw){
  assert(c.title.length<=40&&c.topic.length<=38&&c.lines.length===24&&c.lines.filter(l=>l.clue&&l.clue!=='QUIZ').length>=5,c.title);
  assert(!questions.has(c.question),c.question);questions.add(c.question);
 }
 console.log(id,raw.reduce((n,c)=>n+c.lines.reduce((a,l)=>a+l.text.split(/\s+/).length,0),0),sig.slice(0,10));
}
console.log('Catalog checked',available.length,'modules,',questions.size,'different decision prompts');
function dryRun(inject){
 const tmp=fs.mkdtempSync(path.join(os.tmpdir(),'queue-simulation-'));
 const trace=[],stages=['voices','timing','subtitles','audio','bundle','quiz','render','assembly','verify'];
 const types={};
 const simulated=(id)=>({id,tag:'test'});
 try{
  fs.mkdirSync(path.join(tmp,'catalog'));fs.writeFileSync(path.join(tmp,'engine.ready'),'');
  for(const id of ids)fs.writeFileSync(path.join(tmp,'catalog',id+'.ready'),sha(JSON.stringify(simulated(id))));
  const compiler={parse:simulated,sha,prepare(id){let p=path.join(tmp,'Module-'+id);fs.mkdirSync(path.join(p,'frames'),{recursive:true});return p}};
  const fake={execFileSync(){return ''},spawnSync(cmd,args,{cwd}){
   let id=path.basename(cwd).slice(-2),stage=stages[trace.length%stages.length];
   assert.equal(stage==='voices'?'speak.cjs':stage==='timing'?'timeline.cjs':stage==='subtitles'?'text.cjs':stage==='audio'?'mix.cjs':stage==='assembly'?'finish.cjs':stage==='render'?'film.cjs':stage+'.cjs',args[0]);
   trace.push(id+':'+stage);
   if(inject===stage)return {status:1};
   if(stage==='verify'){
    let files={};
    for(let name of ['Module-'+id+'.mp4','player.html','episode.js']){
      fs.writeFileSync(path.join(cwd,name),'test fixture');
      files[name]={size:12,sha256:sha('test fixture')};
    }
    let proof={id,files,language:'eng',pass:true,duration:1800,frames:21900,quizCount:8,fullDecode:true};
    if(inject==='short')proof.duration=1799;
    if(inject==='hash')proof.files['episode.js'].sha256='changed';
    fs.writeFileSync(path.join(cwd,'QA-PASS.json'),JSON.stringify(proof));
   }
   return {status:0}
  }};
  let fakeProcess={cwd:()=>tmp,chdir(){},platform:'test',pid:49999,execPath:'fake'};
  let env={__dirname:tmp,require(name){
   if(name==='./season.json')return season;
   if(name==='./compile.cjs')return compiler;
   if(name==='node:child_process')return fake;
   if(name==='node:os')return {freemem:()=>8*2**30};
   if(name==='node:fs')return {...fs,statfsSync:()=>({bsize:1024,bavail:50000000})};
   if(name==='./dashboard.cjs')return ()=>{};
   return require(name);
  },process:fakeProcess,Buffer,Atomics:{wait(){}},console:{log(){},error(){}}};
  const prior=process.cwd();
  try{process.chdir(tmp);vm.runInNewContext(fs.readFileSync(path.join(__dirname,'run.cjs'),'utf8'),env,{timeout:15000})}finally{process.chdir(prior)}
  const out=JSON.parse(fs.readFileSync(path.join(tmp,'queue.json')));
  if(inject){assert(out.stage==='halted'&&out.completed.length===0&&trace.length>0&&trace.every(x=>x.startsWith('01:')),JSON.stringify(out))}
  else{assert.equal(out.stage,'complete',JSON.stringify(out));assert.deepEqual(out.completed,ids);assert.deepEqual(trace,ids.flatMap(id=>stages.map(s=>id+':'+s)))}
 }finally{fs.rmSync(tmp,{recursive:true,force:true})}
}
for(const problem of [false,'voices','audio','quiz','render','assembly','verify','short','hash'])dryRun(problem);
console.log('Queue simulation passed. One success path and eight failure paths. No media generated.');
