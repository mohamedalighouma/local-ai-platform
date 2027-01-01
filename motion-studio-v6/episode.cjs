'use strict';
// V6 finishing stage. Story sources stay on their original clock. This is the only
// place where new timing is applied. All trim decisions happen in integer frames.
const fs=require('node:fs'),path=require('node:path'),cp=require('node:child_process');
const crypto=require('node:crypto'),assert=require('node:assert/strict');
const root=__dirname, cfg=require('./episode-opening.json');
const FPS=24,SR=48000,spf=SR/FPS;
const read=p=>fs.readFileSync(p,'utf8').replace(/^\uFEFF/,'');
const json=p=>JSON.parse(read(p));
const write=(p,x)=>fs.writeFileSync(p,JSON.stringify(x,null,2)+'\n',{flag:'wx'});
function hash(p){
  const h=crypto.createHash('sha256'),buf=Buffer.alloc(1024*1024),fd=fs.openSync(p,'r');
  try{for(let n;(n=fs.readSync(fd,buf,0,buf.length,null))>0;)h.update(buf.subarray(0,n));}
  finally{fs.closeSync(fd)}
  return h.digest('hex');
}
function exec(bin,args,opt={}){
  return cp.execFileSync(bin,args.map(String),{windowsHide:true,maxBuffer:16000000,encoding:'utf8',...opt});
}
const ff=(...args)=>exec('ffmpeg',['-hide_banner','-nostdin','-v','error','-xerror','-n','-filter_threads','1','-filter_complex_threads','1',...args],{stdio:['ignore','inherit','inherit']});
const probe=file=>JSON.parse(exec('ffprobe',['-v','error','-show_format','-show_streams','-show_chapters','-of','json',file]));
const sec=f=>(f/FPS).toFixed(9);
const s2f=s=>Math.ceil(s*FPS-1e-7);
function clock(t){
  const pad=(v,n=2)=>String(v).padStart(n,'0');
  return pad(Math.floor(t/3600000))+':'+pad(Math.floor(t/60000)%60)+':'+pad(Math.floor(t/1000)%60)+','+pad(t%1000,3);
}
function parseSRT(s){
  const ms=x=>{const [h,m,z,k]=x.split(/[:,.]/).map(Number);return ((h*60+m)*60+z)*1000+k};
  if(!s.trim())return [];
  return s.trim().replace(/\r/g,'').split(/\n\s*\n/g).map(block=>{
    const a=block.split('\n'),m=a[1].match(/^(\d+:\d\d:\d\d[,.]\d{3}) --> (\d+:\d\d:\d\d[,.]\d{3})/);
    assert(m&&a.length>2,'Malformed SRT');
    return {start:ms(m[1]),end:ms(m[2]),text:a.slice(2).join('\n')};
  });
}
function toSRT(cues){
  return cues.map((q,i)=>[i+1,clock(q.start)+' --> '+clock(q.end),q.text+'\n'].join('\n')).join('\n');
}
function resolve(input){
  const pilot=!input;
  const base=path.resolve(input||'work/pilot.mp4');
  assert(fs.existsSync(base),'Missing original episode '+base);
  const info=probe(base),v=info.streams.find(s=>s.codec_type==='video'),a=info.streams.find(s=>s.codec_type==='audio');
  assert(!/MS6-OPENING=/.test(info.format.tags?.comment||'')&&!/-Signal-Flight\.mp4$/i.test(base),'Opening already present. Use the clean story master.');
  assert(v?.width===1920&&v.height===1080&&+v.nb_frames>0&&Math.abs(+v.duration-(+v.nb_frames/FPS))<.002&&v.avg_frame_rate==='24/1','Expected 24 fps 1080p CFR input');
  assert(a?.channels===2&&Number(a.sample_rate)===SR&&Math.abs(+a.duration-+v.duration)<.03,'Expected aligned 48 kHz stereo');
  assert(Math.abs(+v.start_time)<.001&&Math.abs(+a.start_time)<.001,'Input must start at zero');
  assert.equal(info.streams.filter(z=>z.codec_type==='audio').length,1,'Choose a single English stereo story mix before finishing');
  const total=Number(v.nb_frames),stem=base.slice(0,-path.extname(base).length);
  const sub=pilot?'work/E01.en.srt':stem+'.en.srt';
  const subData=fs.existsSync(sub)?read(sub):info.streams.some(x=>x.codec_type==='subtitle')?
    exec('ffmpeg',['-v','error','-i',base,'-map','0:s:0','-f','srt','-']):'';
  const orig=parseSRT(subData);
  const script=pilot?json('docs/episode.json'):[];
  let titleShot,meta;
  if(pilot){
    meta=cfg.pilot;
    const marks=read('shots.txt').trim().split(/\r?\n/).map(x=>x.split('|'));
    const ix=marks.findIndex(x=>x[2]==='title');
    assert(marks.filter(x=>x[2]==='title').length<=1,'Only one title slot is allowed');
    if(ix>=0){
      assert(!marks[ix][3]&&marks[ix+1],'Expected an empty title shot');
      titleShot={start:s2f(+marks[ix][0]),end:s2f(+marks[ix+1][0])};
      assert(script[ix]?.beat==='title'&&s2f(script[ix].t)===titleShot.start&&s2f(script[ix].end)===titleShot.end,'Rebuild the episode ledger before finishing');
    }
  }else{
    meta=fs.existsSync(stem+'.episode.json')?json(stem+'.episode.json'):{};
    titleShot=meta.titleSlot;
  }
  const lines=pilot?json('audio/cues.json'):fs.existsSync(stem+'.cues.json')?json(stem+'.cues.json'):orig.filter(q=>!/^\[/.test(q.text)).map(q=>({t:q.start/1000,end:q.end/1000,text:q.text,id:'Caption'}));
  const first=titleShot?.start??0, last=titleShot?.end??0, card=titleShot?(meta.episodeCardFrames??0):0;
  if(!titleShot)assert.equal(cfg.defaultPlacement,'before-first-frame');
  const after=last-card;
  assert([first,last,card].every(Number.isInteger)&&first>=0&&last<total&&card>=0&&after>=first,'Invalid placeholder');
  if(titleShot){
    assert(last>first&&after>first,'No room to replace title');
    assert(!card || (card>=2 && /^\d{2,6}$/.test(String(meta.number).padStart(2,'0'))),'Set number and at least two card frames');
    assert(lines.length>0&&orig.length>0,'Title slot replacement requires timed dialogue and captions');
    assert(pilot||meta.confirmSilentTitle===true,'Only replace a confirmed dialogue-free title');
    assert(lines.every(q=>q.end<=first/FPS-.001||q.t>=last/FPS),'Dialogue in the title area. Use a clean untitled episode.');
    assert(orig.every(q=>q.end<=1000*first/FPS||q.start>=1000*last/FPS),'Caption in the title area');
  }
  const media=require('./audio/SignalFlight/theme.cjs').assets(cfg.opening);
  const manifest=json(path.join(media.dir,'QC.json'));
  for(const f of [media.opening,media.theme,media.subtitles])assert.equal(hash(f),manifest.sha256[path.basename(f)],'Opening asset changed: '+f);
  const added=cfg.openingFrames;
  assert(added===600&&Number(probe(media.opening).streams[0].nb_frames)===added);
  const delta=added-(after-first),duration=(total+delta)/FPS,shift=delta/FPS;
  const title=meta.title||path.basename(stem);
  const number=String(meta.number??path.basename(stem).match(/^E(\d+)/i)?.[1]??'').padStart(2,'0');
  const id=pilot?meta.id:path.basename(stem);
  assert(/^[a-zA-Z0-9][a-zA-Z0-9 ._()-]{0,132}$/.test(id)&&!id.endsWith('.'),'Use a plain file stem for this episode');
  const name=id+'-Signal-Flight', dest=path.resolve('release',name);
  const song=parseSRT(read(media.subtitles));
  const move=(q,t)=>({...q,start:Math.round(q.start+t*1000),end:Math.round(q.end+t*1000)});
  const captions=[...orig.map(q=>move(q,q.start>=first*1000/FPS?shift:0)),...song.map(q=>move(q,first/FPS))].sort((a,b)=>a.start-b.start);
  assert(captions.every((c,i)=>c.end>c.start&&c.end<=Math.round(duration*1000)&&(!i||c.start>=captions[i-1].end)),'Invalid caption interval');
  const newTime=t=>Math.round((t+(t>=first/FPS?shift:0))*1e6)/1e6;
  const shifted=lines.map(q=>({...q,t:newTime(q.t),end:newTime(q.end)}));
  const shots=[], lead=first/FPS,finish=(first+added)/FPS, resume=finish+card/FPS;
  for(const q of script){
    if(q.beat==='title')continue;
    const t=s2f(q.t);
    shots.push({...q,t:(t+(t>=last?delta:0))/FPS,dialogue:(q.dialogue||[]).map(r=>({...r,t:newTime(r.t)}))});
  }
  const mediaDir='release/'+name+'/';
  if(!pilot&&first)shots.push({t:0,beat:'cold-open',set:'story',action:'Cold open'});
  shots.push({t:lead,beat:'opening',set:'Signal Flight',panel:mediaDir+'opening.jpg',action:'The crew follows a signal through Cluster City.'});
  if(card)shots.push({t:finish,beat:'episode-card',set:'city',panel:mediaDir+'title.jpg',action:title});
  if(!pilot)shots.push({t:resume,beat:'story',set:'episode',action:title});
  shots.sort((a,b)=>a.t-b.t);
  shots.forEach((s,i)=>{s.shot=i+1;s.end=shots[i+1]?.t??duration;assert(s.t<s.end)});
  if(pilot){
    assert.equal(shots.flatMap(s=>s.dialogue||[]).length,lines.length);
    assert(shifted.every(q=>shots.some(s=>q.t>=s.t&&q.end<=s.end)),'Shifted line outside shot');
    assert.equal(lines.length,63);
    assert.equal(orig.length,72);
  }
  const chapterNames={'wake':'The distress call','cold-open':'Cold open','opening':'Signal Flight','episode-card':title,'ping':'The message','launch':'Into the cluster','arrive':'The lighthouse','ask':'Following the evidence','patch':'One character','light':'The beacon','echo':'The second signal','story':title};
  const chapters=shots.filter(s=>chapterNames[s.beat]).map(s=>({t:s.t,title:chapterNames[s.beat]}));
  const identity={base:hash(base),opening:hash(media.opening),wave:hash(media.theme),first,after,last,added,total,delta,card,title,number,themeGainDB:cfg.themeGainDB,srt:crypto.createHash('sha256').update(toSRT(captions)).digest('hex')};
  return {pilot,base,theme:media.opening,wav:media.theme,first,after,last,card,added,total,duration,delta,shift,name,dest,captions,orig,lines,shifted,shots,chapters,title,number,identity,has709:v.color_space==='bt709'};
}
// The title music tapers on the original timeline. Speech is never ducked or time-stretched.
function renderAudio(s,mix){
  const before=s.first*spf,back=s.after*spf;
  const prevEnd=Math.max(0,...s.lines.filter(l=>l.end<=s.first/FPS).map(l=>l.end));
  const next=s.lines.find(l=>l.t>=s.after/FPS);
  const fadeOut=Math.min(0.24,Math.max(0,s.first/FPS-prevEnd-.024));
  const fadeIn=s.first?Math.min(.16,Math.max(0,(next?.t??s.total/FPS)-s.after/FPS-.024)):0;
  const pieces=[];
  if(before)pieces.push('[0:a:0]atrim=end_sample='+before+',asetpts=PTS-STARTPTS'+(fadeOut?',afade=t=out:st='+(s.first/FPS-fadeOut)+':d='+fadeOut:'')+'[pre]');
  pieces.push('[1:a:0]atrim=end_sample='+s.added*spf+',asetpts=PTS-STARTPTS,volume='+cfg.themeGainDB+'dB[song]');
  pieces.push('[0:a:0]atrim=start_sample='+back+':end_sample='+s.total*spf+',asetpts=PTS-STARTPTS'+(fadeIn?',afade=t=in:st=0:d='+fadeIn:'')+'[post]');
  pieces.push((before?'[pre]':'')+'[song][post]concat=n='+(before?3:2)+':v=0:a=1,apad=whole_len='+(s.total+s.delta)*spf+',atrim=end_sample='+(s.total+s.delta)*spf+'[audio]');
  ff('-threads',1,'-i',s.base,'-i',s.wav,'-filter_complex',pieces.join(';'),'-map','[audio]','-c:a','aac','-b:a','288k','-ac',2,'-ar',48000,'-threads',1,mix);
}
function chapterFile(s){
  return ';FFMETADATA1\n'+s.chapters.map((q,i)=>'[CHAPTER]\nTIMEBASE=1/24000\nSTART='+Math.round(q.t*24000)+'\nEND='+Math.round((s.chapters[i+1]?.t??s.duration)*24000)+'\ntitle='+q.title.replace(/[\\;=#\n]/g,c=>'\\'+c)+'\n').join('');
}
function renderVideo(s,folder,work){
  const inf=[],filters=[],parts=[];
  const input=(file,opts=[])=>{const index=inf.filter(x=>x==='-i').length;inf.push(...opts,'-i',file);return index};
  const add=(file,start,count,convert)=>{
    const i=input(file,['-threads','1',...(start?['-ss',sec(start)]:[])]);
    const conversion=convert?'scale=in_color_matrix=bt601:out_color_matrix=bt709:out_range=tv,':'';
    filters.push('['+i+':v:0]trim=end_frame='+count+',setpts=PTS-STARTPTS,'+conversion+'setsar=1,format=yuv420p,settb=1/24,setpts=N[v'+i+']');
    parts.push('[v'+i+']');
  };
  if(s.first)add(s.base,0,s.first,!s.has709);
  add(s.theme,0,s.added,false);
  if(s.card)add(path.join(work,'title.mp4'),0,s.card,false);
  add(s.base,s.last,s.total-s.last,!s.has709);
  filters.push(parts.join('')+'concat=n='+parts.length+':v=1:a=0,settb=1/24,setpts=N[picture]');
  const mix=input(path.join(work,'sound.m4a')),sub=input(path.join(folder,s.name+'.en.srt')),chap=input(path.join(work,'marks.txt'),['-f','ffmetadata']);
  ff(...inf,'-filter_complex',filters.join(';'),'-map','[picture]','-map',mix+':a:0','-map',sub+':s:0','-map_chapters',chap,'-map_metadata','0',
    '-metadata','title=The Kubernetes Adventures - '+s.title,'-metadata','artist=Mohamed Ali Ghouma','-metadata','comment=MS6-OPENING=Signal Flight; 125 BPM',
    '-metadata:s:a:0','language=eng','-metadata:s:s:0','language=eng','-disposition:s:0','default',
    '-c:v','libx264','-preset','veryfast','-crf','16','-g',48,'-threads:v',2,'-pix_fmt','yuv420p','-colorspace','bt709','-color_primaries','bt709','-color_trc','bt709',
    '-r',24,'-c:a','copy','-c:s','mov_text','-movie_timescale',24000,'-movflags','+faststart','-nostats','-stats_period',8,'-progress',path.join(work,'encode.log'),path.join(folder,s.name+'.mp4'));
}
async function assemble(s,folder,work){
  fs.mkdirSync(folder);
  write(path.join(folder,'episode.json'),s.shots);
  write(path.join(folder,'cues.json'),s.shifted);
  write(path.join(folder,'edit.json'),s.identity);
  fs.writeFileSync(path.join(folder,s.name+'.en.srt'),toSRT(s.captions),{flag:'wx'});
  fs.writeFileSync(path.join(work,'marks.txt'),chapterFile(s));
  if(s.card)await require('./name-card.cjs').renderTitle({dest:path.join(work,'title.mp4'),poster:path.join(folder,'title.jpg'),frames:s.card,title:s.title,number:s.number});
  ff('-ss','9.5','-threads',1,'-i',s.theme,'-frames:v',1,'-vf','scale=480:270','-q:v',2,path.join(folder,'opening.jpg'));
  console.log('Mixing soundtrack',s.name);
  renderAudio(s,path.join(work,'sound.m4a'));
  console.log('Rendering',s.total+s.delta,'frames');
  renderVideo(s,folder,work);
}
module.exports={resolve,assemble,parseSRT,hash,toSRT,probe};
