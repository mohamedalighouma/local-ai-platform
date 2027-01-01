'use strict';
// A single local comparison render. It reads two finished editions and refuses to replace either.
const fs=require('node:fs'),path=require('node:path'),os=require('node:os'),crypto=require('node:crypto'),cp=require('node:child_process'),assert=require('node:assert/strict');
const d=path.resolve(__dirname,'..'),old=path.resolve(d,'../Motion-Studio-v4.7/exports/01'),im='sha256:30b342957d879e868024616c5b83e73f947e2c3ba8fef649966558dde0a5cc22';
const docker=(...a)=>cp.execFileSync('docker',a,{encoding:'utf8',timeout:45000,windowsHide:true}).trim(),hash=p=>crypto.createHash('sha256').update(fs.readFileSync(p)).digest('hex');
process.chdir(d);
const free=()=>Number(fs.statfsSync(d,{bigint:true}).bavail*fs.statfsSync(d,{bigint:true}).bsize);
assert(free()>16e9 && os.freemem()>4*1024**3,'host pressure');
assert(!docker('ps','--format','{{.Names}}').split(/\s+/).some(n=>/^mag-(class\d-|kubernetes-youtube-(shorts|render|tutorial-retry))/.test(n)),'busy');
assert.equal(docker('exec','mag-kubernetes-ollama','ollama','ps').split(/\n/).length,1,'inference busy');
assert.equal(docker('image','inspect','--format','{{.Id}}','mag-kubernetes-youtube:2027'),im);
assert.equal(hash('review/compare50.py'),'6ef6f4f8cc00159f6ac1c3a52dc370caf2ecb7c7eb9e406e40e3b3fe7f749134');
const get=f=>JSON.parse(fs.readFileSync(f));
for(const [dir,episode] of [[old,'01'],['release','11']]){
 const receipt=get(path.join(dir,'media.json'));
 assert.equal(receipt.sha256,hash(path.join(dir,episode+'-EN-FR.mp4')));
 assert.equal(receipt.sha256,episode==='01'?'1af052d8a3ece318af5427880602e635d62957613acdf1fda4d2258fc858f00a':get('release/seal.json').files['11-EN-FR.mp4']);
}
const dir=path.join(d,'review','editions');
fs.mkdirSync(dir);
const name='Compare-V4.7-V5.0.mp4',pending='preview.mp4';
const command=['run','--name','mag-class5-compare','--rm','--pull=never','--network','none','--read-only','--memory=1500m','--cpus=3','--tmpfs','/tmp:rw,size=192m','-e','OPENBLAS_NUM_THREADS=1','-e','OMP_NUM_THREADS=1','-v',path.join(d,'review')+':/studio/review:ro','-v',path.join(d,'fonts')+':/studio/fonts:ro','-v',old+':/base:ro','-v',path.join(d,'release')+':/new:ro','-v',dir+':/result','-w','/result','--entrypoint','python',im,'-u','-B','/studio/review/compare50.py','/base','/new','/result/'+pending];
const fd=fs.openSync(path.join(dir,'compare.log'),'wx'),started=new Date();
const result=cp.spawnSync('docker',command,{windowsHide:true,stdio:['ignore',fd,fd]});fs.closeSync(fd);
assert.equal(result.status,0);
fs.renameSync(path.join(dir,pending),path.join(d,name));
const rec={file:name,sha256:hash(name),bytes:fs.statSync(name).size,seconds:(Date.now()-started)/1000};
fs.writeFileSync(path.join(dir,'compare.json'),JSON.stringify(rec,null,2),{flag:'wx'});
console.log(rec);
