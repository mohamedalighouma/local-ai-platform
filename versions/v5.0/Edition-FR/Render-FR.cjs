/* Run from the Motion Studio V5.0 edition folder, with the original source mounted read-only. */
const path=require('node:path'),fs=require('node:fs'),cp=require('node:child_process'),assert=require('node:assert/strict'),os=require('node:os');
const src=__dirname, base=path.resolve(src,'..'),result=path.join(src,'output');
const inspect=(...args)=>cp.execFileSync('docker',args,{encoding:'utf8',windowsHide:true,timeout:30000}).trim();
const img=inspect('image','inspect','--format','{{.Id}}','mag-kubernetes-youtube:2027');
assert.equal(img,'sha256:30b342957d879e868024616c5b83e73f947e2c3ba8fef649966558dde0a5cc22');
assert(!inspect('ps','--format','{{.Names}}').split(/\s+/).some(n=>/^mag-(class\d-|kubernetes-youtube-(shorts|render|tutorial-retry))/.test(n)),'Another rendering job is active');
assert(os.freemem()>4*1024**3&&fs.statfsSync(src).bavail*fs.statfsSync(src).bsize>16e9,'Resources busy');
fs.mkdirSync(result,{recursive:true});
for(const f of ['fonts','lab','art','snippets.py'])if(!fs.existsSync(path.join(src,f)))fs.cpSync(path.join(base,f),path.join(src,f),{recursive:true,errorOnExist:true,force:false});
let log=fs.openSync(path.join(result,'build-'+Date.now()+'.log'),'wx');
const args=['run','--name','mag-class5-french','--rm','--pull=never','--network','none','--read-only','--memory=1900m','--cpus=3','--tmpfs','/tmp:rw,size=192m','-e','OPENBLAS_NUM_THREADS=1','-e','OMP_NUM_THREADS=1','-e','EPISODE_ROOT=/episode','-v',base+':/episode:ro','-v',src+':/edition:ro','-v',result+':/output','-w','/edition','--entrypoint','python',img,'-u','-B','offline.py','/output','/episode/release/11-EN-FR.mp4'];
const res=cp.spawnSync('docker',args,{stdio:['ignore',log,log],windowsHide:true});
fs.closeSync(log);assert.equal(res.status,0);console.log(fs.readFileSync(path.join(result,'verified-fr.json'),'utf8'));
