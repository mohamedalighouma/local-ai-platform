'use strict';
// Isolated preview copies. Never modify the originals, receipts, publication dates or selections.
const fs=require('node:fs'),path=require('node:path'),crypto=require('node:crypto'),cp=require('node:child_process'),assert=require('node:assert/strict');
process.chdir(__dirname);
const dir='exports/Under5';
fs.mkdirSync(dir,{recursive:true});
const src='../../../Kubernetes-Motion-2027/youtube/state/rhythm-media/';
const ff=(...a)=>cp.execFileSync('ffmpeg',['-nostdin','-v','error','-xerror',...a],{windowsHide:true,encoding:'utf8'});
const sha=p=>crypto.createHash('sha256').update(fs.readFileSync(p)).digest('hex');
const probe=p=>JSON.parse(cp.execFileSync('ffprobe',['-v','error','-show_format','-show_streams','-show_chapters','-of','json',p]));
function main(day,tempo){
 const base='tutorial-2027-'+day,q=src+base+'.mp4',a=probe(q),s=JSON.parse(fs.readFileSync(src+base+'.json','utf8')),p=dir+'/'+base;
 const final=p+'.mp4',part=p+'.part.mp4';
 assert.equal(s.sha256,sha(q));
 if(fs.existsSync(final)){assert.equal(sha(final),JSON.parse(fs.readFileSync(p+'.json')).sha256);return}
 const names=Array.from(s.description.matchAll(/^\d+:\d+ (.+)$/gm)).map(m=>m[1].trim());
 const times=s.offsets.map(n=>Math.round(n*1000/tempo));times.push(Math.floor(a.format.duration*1000/tempo)-60);
 assert.equal(names.length,5);assert.equal(times.length,6);
 const text=';FFMETADATA1\n'+names.map((n,i)=>'[CHAPTER]\nTIMEBASE=1/1000\nSTART='+times[i]+'\nEND='+times[i+1]+'\ntitle='+n+'\n').join('');
 fs.writeFileSync(p+'.ffmeta',text);
 const args=tempo===1?['-c','copy']:['-vf','setpts=(PTS-STARTPTS)/1.01,fps=24,format=yuv420p','-af','asetpts=PTS-STARTPTS,atempo=1.01','-c:v','libx264','-preset','veryfast','-threads:v','2','-crf','16','-c:a','aac','-b:a','152k','-ar','48000'];
 console.log('Preparing',base,tempo);
 ff('-n','-threads','2','-filter_threads','1','-i',q,'-f','ffmetadata','-i',p+'.ffmeta','-map','0:v:0','-map','0:a:0','-map_chapters','1','-map_metadata','-1','-metadata','title='+s.slot.title,'-metadata','artist=Mohamed Ali Ghouma','-metadata:s:a:0','language=eng','-metadata:s:v:0','language=eng',...args,'-movflags','+faststart',part);
 const v=probe(part),dur=Number(v.format.duration);
 assert(dur<300&&Math.abs(dur-a.format.duration/tempo)<.15,dur);
 assert.equal(v.chapters.length,5);assert.equal(v.streams[0].width,1280);assert.equal(v.streams[0].height,720);
 assert(Math.abs(v.streams[0].duration-v.streams[1].duration)<.13);
 assert.deepEqual(v.chapters.map(r=>r.tags.title),names);
 ff('-threads','2','-i',part,'-map','0:v','-map','0:a','-threads','1','-f','null','-');
 assert.equal(sha(q),s.sha256);
 fs.renameSync(part,final);
 const report={title:s.slot.title,slot:s.slot.id,sha256:sha(final),source:s.sha256,duration:dur,tempo,chapters:v.chapters.map(c=>[c.start_time,c.tags.title]),status:'verified local alternative',decode:'pass'};
 fs.writeFileSync(p+'.json',JSON.stringify(report,null,2),{flag:'wx'});
 console.log('Verified',base,dur);
}
main('01-03',1);main('03-07',1.01)
