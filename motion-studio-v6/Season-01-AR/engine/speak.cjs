'use strict';
const cp=require('node:child_process'),path=require('node:path');
const image='sha256:30b342957d879e868024616c5b83e73f947e2c3ba8fef649966558dde0a5cc22';
cp.execFileSync('docker',['run','--rm','--name','mag-v6-ar-voices','--pull=never','--network','none','--read-only','--memory=3400m','--cpus=3','--tmpfs','/tmp:rw,size=128m','-e','OPENBLAS_NUM_THREADS=1','-e','OMP_NUM_THREADS=1','-v',__dirname+':/academy:ro','-v',path.resolve(__dirname,'speech')+':/out','-v',path.resolve(__dirname,'../models')+':/models:ro','-w','/academy','--entrypoint','python',image,'-u','-B','arabic.py'],{stdio:'inherit',windowsHide:true});
