'use strict';
const fs=require('node:fs'),cp=require('node:child_process'),path=require('node:path'),os=require('node:os'),assert=require('node:assert/strict');
const {parse,sha}=require('./compile.cjs');
const order=Object.keys(require('./season.json')).sort();
const target=path.resolve(process.env.LOCALAPPDATA,'AI-Agents-365','Motion-Studio-v6.0','Season-01');
const base=path.dirname(target),src=__dirname;
function installed(p){return path.join(target,p)}
function checkDependencies(){
 if(process.platform!=='win32')throw Error('Use the configured Windows studio');
 if(Number(process.versions.node.split('.')[0])<20)throw Error('Node 20 or newer is required');
 for(let cmd of ['ffmpeg','ffprobe'])cp.execFileSync(cmd,['-version'],{stdio:'ignore',timeout:15000});
 cp.execFileSync('docker',['image','inspect','--format','{{.Id}}','sha256:30b342957d879e868024616c5b83e73f947e2c3ba8fef649966558dde0a5cc22'],{stdio:'ignore',timeout:25000});
 const models=path.resolve(process.env.LOCALAPPDATA,'Kubernetes-Motion-2027/youtube/state/voices');
 for(let [dir,voice] of [[models,'john'],[models,'norman'],[path.join(base,'voices'),'kristin'],[path.join(base,'voices'),'ljspeech']]){
  for(let ext of ['.onnx','.onnx.json'])fs.accessSync(path.join(dir,'en_US-'+voice+'-medium'+ext),fs.constants.R_OK);
 }
 require.resolve('@napi-rs/canvas',{paths:[base]});
}
function main(){
 checkDependencies();fs.mkdirSync(target,{recursive:true});
 if(fs.existsSync(installed('season.lock'))){
  const pid=JSON.parse(fs.readFileSync(installed('season.lock'))).pid;
  try{process.kill(pid,0);console.log('Queue already running under PID',pid);return}
  catch(e){if(e.code!=='ESRCH')throw e}
  if(cp.execFileSync('docker',['ps','--format','{{.Names}}'],{encoding:'utf8'}).includes('mag-v6-season-voices'))throw Error('The previous voice session is still active');
  const tasks=cp.execFileSync('tasklist.exe',['/FI','IMAGENAME eq ffmpeg.exe','/NH'],{encoding:'utf8'});
  if(/ffmpeg\.exe/i.test(tasks))throw Error('An encoder is running. Wait until it exits before resuming.');
  fs.renameSync(installed('season.lock'),installed('interrupted-'+Date.now()+'.json'));
 }
 if(fs.existsSync(installed('STOP-AFTER-STAGE')))throw Error('Paused. Remove STOP-AFTER-STAGE when ready.');
 // A restored ZIP may be run from any ordinary folder. Install only absent files and reject changes.
 if(src.toLowerCase()!==target.toLowerCase()){
  let list=['run.cjs','compile.cjs','dashboard.cjs','season.json','launch.cjs','Start-Season.cmd','README.md'];
  for(let sub of ['catalog','engine']){
   for(let p of fs.readdirSync(path.join(src,sub),{recursive:true}))if(fs.statSync(path.join(src,sub,p)).isFile())list.push(path.join(sub,p));
  }
  for(const f of list){
   let input=path.join(src,f),dst=installed(f);fs.mkdirSync(path.dirname(dst),{recursive:true});
   const norm=b=>b.toString('utf8').replace(/^\uFEFF/,'').replace(/\r/g,'').trimEnd();
   if(fs.existsSync(dst)){
    let a=fs.readFileSync(input),b=fs.readFileSync(dst);
    if(!a.equals(b)&&(/\.(mp4|mp3)$/i.test(f)||norm(a)!==norm(b)))throw Error('A different version already exists: '+f);
   }else fs.copyFileSync(input,dst,fs.constants.COPYFILE_EXCL);
  }
 }
 for(const id of order){
  let h=sha(JSON.stringify(parse(id)));
  let p=installed('catalog/'+id+'.ready');
  if(fs.existsSync(p))assert.equal(fs.readFileSync(p,'utf8').trim(),h);
  else fs.writeFileSync(p,h,{flag:'wx'})
 }
 fs.writeFileSync(installed('engine.ready'),'V6 season release 1\n');
 console.log('Launching the sequential worker in',target);
 let log=fs.openSync(installed('worker.log'),'a'),error=fs.openSync(installed('worker-err.log'),'a');
 const child=cp.spawn(process.execPath,['run.cjs'],{cwd:target,detached:true,windowsHide:true,stdio:['ignore',log,error]});
 child.unref();fs.closeSync(log);fs.closeSync(error);
 console.log('Worker PID',child.pid,'. Check Watch.html and queue.json for verified status.');
}
try{main()}catch(e){console.error(e.message);process.exitCode=1}
