'use strict';
// Single-writer season queue. No rendering, voice work or episode staging crosses a failed gate.
const fs=require('node:fs'),path=require('node:path'),os=require('node:os'),cp=require('node:child_process'),crypto=require('node:crypto'),assert=require('node:assert/strict');
const {prepare,parse,sha}=require('./compile.cjs'),catalog=require('./season.json'),root=__dirname;
process.chdir(root);
const order=Object.keys(catalog).sort(),now=()=>new Date().toISOString();
const sleep=ms=>Atomics.wait(new Int32Array(new SharedArrayBuffer(4)),0,0,ms);
const file=(...s)=>path.join(root,...s);
const read=p=>JSON.parse(fs.readFileSync(p,'utf8').replace(/^\uFEFF/,''));
const atomic=(out,o)=>{fs.writeFileSync(out+'.new',JSON.stringify(o,null,2));fs.renameSync(out+'.new',out)};
const heartbeat='queue.json', lock='season.lock', ledger='history.jsonl';
const tag=crypto.randomUUID();let id=order[0],phase='start',dir=null;
const state={job:tag,pid:process.pid,started:now(),completed:[],order};
function update(stage,message=''){
 phase=stage;Object.assign(state,{id,stage,episode:catalog[id].episode,when:now(),message});
 atomic(heartbeat,state);
 try {require('./dashboard.cjs')(state)}catch(err){console.error('Dashboard write:',err.message)}
 fs.appendFileSync(ledger,JSON.stringify({job:tag,id,stage,at:state.when,message})+'\n');
 console.log(now(),id,stage,message);
}
function idle(){
 let first=true;
 while(true){
  if(fs.existsSync('STOP-AFTER-STAGE'))throw Error('Operator pause requested');
  let free=fs.statfsSync('.'),note='';
  if(free.bsize*free.bavail<16e9)note='Waiting for 16GB disk space';
  else if(os.freemem()<4.25*2**30)note='Waiting for free RAM';
  else{
   let busy=cp.execFileSync('docker',['ps','--format','{{.Names}}'],{encoding:'utf8',timeout:30000,windowsHide:true}).split(/\s+/).filter(x=>/^mag-(class\d-|kubernetes-youtube-(shorts|render|tutorial-retry)|v6-)/.test(x));
   if(busy.length)note='Waiting for other render tasks';
  }
  if(!note)return;
  if(first||state.message!==note)update('waiting',note);first=false;sleep(45000);
 }
}
function step(stage,script){
 idle(); update(stage);
 let fd=fs.openSync(path.join(dir,stage+'.log'),'a');
 try{
  let result=cp.spawnSync(process.execPath,[script],{cwd:dir,stdio:['ignore',fd,fd],windowsHide:true,env:{...process.env,OPENBLAS_NUM_THREADS:'1',OMP_NUM_THREADS:'1'}});
  if(result.error)throw result.error;
  if(result.status!==0)throw Error(stage+' exit '+result.status+' (inspect Module-'+id+'/'+stage+'.log)');
 }finally{fs.closeSync(fd)}
}
function verified(fileName){
 const proof=read(fileName);
 assert(proof.id===id&&proof.pass===true&&proof.duration===1800&&proof.quizCount===8&&proof.frames===21900&&proof.fullDecode===true&&proof.language==='eng','Bad verification record for '+id);
 for(const [f,v] of Object.entries(proof.files)){
  const p=path.join(dir,f);assert(fs.statSync(p).size===v.size,'Artifact changed '+p);
  const fd=fs.openSync(p,'r'),h=crypto.createHash('sha256'),b=Buffer.alloc(1048576);
  try{for(let n;(n=fs.readSync(fd,b))>0;)h.update(b.subarray(0,n))}finally{fs.closeSync(fd)}
  assert.equal(h.digest('hex'),v.sha256,'File changed '+p)
 }
 assert(proof.files['Module-'+id+'.mp4']&&proof.files['player.html']&&proof.files['episode.js']);
}
function until(f,description){
 if(fs.existsSync(f))return;
 update('ready for input',description);
 while(!fs.existsSync(f)){
  if(fs.existsSync('STOP-AFTER-STAGE'))throw Error('Operator pause requested');
  sleep(10000);
 }
}
function main(){
 let fd=fs.openSync(lock,'wx');fs.writeFileSync(fd,JSON.stringify({pid:process.pid,tag,when:now()}));fs.closeSync(fd);
 try{
  if(process.platform==='win32')os.setPriority(0,os.constants.priority.PRIORITY_BELOW_NORMAL);
  for(const key of order){
   id=key;dir=file('Module-'+id);
   let proof=path.join(dir,'QA-PASS.json');
   if(!fs.existsSync(proof)){
    until('catalog/'+id+'.ready','Waiting for approved input '+id);
    idle();update('prepare');
    assert.equal(fs.readFileSync('catalog/'+id+'.ready','utf8').trim(),sha(JSON.stringify(parse(id))),'Review hash failed');
    prepare(id);const exists=f=>fs.existsSync(path.join(dir,f));
    const chapters=Array.from({length:8},(_,i)=>i+1);
    if(!chapters.every(i=>exists('speech/'+i+'.opus')&&exists('speech/'+i+'.json')))step('voices','speak.cjs');
    step('timing','timeline.cjs');
    step('subtitles','text.cjs');
    if(!exists('frames/audio.done')||!exists('mix.m4a')){
     step('audio','mix.cjs');fs.writeFileSync(path.join(dir,'frames/audio.done'),now());
    }
    until('engine.ready','Awaiting animation & verification engine');
    prepare(id);
    step('bundle','bundle.cjs');step('quiz','quiz.cjs');
    if(!exists('frames/film.mp4'))step('render','film.cjs');
    if(!exists('frames/candidate.mp4')&&!exists('Module-'+id+'.mp4'))step('assembly','finish.cjs');
    step('verify','verify.cjs');
   }
   update('check files');verified(proof);
   state.completed.push(id);update('verified',state.completed.length+' of '+order.length+' verified');
   if(id!==order.at(-1))sleep(4000);
  }
  update('complete','14 verified English modules');
 }catch(e){let bad=phase;update('halted',bad+': '+e.message);console.error(e.stack);process.exitCode=1}
 finally{if(read(lock).tag===tag)fs.unlinkSync(lock)}
}
main();
