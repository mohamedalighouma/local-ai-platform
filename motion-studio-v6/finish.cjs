'use strict';
// Reviews every frame and every spoken line before making a new cut the default.
const fs=require('node:fs'),path=require('node:path'),cp=require('node:child_process'),assert=require('node:assert/strict');
const {prepare}=require('./prepare-opening.cjs');
const {check}=require('./episode-qc.cjs');
const {resolve,hash,probe,toSRT}=require('./episode.cjs');
const {player}=require('./episode-player.cjs');
const os=require('node:os');
const json=p=>JSON.parse(fs.readFileSync(p,'utf8'));
const W=64,H=36,B=W*H;
function thumbnails(file,n) {
  const b=cp.execFileSync('ffmpeg',['-v','error','-xerror','-nostdin','-threads','2','-i',file,'-filter_threads','1','-map','0:v:0','-an','-sn','-vf','scale=64:36:flags=area,format=gray','-fps_mode','passthrough','-threads','1','-f','rawvideo','-'],{windowsHide:true,maxBuffer:B*n+100000});
  assert.equal(b.length,n*B,'Wrong decoded frame count in '+file);
  return b;
}
function comparePicture(s,file){
  const dst=thumbnails(file,s.total+s.delta);
  const old=thumbnails(s.base,s.total);
  const theme=thumbnails(s.theme,s.added);
  let mx=0,count=0,sum=0;
  function compare(src,i,j){
    let d=0;
    for(let k=0;k<B;k++)d+=Math.abs(src[i*B+k]-dst[j*B+k]);
    const v=d/B;
    assert(v<11,'Picture mismatch at output frame '+j+' (mean luma error '+v+')');
    mx=Math.max(mx,v);sum+=v;count++;
  }
  for(let i=0;i<s.first;i++)compare(old,i,i);
  for(let i=0;i<s.added;i++)compare(theme,i,s.first+i);
  for(let i=s.last;i<s.total;i++)compare(old,i,i+s.delta);
  let cardChanges=0;
  for(let i=s.first+s.added+1;i<s.first+s.added+s.card;i++){
    if(!dst.subarray(i*B,i*B+B).equals(dst.subarray(i*B-B,i*B)))cardChanges++;
  }
  if(s.card)assert(cardChanges>=(s.card-1)*.75,'Episode card not moving');
  assert.equal(count+s.card,s.total+s.delta);
  return {framesCompared:count,storyFrames:s.total-(s.last-s.first),openingFrames:s.added,episodeCardFrames:s.card,cardChanges,
    meanLumaError:+(sum/count).toFixed(4),maxFrameMeanError:+mx.toFixed(4),comparison:'64x36 area-averaged luma on the original timeline'};
}
function verify(s,folder){
  const file=path.join(folder,s.name+'.mp4');
  assert.deepEqual(json(path.join(folder,'edit.json')),s.identity,'Source changed. Choose a new episode ID and retain the existing export.');
  assert.deepEqual(json(path.join(folder,'cues.json')),s.shifted);
  assert.deepEqual(json(path.join(folder,'episode.json')),s.shots);
  assert.equal(fs.readFileSync(path.join(folder,s.name+'.en.srt'),'utf8'),toSRT(s.captions));
  const m=probe(file);
  assert.equal(m.chapters.length,s.chapters.length);
  m.chapters.forEach((v,i)=>{assert.equal(v.tags.title,s.chapters[i].title);assert(Math.abs(+v.start_time-s.chapters[i].t)<.002)});
  if(s.pilot){
    const checked=require('./quality.cjs').checkTimeline();
    assert.equal(checked.lines,s.lines.length);
    assert.equal(checked.shots+1,s.shots.length);
    for(const line of s.shifted){
      const text=(line.id+'\u003a '+line.text.replaceAll('Git Ops','GitOps')).replace(/\s+/g,' ');
      assert(s.captions.some(q=>q.text.replace(/\s+/g,' ')===text&&Math.abs(q.start-line.t*1000)<2&&q.end>=line.end*1000-1),'Dialogue mismatch '+text);
    }
  }
  console.log('Checking every frame, captions, audio and original performances');
  const results=check({...s,file});
  console.log('Comparing opening and story frames with the two source videos');
  const picture=comparePicture(s,file);
  const {dialogue,...overview}=results;
  const report={...overview,platform:process.platform,bytes:fs.statSync(file).size,sha256:hash(file),picture,
    source:s.identity,openingStart:s.first/24,openingEnd:(s.first+s.added)/24,episodeResumes:(s.last+s.delta)/24,
    postOpeningShift:s.shift,storyCues:s.orig.length,lyricCues:s.captions.length-s.orig.length,reviewShots:s.shots.length,
    chapters:s.chapters,dialogue};
  console.log('PASS',report.decodedFrames,'frames,',report.linesVerified,'lines,',report.captionCount,'captions,',report.duration,'seconds');
  return report;
}
function refresh(s){
  const file=path.join(s.dest,s.name+'.mp4');
  const qa=json(path.join(s.dest,'QA.json'));
  assert(qa.pass&&qa.sha256===hash(file),'Review requires a verified release');
  const target=s.pilot?'Watch.html':'Watch-'+s.name+'.html';
  const tmp=target+'.'+process.pid+'.tmp';
  player({...s,dest:tmp,video:'release/'+s.name+'/'+s.name+'.mp4'});
  fs.renameSync(tmp,target);
}
async function finish(input,recheck){
  const {s,folder,finished}=await prepare(input);
  let report;
  if(finished&&!recheck){
    assert.deepEqual(s.identity,json(path.join(folder,'edit.json')),'Select a new ID for a different cut.');
    report=json(path.join(folder,'QA.json'));
    assert.equal(hash(path.join(folder,s.name+'.mp4')),report.sha256);
    assert.equal(fs.readFileSync(path.join(folder,s.name+'.en.srt'),'utf8'),toSRT(s.captions));
    assert.deepEqual(json(path.join(folder,'cues.json')),s.shifted);
    assert.deepEqual(json(path.join(folder,'episode.json')),s.shots);
    console.log('Verified existing master. No new opening inserted.');
  }else{
    report=verify(s,folder);
    if(!finished){
      fs.writeFileSync(path.join(folder,'QA.json'),JSON.stringify(report,null,2));
      fs.mkdirSync('release',{recursive:true});
      assert(!fs.existsSync(s.dest));
      fs.renameSync(folder,s.dest);
    }else{
      assert.equal(hash(path.join(folder,s.name+'.mp4')),json(path.join(folder,'QA.json')).sha256);
      fs.writeFileSync(path.join('work',s.name+'-recheck.json'),JSON.stringify(report,null,2));
    }
  }
  refresh(s);
  console.log('Ready',path.join(s.dest,s.name+'.mp4'));
}
if(require.main===module){
  process.chdir(__dirname);
  if(process.platform==='win32')os.setPriority(0,os.constants.priority.PRIORITY_BELOW_NORMAL);
  finish(process.argv[3]||null,process.argv[2]==='verify').catch(e=>{console.error(e);process.exitCode=1});
}
module.exports={resolve,verify,refresh,finish};
