'use strict';
const fs=require('node:fs'),path=require('node:path'),os=require('node:os'),cp=require('node:child_process'),assert=require('node:assert/strict'),crypto=require('node:crypto');
const {compile,prepare,catalog,order,digest}=require('./compile.cjs'),{hash,ready,checkFile,specialOK,eng}=require('./gate.cjs');
const panel=require('./panel.cjs');
const root=__dirname,src=path.resolve(root,'../Season-01'),special=path.resolve(root,'../Learning-Specials');
const sleep=ms=>Atomics.wait(new Int32Array(new SharedArrayBuffer(4)),0,0,ms),now=()=>new Date().toISOString();
const json=f=>JSON.parse(fs.readFileSync(f,'utf8').replace(/^\uFEFF/,''));
const file=(...s)=>path.join(root,...s);
const lock=file('arabic.lock'),stop=file('STOP-AFTER-STAGE');
const tag=crypto.randomUUID(),job={job:tag,pid:process.pid,started:now(),completed:[],order,locale:'ar',id:null,stage:'start'};
const english=()=>json(path.join(src,'queue.json'));
const released=()=>ready(english(),fs.existsSync(path.join(src,'season.lock')));
const stopCheck=()=>{if(fs.existsSync(stop))throw Error('Operator pause requested')};
let dir=null;
function put(name,data){
 const p=file(name);fs.writeFileSync(p+'.new',data);fs.renameSync(p+'.new',p)
}
function update(stage,message=''){
 Object.assign(job,{stage,message,when:now()});
 put('queue.json',JSON.stringify(job,null,2));put('Watch.html',panel(job));
 fs.appendFileSync(file('history.jsonl'),JSON.stringify(job)+'\n');
 console.log(now(),job.id,stage,message)
}
function preflight(){
 assert.deepEqual(order,Array.from({length:15},(_,i)=>String(i+1).padStart(2,'0')));
 assert.equal(eng.length,14);
 const approved=json(file('approved.json'));
 for(const id of order)assert.equal(digest(JSON.stringify(compile(id))),approved[id],'Script changed '+id);
 for(const [f,d] of Object.entries(approved.files))assert.equal(hash(file(f)),d,'Resource changed '+f);
}
function idle(){
 for(;;){
  stopCheck();
  assert(released(),'English queue is no longer marked complete');
  let why='',stat=fs.statfsSync(root);
  if(stat.bsize*stat.bavail<16e9)why='Waiting for 16 GB free disk';
  else if(os.freemem()<4.25*2**30)why='Waiting for memory';
  else{
   let containers;
   try{containers=cp.execFileSync('docker',['ps','--format','{{.Names}}'],{encoding:'utf8',timeout:30000,windowsHide:true,stdio:['ignore','pipe','pipe']})}
   catch(e){why='Waiting for Docker Desktop'}
   if(containers?.split(/\s+/).some(x=>/^mag-(class\d-|kubernetes-youtube-(shorts|render|tutorial-retry)|v6-)/.test(x)))why='Waiting for other render tasks';
  }
  if(!why)return;
  if(job.message!==why)update('waiting',why);sleep(60000)
 }
}
function step(stage,script){
 idle();update(stage);
 const log=fs.openSync(path.join(dir,stage+'.log'),'a');
 try{
  const result=cp.spawnSync(process.execPath,[script],{cwd:dir,stdio:['ignore',log,log],windowsHide:true,env:{...process.env,OPENBLAS_NUM_THREADS:'1',OMP_NUM_THREADS:'1'}});
  if(result.error)throw result.error;
  if(result.status!==0)throw Error('Check Module-'+job.id+'/'+stage+'.log');
 }finally{fs.closeSync(log)}
}
function watch(){
 while(!released()){
  stopCheck();
  const en=english(),message='English '+en.completed.length+'/14 + separate Module 03 · '+en.id+' · '+en.stage;
  if(job.message!==message)update('awaiting',message);sleep(45000)
 }
}
function activePower(){
 if(process.platform!=='win32')return;
 const script='$RenderPID='+process.pid+'; '+fs.readFileSync('awake.ps1','utf8');
 const child=cp.spawn('powershell.exe',['-NoProfile','-NonInteractive','-Command',script],{cwd:root,windowsHide:true,stdio:['ignore',1,2]});
 child.on('error',e=>console.error('AC activity notice:',e.message));child.unref();
}
function main(){
 process.chdir(root);
 if(process.platform!=='win32')throw Error('Windows is required for production');
 const fd=fs.openSync(lock,'wx');fs.writeFileSync(fd,JSON.stringify({pid:process.pid,tag,when:now()}));fs.closeSync(fd);
 try{
  os.setPriority(0,os.constants.priority.PRIORITY_BELOW_NORMAL);
  preflight();watch();stopCheck();update('integrity','Checking all English release files');
  activePower();
  specialOK(special);
  for(const id of eng){stopCheck();checkFile(src,id,'eng')}
  idle();update('models','Checking local Arabic voices');
  require('./models.cjs')(root);
  for(const id of order){
   job.id=id;dir=file('Module-'+id);
   if(!fs.existsSync(path.join(dir,'QA-PASS.json'))){
    idle();update('prepare');prepare(id,root);
    const exists=f=>fs.existsSync(path.join(dir,f));
    if(!Array.from({length:8},(_,i)=>i+1).every(i=>exists('speech/'+i+'.json')&&exists('speech/'+i+'.opus')))step('voices','speak.cjs');
    step('timing','timeline.cjs');step('subtitles','text.cjs');
    if(!exists('frames/audio.done')||!exists('mix.m4a')){
     step('audio','mix.cjs');fs.writeFileSync(path.join(dir,'frames/audio.done'),now())
    }
    step('bundle','bundle.cjs');step('quiz','quiz.cjs');
    if(!exists('frames/film.mp4'))step('render','film.cjs');
    if(!exists('frames/candidate.mp4')&&!exists('Module-'+id+'-AR.mp4'))step('assembly','finish.cjs');
    step('verify','verify.cjs')
   }
   update('check');checkFile(root,id,'ara');job.completed.push(id);update('verified',job.completed.length+'/15');
   if(job.completed.length<15)sleep(4000)
  }
  update('complete','15/15 Arabic · 30:00 each')
 }catch(e){let stage=job.stage;update('halted',stage+' · '+e.message);console.error(e.stack);process.exitCode=1}
 finally{if(json(lock).tag===tag)fs.unlinkSync(lock)}
}
if(require.main===module)main();
module.exports={watch,preflight,main};
