const fs=require('fs'),os=require('os'),path=require('path'),cp=require('child_process');
process.chdir(__dirname);
const list=()=>cp.execFileSync('docker',['ps','--format','{{.Names}}'],{encoding:'utf8'}).split(/\s+/);
if (os.freemem()<4*1024**3||fs.statfsSync('.').bavail*fs.statfsSync('.').bsize<16e9||list().some(x=>/^mag-(class\d-|kubernetes-youtube-(shorts|render|tutorial-retry)|v6-)/.test(x)))throw Error('Host busy');
fs.mkdirSync('speech',{recursive:true})
const voices=path.join(process.env.LOCALAPPDATA,'Kubernetes-Motion-2027/youtube/state/voices');
const img='sha256:30b342957d879e868024616c5b83e73f947e2c3ba8fef649966558dde0a5cc22';
cp.execFileSync('docker',['run','--name','mag-v6-season-voices','--pull=never','--rm','--network','none','--read-only','--memory=1800m','--cpus=3','--tmpfs','/tmp:rw,size=128m','-e','OPENBLAS_NUM_THREADS=1','-e','OMP_NUM_THREADS=1','-v',__dirname+':/academy:ro','-v',path.resolve('speech')+':/out','-v',voices+':/existing:ro','-v',path.resolve('../../voices')+':/extra:ro','-w','/academy','--entrypoint','python',img,'-u','-B','speech.py'],{stdio:'inherit',windowsHide:true})
