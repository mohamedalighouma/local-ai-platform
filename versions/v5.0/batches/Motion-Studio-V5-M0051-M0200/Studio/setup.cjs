const fs=require('fs'),p=require('path'),cp=require('child_process'),crypto=require('crypto'),assert=require('assert')
const base=p.resolve(__dirname,'..'),v=p.resolve(base,'../../Motion-Studio-v5.0'),image='sha256:30b342957d879e868024616c5b83e73f947e2c3ba8fef649966558dde0a5cc22'
for(const k of ['Build','Output/YouTube','Output/Reels-TikTok','Output/Captions','QA'])fs.mkdirSync(p.join(base,k),{recursive:true})
fs.mkdirSync(p.join(base,'Build/Typeface'),{recursive:true})
for(let n of fs.readdirSync(p.join(v,'fonts')).filter(s=>s.endsWith('.ttf')))fs.copyFileSync(p.join(v,'fonts',n),p.join(base,'Build/Typeface',n))
let fd=fs.openSync(p.join(base,'QA/prepare.log'),'a')
let args=['run','--name','motion-v5-mini-051-200-visuals','--rm','--pull=never','--network','none','--read-only','--memory=1900m','--cpus=2','--tmpfs','/tmp:rw,size=192m','-e','OPENBLAS_NUM_THREADS=1','-e','OMP_NUM_THREADS=1','-e','PYTHONPATH=/studio','-v',v+':/studio:ro','-v',__dirname+':/code:ro','-v',p.join(base,'Audio')+':/audio:ro','-v',p.join(base,'Build')+':/build','-w','/build','--entrypoint','python',image,'-u','-B','-c',"import sys,runpy;sys.path.insert(0,'/code');import plates;from pathlib import Path;[plates.design(Path('/build'),k,v) for k in ['case','ai','test'] for v in [0,1]];runpy.run_path('/code/animate.py',run_name='__main__')"]
let res=cp.spawnSync('docker',args,{windowsHide:true,stdio:['ignore',fd,fd]});fs.closeSync(fd)
if(res.status!==0)throw new Error('See QA/prepare.log')
