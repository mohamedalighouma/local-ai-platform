'use strict';
// V6 plug-in entry point. Importing the module only resolves paths. It starts no jobs.
const fs = require('node:fs');
const path = require('node:path');
const os = require('node:os');
const child = require('node:child_process');
const root = __dirname;
const base = path.join(root, 'exports');
const win = process.platform === 'win32';
const venv = path.join(root, '.venv', win ? 'Scripts/python.exe' : 'bin/python');
const python = fs.existsSync(venv) ? venv : (win ? 'python' : 'python3');
const options = {windowsHide:true, cwd:root, encoding:'utf8'};

function assets(dir) {
  const d=path.resolve(dir);
  const qc=JSON.parse(fs.readFileSync(path.join(d,'QC.json'),'utf8'));
  if(qc.status!=='PASS') throw new Error('Unverified theme build');
  const media = (name) => {
    const f=path.join(d,'Signal-Flight'+name);
    if(!fs.existsSync(f)) throw new Error('Asset not available: '+f);
    return f;
  };
  return Object.freeze({duration:qc.duration_s, bpm:qc.bpm, dir:d,
    theme:media('-Theme.wav'), instrumental:media('-Instrumental.wav'),
    backing:media('-Backing.wav'), vocals:media('-Vocals.wav'),
    midi:media('.mid'), subtitles:media('.en.srt'),
    opening:qc.video ? media('-Opening.mp4') : null, cues:path.join(d,'cues.json')});
}

function latest(video=true) {
  const dirs=fs.existsSync(base) ? fs.readdirSync(base).filter(x=>!x.startsWith('.')).sort((a,b)=>fs.statSync(path.join(base,b)).mtimeMs-fs.statSync(path.join(base,a)).mtimeMs):[];
  for (const dir of dirs) {
    const d=path.join(base,dir);
    if (!fs.existsSync(path.join(d,'QC.json'))) continue;
    const a=assets(d);
    if(!video||a.opening)return a;
  }
  throw new Error('No matching passed local render yet.');
}
function checkLoad() {
  if(os.freemem()<3*1024**3)throw new Error('Free memory is low. No render was started.');
  if (win) {
    const busy=child.execFileSync('tasklist.exe',['/FO','CSV','/NH'],options);
    if(/^"(ffmpeg|blender|HandBrakeCLI)\.exe"/im.test(busy)) throw new Error('Another media render is active. No job started.');
  }
}
function main() {
  const [cmd,arg]=process.argv.slice(2);
  if(cmd==='latest')return console.log(JSON.stringify(latest(false),null,2));
  if(!['status','check','opening','audio','remix'].includes(cmd)) {
    console.log('node theme.cjs status | audio | opening | remix <picture.mp4> | check <folder> | latest');
    return;
  }
  const opts={...options,stdio:'inherit',env:{...process.env,PYTHONUTF8:'1',PYTHONDONTWRITEBYTECODE:'1',OPENBLAS_NUM_THREADS:'1',OMP_NUM_THREADS:'1'}};
  if(cmd==='status'){
    child.execFileSync(python,['-c','import numpy,scipy,pyworld,skia,mido; print("Python audio and graphics ready")'],opts);
    for(const n of ['ffmpeg','ffprobe']) console.log(child.execFileSync(n,['-version'],options).split('\n')[0]);
    try {console.log(latest(false))}catch(e){console.log(e.message)}
    return;
  }
  const args=['-u','build.py'];
  if (cmd==='audio')args.push('--audio-only');
  if (cmd==='check'||cmd==='remix'){
    if (!arg) throw new Error('Specify the input path');
    args.push(cmd==='check'?'--check':'--picture',path.resolve(arg));
  }
  checkLoad();
  const lock=path.join(root,'.active');
  const fd=fs.openSync(lock,'wx');
  try {
    fs.writeFileSync(fd,String(process.pid));
    try {os.setPriority(0,os.constants.priority.PRIORITY_BELOW_NORMAL);}catch{}
    child.execFileSync(python,args,opts);
  } finally {fs.closeSync(fd); fs.unlinkSync(lock);}
}
module.exports={assets,latest};
if (require.main===module) {
  try {main()} catch(err){ console.error(err.message); process.exitCode=1; }
}
