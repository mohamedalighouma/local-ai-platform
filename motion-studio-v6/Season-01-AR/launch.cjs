const fs=require('node:fs'),cp=require('node:child_process'),path=require('node:path'),assert=require('node:assert/strict');
const {preflight}=require('./queue.cjs');
process.chdir(__dirname);
function launch(){
 assert.equal(process.platform,'win32');
 assert.equal(path.resolve(__dirname).toLowerCase(),path.resolve(process.env.LOCALAPPDATA,'AI-Agents-365','Motion-Studio-v6.0','Season-01-AR').toLowerCase());
 if(fs.existsSync('arabic.lock')){
  const pid=JSON.parse(fs.readFileSync('arabic.lock')).pid;
  try{process.kill(pid,0);console.log('Arabic worker already active under PID',pid);return}
  catch(e){if(e.code!=='ESRCH')throw e}
  if(cp.execFileSync('docker',['ps','--format','{{.Names}}'],{encoding:'utf8'}).includes('mag-v6-ar-voices'))throw Error('Voice job still active');
  if(/ffmpeg\.exe/i.test(cp.execFileSync('tasklist.exe',['/FI','IMAGENAME eq ffmpeg.exe','/NH'],{encoding:'utf8'})))throw Error('An encoder is working. Wait for it to finish.');
  fs.renameSync('arabic.lock','interrupted-'+Date.now()+'.json');
 }
 if(fs.existsSync('STOP-AFTER-STAGE'))throw Error('Paused via STOP-AFTER-STAGE');
 preflight();fs.accessSync('../Season-01/queue.json');
 if(fs.existsSync('queue.json')&&JSON.parse(fs.readFileSync('queue.json')).stage==='complete'){console.log('Already complete.');return}
 let out=fs.openSync('worker.log','a'),err=fs.openSync('worker-err.log','a');
 const p=cp.spawn(process.execPath,['queue.cjs'],{detached:true,cwd:__dirname,windowsHide:true,stdio:['ignore',out,err]});
 p.unref();fs.closeSync(out);fs.closeSync(err);
 console.log('Arabic controller',p.pid,' · Watch.html')
}
launch()
