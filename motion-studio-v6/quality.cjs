'use strict';
const fs=require('node:fs'),cp=require('node:child_process'),crypto=require('node:crypto'),assert=require('node:assert/strict');
const {shots}=require('./director.cjs'),lines=require('./audio/cues.json'),mouth=require('./work/lips.json');
const film=process.argv[2]||'work/pilot.mp4',results=process.argv[3]||'work/QA.json';
function checkTimeline(){
 assert.equal(shots[0].t,0);assert.equal(shots.at(-1).end,300);
 assert.equal(mouth.length,7200);
 const order='alert heat pop event logs bad letter diff lock patch test pass review approve sync roll ready monitor zero'.split(' ');
 let prior=-1;
 for(let k of order){const ix=shots.findIndex(x=>x.key===k);assert(ix>prior,k);prior=ix}
 const outside=[];
 for(let [i,q] of lines.entries()){
  assert(q.end>q.t&&q.end<(lines[i+1]?.t??300));
  const shot=shots.find(s=>s.t<=q.t&&q.t<s.end);
  assert(q.end<=shot.end,'dialogue crosses cut');
  if(!shot.actors.some(x=>x.id===q.id))outside.push(shot.key);
  let mm=mouth.slice(Math.ceil(q.t*24),Math.floor(q.end*24)).map(x=>x[0]);
  assert(Math.max(...mm)>25 && new Set(mm).size>=4,'empty speech or static lip envelope '+i)
 }
 assert.deepEqual(outside,['hazard','flight','danger']);
 return {shots:shots.length,lines:lines.length,offCamera:outside,onCamera:lines.length-outside.length,actors:[...new Set(lines.map(q=>q.id))],narrativeOrder:order}
}
function verify(){
 const timeline=checkTimeline();
 const meta=JSON.parse(cp.execFileSync('ffprobe',['-v','error','-show_format','-show_streams','-of','json',film]));
 const [v,a,s]=meta.streams;
 assert.equal(meta.streams.length,3);
 assert.deepEqual([v.codec_name,v.width,v.height,v.pix_fmt,v.avg_frame_rate,+v.nb_frames],['h264',1920,1080,'yuv420p','24/1',7200]);
 assert.deepEqual([a.codec_name,+a.sample_rate,a.channels,a.tags.language],['aac',48000,2,'eng']);
 assert.deepEqual([s.codec_name,s.tags.language,s.disposition.default],['mov_text','eng',1]);
 for(let z of [meta.format,v,a])assert(Math.abs(+z.duration-300)<.045,'duration '+z.duration);
 const sub=cp.execFileSync('ffmpeg',['-v','error','-i',film,'-map','0:s:0','-f','srt','-'],{encoding:'utf8'});
 const words=x=>x.replace(/\r/g,'').trim().split(/\n\n+/).map(q=>q.split('\n').slice(2).join(' '));
 const original=fs.readFileSync('work/E01.en.srt','utf8');
 assert.deepEqual(words(sub),words(original));
 let cc=words(sub);assert.equal(cc.length,72);
 for(let q of lines)assert(cc.includes(q.id+': '+q.text.replace('Git Ops','GitOps')),q.text);
 const times=x=>[...x.matchAll(/(\d\d):(\d\d):(\d\d),(\d{3})/g)].map(g=>+g[1]*3600+g[2]*60+(+g[3])+g[4]*.001);
 const stamps=times(sub),ref=times(original);assert.equal(stamps.length,144);
 stamps.forEach((v,i)=>{assert(v>=0&&v<=300&&(!i||v>stamps[i-1]));assert(Math.abs(ref[i]-v)<.021,'subtitle timing')});
 const r=cp.spawnSync('ffmpeg',['-nostdin','-hide_banner','-nostats','-xerror','-threads','2','-i',film,'-filter_threads','1','-map','0:v','-map','0:a','-vf','scale=320:180,blackdetect=d=0.6:pix_th=0.09,freezedetect=n=-53dB:d=1.5','-af','ebur128=peak=true:framelog=verbose','-f','null','-'],{encoding:'utf8',maxBuffer:8000000});
 const log=r.stderr;
 if(r.status!==0)throw Error(log.slice(-1200));
 const val=pattern=>Number(log.match(pattern)?.[1]);
 const LUFS=val(/I:\s*(-?[\d.]+) LUFS/),peak=val(/Peak:\s*(-?[\d.]+) dBFS/),frames=val(/frame=\s*(\d+)/);
 const flags=log.split(/\r?\n/).filter(q=>q.includes('black_start:')||q.includes('freeze_start:'));
 assert.equal(frames,7200);assert.deepEqual(flags,[]);assert(LUFS>=-24&&LUFS<=-12&&peak<0,'mix '+LUFS+' peak '+peak);
 let dir=fs.existsSync('work/render.log')?'work/render.log':'render.log';
 const seconds=fs.existsSync(dir)?Number(fs.readFileSync(dir,'utf8').match(/Done pilot 7200 ([.\d]+)/)?.[1]):null;
 const details={pass:true,platform:process.platform,secondsRendered:seconds,video:[v.codec_name,v.width,v.height,'24 fps',frames+' decoded frames'],duration:+meta.format.duration,audio:[a.codec_name,+a.sample_rate,'stereo',a.tags.language],LUFS,truePeakDBTP:peak,captionCount:cc.length,captionTextMatches:true,flags,...timeline,size:+meta.format.size,sha256:crypto.createHash('sha256').update(fs.readFileSync(film)).digest('hex')};
 fs.writeFileSync(results,JSON.stringify(details,null,2));console.log(JSON.stringify(details));
}
if(require.main===module)verify();
module.exports={checkTimeline};
