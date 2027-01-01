'use strict';
// Regression tests for the actual default route. Temporary inputs are a four-second
// extract of the existing cold open. Never touch episode delivery paths.
const fs=require('node:fs'),path=require('node:path'),assert=require('node:assert/strict'),cp=require('node:child_process');
process.chdir(__dirname);
const {resolve,hash,parseSRT,toSRT}=require('./episode.cjs');
const story=resolve();
assert.deepEqual([story.first,story.after,story.last,story.delta,story.shift,story.duration],[507,579,646,528,22,322]);
assert.equal(story.lines.length,63);
assert.equal(story.captions.length,79);
assert.equal(story.shifted[3].end,16.66);
assert.equal(story.shifted[4].t,49.4);
assert.equal(story.shifted.at(-1).t,316.1);
assert.deepEqual(parseSRT(toSRT(story.captions)),story.captions);
const scratch=fs.mkdtempSync(path.resolve('work','sample-'));
const stem=path.join(scratch,'E02-'+path.basename(scratch));
const sample=stem+'.mp4';
const opt={stdio:'inherit',windowsHide:true};
function run(task,file){cp.execFileSync(process.execPath,['pipeline.cjs',task,file],opt)}
let dest,watch,work;
try{
  cp.execFileSync('ffmpeg',['-v','error','-n','-threads','1','-i',story.base,'-t','4','-map','0:v:0','-map','0:a:0','-c:v','libx264','-preset','veryfast','-threads','2','-crf','17','-c:a','aac',sample],opt);
  fs.writeFileSync(stem+'.en.srt',toSRT(story.orig.slice(0,1)));
  fs.writeFileSync(stem+'.cues.json',JSON.stringify(story.lines.slice(0,1)));
  fs.writeFileSync(stem+'.episode.json',JSON.stringify({number:'02',title:'Test flight',titleSlot:{start:10,end:85},confirmSilentTitle:true}));
  assert.throws(()=>resolve(sample),/Dialogue in the title area/);
  fs.unlinkSync(stem+'.episode.json');
  const spec=resolve(sample);
  assert.equal(spec.first,0);
  assert.equal(spec.shift,25);
  assert.equal(spec.shifted[0].t,26.1);
  assert.equal(spec.duration,29);
  dest=spec.dest;
  work=path.resolve('work',spec.name);
  watch=path.resolve('Watch-'+spec.name+'.html');
  for(const p of [dest,work,watch])assert(!fs.existsSync(p));
  run('episode',sample);
  const out=path.join(dest,spec.name+'.mp4');
  const qa=JSON.parse(fs.readFileSync(path.join(dest,'QA.json')));
  assert.equal(qa.videoFrames,696);assert.equal(qa.linesVerified,1);
  assert.equal(qa.captionCount,8);assert(qa.pass);
  assert.throws(()=>resolve(out),/Opening already present/);
  const sum=hash(out),stamp=fs.statSync(out).mtimeMs;
  run('episode',sample);
  assert.equal(hash(out),sum);
  assert.equal(fs.statSync(out).mtimeMs,stamp);
  console.log('PASS | pilot timing, future episode, overlap refusal and repeat protection');
}finally{
  const key=path.basename(scratch);
  for(const p of [scratch,dest,work,watch])if(p&&path.basename(p).includes(key))fs.rmSync(p,{force:true,recursive:true});
}
