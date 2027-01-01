'use strict';
// An episode is released only after the picture, sound, text and browser tests all pass.
const fs=require('node:fs'),path=require('node:path'),cp=require('node:child_process'),crypto=require('node:crypto'),assert=require('node:assert/strict');
const json=f=>JSON.parse(fs.readFileSync(f,'utf8').replace(/^\uFEFF/,''));
const run=(bin,args)=>cp.execFileSync(bin,args,{encoding:'utf8',windowsHide:true,maxBuffer:40e6});
const ff=(...args)=>run('ffmpeg',['-hide_banner','-nostdin','-v','error','-xerror',...args]);
const probe=(...args)=>run('ffprobe',['-v','error',...args]);
const hash=f=>{let h=crypto.createHash('sha256'),b=Buffer.alloc(1<<20),fd=fs.openSync(f,'r');try{for(let n;(n=fs.readSync(fd,b))>0;)h.update(b.subarray(0,n))}finally{fs.closeSync(fd)}return h.digest('hex')};
const script=json('script.json'),id=script[0].module,name='Module-'+id+'-AR',srt=name+'.ar.srt',published=name+'.mp4';
const video=fs.existsSync(published)?published:'frames/candidate.mp4';
const result={id,episode:script[0].episode,started:new Date().toISOString()};
const quiz=json('frames/quiz.json');
assert(quiz.ok&&quiz.module===id&&quiz.quizzes===8&&quiz.score==='8 / 8'&&quiz.images===16&&quiz.practice===3);
result.quizCount=quiz.quizzes;result.interaction=quiz;
function clean(s){return s.replace(/\s+/g,' ').trim()}
function srtCues(f){return fs.readFileSync(f,'utf8').replace(/\r/g,'').trim().split(/\n\n+/).map(clean)}
const voiceHashes=[],holds=[],speakers=new Set();
let lines=0,allWords='',seconds=0;
for(let i=1;i<=8;i++){
 const section=json('frames/'+i+'.json'),speech=json('speech/'+i+'.json'),digest=hash('speech/'+i+'.opus');
 assert(digest===speech.sha&&section.module===id&&section.lines.length===24&&section.lips.length===5280,'Invalid speech source');
 assert(typeof section.flip==='boolean'&&section.correct!==section.other&&section.lines.filter(q=>q.clue==='QUIZ').length===1);
 voiceHashes.push(digest);
 const base=35+220*(i-1);let last=0;
 for(const [j,l] of section.lines.entries()){
  let phone=script[i-1].lines[j];assert(l.text===phone.text&&l.id===phone.id&&speech.lines[j].text===phone.text&&speech.lines[j].id===phone.id,'Script mismatch');
  assert(l.t>last&&l.end>l.t&&l.end<=220,'Dialogue timing');
  lines++;speakers.add(l.id);allWords+=' '+l.text;last=l.end;seconds+=l.end-l.t;
  if(l.clue==='QUIZ'){assert(section.lines[j+1].t-l.end>=7);holds.push([base+l.end-.45,base+section.lines[j+1].t+.45])}
 }
}
assert(speakers.size===4&&lines===192&&seconds>=800&&seconds<1585&&new Set(voiceHashes).size===8);
assert((allWords.match(/[\u0621-\u064a]/g)||[]).length>3000,'Expected Arabic dialogue');
const voices={Sol:'M1',Rin:'F2',Pip:'F3',Luma:'M4'};
assert(new Set(Object.values(voices)).size===4);
for(let i=1;i<=8;i++){
 let record=json('speech/'+i+'.json');
 for(let line of record.lines){
   assert(line.voice===voices[line.id]&&line.speechInput&&line.speechAttempts>0,'Missing role assignment');
 }
}
result.synthesis='Supertonic 3 · Arabic dialogue, English technical terms · synthetic voices';
result.voices=voices;
result.dialogue={lines,seconds:+seconds.toFixed(2),cast:[...speakers],speechSHA256:voiceHashes};
console.log('Speech, script and quizzes agree');
const info=JSON.parse(probe('-show_entries','stream=codec_type,codec_name,duration,width,height,nb_frames,sample_rate,channels:stream_tags=language:format=duration','-show_chapters','-of','json',video));
const [v,a,s]=info.streams;
assert(v.codec_name==='h264'&&v.width===1920&&v.height===1080&&+v.nb_frames===21900);
assert(a.codec_name==='aac'&&a.tags.language==='ara'&&a.channels===2&&+a.sample_rate===48000);
assert(s.codec_name==='mov_text'&&s.tags.language==='ara');
for(let part of [v,a,info.format])assert(Math.abs(+part.duration-1800)<.001,'Duration '+part.duration);
assert.deepEqual(info.chapters.map(c=>+c.start_time),[0,35,255,475,695,915,1135,1355,1575]);
result.duration=+info.format.duration;result.frames=+v.nb_frames;result.language=a.tags.language;result.dimensions=[v.width,v.height];result.chapters=info.chapters.map(x=>x.tags.title);
let pts=probe('-select_streams','v:0','-show_packets','-show_entries','packet=pts_time,dts_time','-of','csv=p=0',video).trim().split(/\r?\n/).map(x=>x.split(',').map(Number)).filter(x=>Number.isFinite(x[0])&&x.length>=2);
assert.equal(pts.length,21900);
for(let i=1;i<pts.length;i++)assert(pts[i][1]>pts[i-1][1],'Non-increasing decode clock');
let sorted=pts.map(x=>x[0]).sort((a,b)=>a-b);
let error=sorted.reduce((m,p,i)=>Math.max(m,Math.abs(p-(i<600?i/24:25+(i-600)/12))),0);
assert(error<.0001,'Presentation clock error '+error);result.maxTimeErrorSec=error;
ff('-i',video,'-map','0:s:0','-f','srt','-y','frames/actual.srt');
const labels=srtCues(srt);assert(labels.length>=201);assert.deepEqual(srtCues('frames/actual.srt'),labels,'Subtitles differ from approved speech captions');
result.captions=labels.length;
const text=fs.readFileSync(srt,'utf8').replace(/\r/g,'').trim().split(/\n\n+/).slice(8,-1).map(block=>block.split('\n').slice(2).join(' ')).join(' ');
const norm=v=>v.replace(/[\s\u200e\u200f\u2066-\u2069]+/g,'');
const cast={Rin:'رين',Pip:'بيب',Sol:'سول',Luma:'لوما'};
const target=script.flatMap(c=>c.lines.map(q=>cast[q.id]+': '+q.text)).join(' ');
assert(norm(text)===norm(target),'Subtitle content mismatch');
result.dialogueTextMatched=true;
const audioHash=f=>ff('-i',f,'-map','0:a:0','-c:a','copy','-f','hash','-hash','sha256','-').trim();
const ah=audioHash(video);assert(ah===audioHash('mix.m4a')&&ah.length>=64);result.audioHash=ah;
console.log('Frames, timing, subtitles and audio track verified. Starting full decode.');
const log='frames/decode.log',fd=fs.openSync(log,'w');
try{
 cp.execFileSync('ffmpeg',['-hide_banner','-nostdin','-nostats','-xerror','-threads','3','-i',video,'-filter_threads','1','-map','0:v:0','-map','0:a:0','-vf','scale=320:180,blackdetect=d=0.85:pix_th=0.08,freezedetect=n=-58dB:d=2.5','-af','silencedetect=n=-55dB:d=6,ebur128=peak=true:framelog=verbose','-fps_mode','passthrough','-f','null','-'],{stdio:['ignore','ignore',fd],windowsHide:true})
}finally{fs.closeSync(fd)}
const decoded=fs.readFileSync(log,'utf8');
assert(/frame=\s*21900\s/.test(decoded),'Unexpected decoded count');
assert(!/black_start|silence_start/i.test(decoded),'Black video or silence interval');
function titleRange(start,end){
 // A five-second chapter card begins exactly at each chapter marker.
 return Number.isFinite(end)&&end>start&&Array.from({length:8},(_,i)=>35+220*i).some(a=>start>=a&&start<a+5&&end<=a+5+1/12);
}
function movingTitle(frames,span){
 const expected=Math.round(span*12);
 if(frames.length<expected-1||new Set(frames).size<Math.ceil(.8*expected))return false;
 let streak=1;
 for(let i=1;i<frames.length;i++){
  streak=frames[i]===frames[i-1]?streak+1:1;
  if(streak>4)return false;
 }
 return true;
}
let flags=[];
for(const m of decoded.matchAll(/freeze_start:\s*([.\d]+)/g)){
 let t=Number(m[1]);
 const endMatch=decoded.slice(m.index+m[0].length).match(/freeze_end:\s*([.\d]+)/);
 const end=Number(endMatch?.[1]),card=titleRange(t,end);
 assert(card||holds.some(([a,b])=>t>=a&&t<=b)||t>=1794.8||(t>=25&&t<35),'Unplanned low motion at '+t);
 const span=card?end-t:2.4;
 let frames=ff('-threads','2','-ss',String(t),'-i',video,'-t',String(span),'-map','0:v:0','-fps_mode','passthrough','-f','framemd5','-').trim().split(/\r?\n/).filter(l=>l&&!l.startsWith('#')).map(l=>l.split(',').at(-1).trim());
 assert(new Set(frames).size>=4,'Frozen frame sequence '+t);
 if(card)assert(movingTitle(frames,span),'Frozen chapter title '+t);
 flags.push({start:t,end,chapterCard:card,count:frames.length,unique:new Set(frames).size})
}
let loud=Number([...decoded.matchAll(/\bI:\s*([-+.\d]+) LUFS/g)].at(-1)?.[1]);
let peak=Number([...decoded.matchAll(/\bPeak:\s*([-+.\d]+) dBFS/g)].at(-1)?.[1]);
assert(loud>=-20&&loud<=-11&&peak<=0.3,'Unexpected loudness '+loud+' peak '+peak);
result.fullDecode=true;result.lowMotionDecisions=flags;result.lufs=loud;result.peak=peak;
const scenes=[7,29,44,106,...Array.from({length:7},(_,i)=>266+i*220),...holds.map(([a])=>a+3),1797];
fs.mkdirSync('frames/review',{recursive:true});
for(let i=0;i<scenes.length;i++)ff('-threads','1','-ss',String(scenes[i]),'-i',video,'-frames:v','1','-vf','scale=384:216','-q:v','3','-y','frames/review/'+String(i).padStart(2,'0')+'.jpg');
ff('-framerate','1','-start_number','0','-i','frames/review/%02d.jpg','-vf','tile=4x5:margin=3:padding=3:color=0x081932','-frames:v','1','-q:v','2','-y','Review.jpg');
assert(new Set(scenes.map((_,i)=>hash('frames/review/'+String(i).padStart(2,'0')+'.jpg'))).size===scenes.length,'Repeated review frames');
if(video!==published)fs.renameSync(video,published);
result.files={};
for(const f of [published,srt,'player.html','episode.js','mix.m4a','opening.mp4','Transcript.md','script.json','Review.jpg'])result.files[f]={size:fs.statSync(f).size,sha256:hash(f)};
result.finished=new Date().toISOString();result.pass=true;
result.scope='Technical verification plus Arabic script, speaker metadata and browser interaction checks. Original theme in English. No independent transcription, pronunciation grading or audience review.';
fs.writeFileSync('frames/proof.tmp',JSON.stringify(result,null,2));fs.renameSync('frames/proof.tmp','QA-PASS.json');
console.log('PASS',id,result.frames,'frames,',result.captions,'subtitles,',result.lufs,'LUFS');
