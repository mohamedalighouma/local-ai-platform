'use strict';
const fs = require('node:fs'), path = require('node:path'), os = require('node:os');
const {execFileSync} = require('node:child_process');
const versions = ['v3','v4','v4.3','v4.5.1','v4.6','v4.7','v5.0','v6.0'];
const [version='v3', seconds='15'] = process.argv.slice(2);
if (!versions.includes(version) || !/^([1-9]|1[0-5])$/.test(seconds)) throw Error('Use '+versions.join(', ')+' and 1 to 15 seconds');
const root = path.dirname(__dirname);
const job = fs.mkdtempSync(path.join(os.tmpdir(),'lap-'+version+'-'));
const frames = path.join(job,'frames'), movie = path.join(job,version+'.mp4');
fs.mkdirSync(frames);
console.log('Workspace',job);
function run(cmd,args,cwd=root) {
  execFileSync(cmd,args,{cwd,stdio:'inherit'});
}
const count = String(12*Number(seconds));
if (version==='v6.0') {
  process.env.NODE_PATH = path.join(root,'motion-studio-v6','node_modules');
  run(process.execPath,[path.join(__dirname,'frames.cjs'),frames,count],path.join(root,'motion-studio-v6'));
} else {
  run('docker',['run','--rm','--network','none','--read-only','--cap-drop','ALL',
    '--tmpfs','/tmp:rw,size=128m','--memory','1g','--cpus','1',
    '-v',path.join(root,'versions',version)+':/engine:ro','-v',frames+':/frames',
    '-v',path.join(__dirname,'frames.py')+':/frames.py:ro','-w','/engine',
    '--entrypoint','python','lap-history-tests','/frames.py',version,count]);
}
run('ffmpeg',['-v','error','-nostdin','-n','-framerate','12','-i',path.join(frames,'%04d.jpg'),
  '-vf','scale=1280:720','-c:v','libx264','-threads','2','-pix_fmt','yuv420p','-movflags','+faststart',movie]);
const [s] = JSON.parse(execFileSync('ffprobe',['-v','error','-count_frames','-select_streams','v:0',
  '-show_entries','stream=codec_name,width,height,nb_read_frames,duration','-of','json',movie])).streams;
if (s.nb_read_frames!==count || s.codec_name!=='h264' || s.width!==1280 || s.height!==720 ||
    Number(s.duration)!==Number(seconds)) throw Error('Video verification failed');
fs.rmSync(frames,{recursive:true});
console.log(movie);
