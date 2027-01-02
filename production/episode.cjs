'use strict';
const fs = require('node:fs');
const path = require('node:path');
const crypto = require('node:crypto');
const {execFileSync} = require('node:child_process');
const {Readable} = require('node:stream');
const {pipeline} = require('node:stream/promises');
const sound = require('./assets.json');
const pictures = require('./pictures.json');
const root = path.dirname(__dirname);
const [version,mode='assemble'] = process.argv.slice(2);
const versions = Object.keys(sound).filter(k=>k!=='opening');
if(!versions.includes(version) || !['assemble','source','draft','fetch'].includes(mode) || process.argv.length>4) {
  console.error('Usage: node production/episode.cjs '+versions.join('|')+' [assemble|source|draft|fetch]');
  process.exit(2);
}
const season = version.startsWith('v6.');
const fps = mode==='draft'?1:12;
const cache = path.join(root,'.cache','episode');
const output = path.join(root,'renders');
fs.mkdirSync(cache,{recursive:true});
fs.mkdirSync(output,{recursive:true});
function run(bin,args) {
  execFileSync(bin,args,{cwd:root,stdio:'inherit'});
}
function ff(...args) {
  run('ffmpeg',['-hide_banner','-nostdin','-v','error','-n',...args]);
}
function probe(file) {
  return JSON.parse(execFileSync('ffprobe',['-v','error','-show_streams','-of','json',file])).streams;
}
async function digest(file) {
  const h=crypto.createHash('sha256');
  for await (const chunk of fs.createReadStream(file)) h.update(chunk);
  return h.digest('hex');
}
async function get(asset,tag='episode-inputs-1') {
  if(!asset) throw Error('This checkout lacks a picture entry. Update the checkout or select source.');
  const file=path.join(cache,asset.file);
  const valid=async f=>fs.statSync(f).size===asset.size && await digest(f)===asset.sha256;
  if(fs.existsSync(file)) {
    if(!await valid(file)) throw Error('Corrupt cache. Move aside only '+file+' and retry.');
    return file;
  }
  const url='https://github.com/mohamedalighouma/local-ai-platform/releases/download/'+tag+'/'+asset.file;
  for(let n=1;n<=3;n++) {
    const tmp=file+'.'+crypto.randomUUID()+'.part';
    try {
      console.log('Downloading',asset.file,asset.size,'bytes, attempt',n);
      const response=await fetch(url,{signal:AbortSignal.timeout(1800000)});
      if(!response.ok) throw Error('HTTP '+response.status+' for '+url);
      await pipeline(Readable.fromWeb(response.body),fs.createWriteStream(tmp,{flags:'wx'}));
      if(!await valid(tmp)) throw Error('Integrity check failed for '+asset.file);
      fs.renameSync(tmp,file);
      return file;
    } catch(e) {
      fs.rmSync(tmp,{force:true});
      if(n===3)throw e;
      await new Promise(resolve=>setTimeout(resolve,n*2000));
    }
  }
}
function dockerPaint(dir) {
  run('docker',['build','-t','lap-episode:1','-f','production/Dockerfile','tests']);
  const mounts=['versions','production'].flatMap(x=>['-v',path.join(root,x)+':/app/'+x+':ro']);
  const user=process.getuid?['--user',process.getuid()+':'+process.getgid()]:[];
  run('docker',['run','--rm','--network','none','--read-only','--cap-drop','ALL','--security-opt',
    'no-new-privileges','--cpus','3','--memory','2g','--tmpfs','/tmp:rw,size=128m',...user,...mounts,
    '-v',dir+':/result','-w','/app/versions/'+version,'lap-episode:1',version,String(fps)]);
}
async function drawSeason(dir,picture) {
  const intro=await get(sound.opening);
  const studio=path.join(root,'motion-studio-v6');
  if(!fs.existsSync(path.join(studio,'node_modules','@napi-rs','canvas'))) {
    if(fs.existsSync(path.join(studio,'node_modules'))) throw Error('Incomplete Canvas installation. Run npm ci in a fresh checkout.');
    run(process.platform==='win32'?'cmd.exe':'npm',process.platform==='win32'?
      ['/d','/c','npm.cmd ci --prefix motion-studio-v6 --no-audit --no-fund']:
      ['ci','--prefix','motion-studio-v6','--no-audit','--no-fund']);
  }
  run(process.execPath,['production/season.cjs',version,dir,mode]);
  const filter='[0:v]trim=duration=25,setpts=PTS-STARTPTS,fps='+fps+',scale=1920:1080,setsar=1,format=yuv420p[a];'+
    '[1:v]setpts=PTS-STARTPTS,setsar=1,format=yuv420p[b];[a][b]concat=n=2:v=1:a=0[v]';
  ff('-i',intro,'-i',path.join(dir,'body.mp4'),'-filter_complex_threads','2','-filter_complex',filter,
    '-map','[v]','-r',String(fps),'-c:v','libx264','-threads','3','-preset','veryfast','-crf','18',picture);
}
function payload(file,selector) {
  return execFileSync('ffmpeg',['-v','error','-nostdin','-i',file,'-map',selector,'-c','copy',
    '-f','streamhash','-hash','sha256','-'],{encoding:'utf8'}).trim().split(/\r?\n/).filter(s=>!s.startsWith('#')).join('\n');
}
async function main() {
  const original=await get(sound[version]);
  let picture;
  if(mode==='assemble'||mode==='fetch') picture=await get(pictures[version],'episode-pictures-1');
  if(mode==='fetch') return;
  const dir=fs.mkdtempSync(path.join(output,version+'-'+mode+'-'));
  console.log('Workspace',dir);
  if(!picture) {
    picture=path.join(dir,'picture.mp4');
    if(season) await drawSeason(dir,picture);
    else dockerPaint(dir);
  }
  const languages=season?[version.endsWith('-ar')?'ara':'eng']:['eng','fra'];
  const tags=languages.flatMap((l,i)=>['-metadata:s:a:'+i,'language='+l,'-metadata:s:s:'+i,'language='+l]);
  const tmp=path.join(dir,'pending.mp4');
  ff('-i',picture,'-i',original,'-map','0:v:0','-map','1:a','-map','1:s','-map_metadata','-1',
    '-map_chapters','-1','-c','copy',...tags,'-disposition:a:0','default','-movflags','+faststart',tmp);
  const streams=probe(tmp);
  const tracks=k=>streams.filter(s=>s.codec_type===k);
  const [v]=tracks('video');
  if(!v||v.codec_name!=='h264'||v.width!==1920||v.height!==1080||+v.duration!==1800||
     (mode!=='assemble' && +v.nb_frames!==1800*fps)) throw Error('Picture duration, frame count or format failed');
  for(const kind of ['audio','subtitle']) {
    const items=tracks(kind);
    if(items.length!==languages.length || items.some((s,i)=>s.tags.language!==languages[i]||
      (kind==='audio'?(s.codec_name!=='aac'||Math.abs(+s.duration-1800)>0.05):s.codec_name!=='mov_text')))
      throw Error('Unexpected '+kind+' tracks');
  }
  if(payload(picture,'0:v')!==payload(tmp,'0:v')) throw Error('Picture packets changed');
  const voiceHash=payload(original,'0:a');
  if(!voiceHash || voiceHash!==payload(tmp,'0:a')) throw Error('Audio packets changed');
  const final=path.join(dir,version+'-30min.mp4');
  const report={version,mode,seconds:1800,frames:+v.nb_frames,languages,voiceHash,sha256:await digest(tmp)};
  fs.writeFileSync(path.join(dir,'verification.json'),JSON.stringify(report,null,2)+'\n');
  fs.renameSync(tmp,final);
  console.log('PASS',version,mode,report.seconds+'s',report.frames+' frames',languages.join('+'),report.sha256);
  console.log(final);
}
main().catch(e=>{console.error(e.message);process.exitCode=1;});
