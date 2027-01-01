'use strict';
// Final delivery checks, run after the edit. Only decodes files, never changes a source.
const {spawnSync} = require('node:child_process');
const assert = require('node:assert/strict');
const fps = 24;
const rate = 12000;  // 500 samples per frame, even at fractional-second cut points
const round = n => Number(n.toFixed(6));
function exec(bin,args,maxBuffer=16*1024*1024) {
  const r = spawnSync(bin,args,{windowsHide:true,maxBuffer});
  if (r.error) throw r.error;
  if (r.status !== 0) throw Error(bin+' failed: '+r.stderr.toString().slice(-1800));
  return r;
}
const ff=(file,args,limit) => exec('ffmpeg',['-hide_banner','-nostdin','-nostats','-xerror','-threads','2','-i',file,'-filter_threads','1',...args],limit);
function probe(file,frames) {
  const p=JSON.parse(exec('ffprobe',['-v','error','-show_format','-show_streams','-of','json',file]).stdout);
  const get=kind=>p.streams.find(z=>z.codec_type===kind);
  const v=get('video'),a=get('audio'),s=get('subtitle');
  assert(v && a && s,'Video, sound and captions required');
  assert.deepEqual([v.codec_name,v.width,v.height,v.pix_fmt,+v.nb_frames],['h264',1920,1080,'yuv420p',frames]);
  const [num,den]=v.avg_frame_rate.split('/').map(Number);
  assert(Math.abs(num/den-fps)<0.0001,'Unexpected average frame rate '+v.avg_frame_rate);
  assert.deepEqual([a.codec_name,+a.sample_rate,a.channels,a.tags?.language],['aac',48000,2,'eng']);
  assert.deepEqual([s.codec_name,s.tags?.language],['mov_text','eng']);
  for (const z of [p.format,v,a]) {
    assert(Math.abs(+z.duration-frames/fps)<.024,'Wrong duration '+z.duration);
    assert(Math.abs(+z.start_time)<.001,'Unexpected start '+z.start_time);
  }
  return {duration:+p.format.duration,videoFrames:frames,resolution:'1920x1080',fps,videoCodec:v.codec_name,
    audioCodec:a.codec_name,sampleRate:+a.sample_rate,channels:a.channels,language:a.tags.language,subtitle:s.codec_name};
}
function stamp(t) {
  const [h,m,s,f]=t.split(/[:,.]/).map(Number);
  return ((h*60+m)*60+s)*1000+f;
}
const words = x => x.replace(/\s+/g,' ').trim();
function checkCaptions(file,captions,frames) {
  const text=ff(file,['-v','error','-map','0:s:0','-f','srt','-']).stdout.toString('utf8');
  const actual=text.replace(/\r/g,'').trim().split(/\n\n+/).map(item=>{
    const [,time,...lines]=item.split('\n');
    const [start,end]=time.split(' --> ').map(stamp);
    return {start,end,text:words(lines.join(' '))};
  });
  assert.equal(actual.length,captions.length,'Caption count changed');
  let maxError=0;
  actual.forEach((q,i)=>{
    const ref=captions[i];
    assert.equal(q.text,words(ref.text),'Subtitle '+(i+1)+' text changed');
    assert(q.start >= (actual[i-1]?.end ?? 0) && q.end > q.start && q.end<=1000*frames/fps+1,'Subtitle overlap or invalid time at '+(i+1));
    maxError=Math.max(maxError,Math.abs(q.start-ref.start),Math.abs(q.end-ref.end));
  });
  assert(maxError<=2,'Subtitles shifted by '+maxError+'ms');
  return {captionCount:actual.length,captionTextMatches:true,maxCaptionErrorMs:maxError};
}
function fullDecode(file,frames) {
  const vf='scale=320:180,blackdetect=d=0.6:pix_th=0.09,freezedetect=n=-53dB:d=1.5,settb=expr=1/24000,showinfo=checksum=0';
  const log=ff(file,['-loglevel','info','-map','0:v:0','-map','0:a:0','-vf',vf,'-af',
    'ebur128=peak=true:framelog=verbose','-fps_mode','passthrough','-f','null','-'],
    Math.max(12*1024*1024,frames*850)).stderr.toString();
  let decoded=0;
  for (const m of log.matchAll(/\bn:\s*(\d+)\s+pts:\s*(-?\d+)\s+pts_time:/g)) {
    assert(+m[1]===decoded && +m[2]===1000*decoded,'Frame timing discrepancy at '+decoded);
    ++decoded;
  }
  assert.equal(decoded,frames,'Decoded picture count');
  const flags=log.split(/[\r\n]/).filter(s=>/black_start:|freeze_start:/.test(s));
  assert.deepEqual(flags,[],'Black or frozen section: '+flags.join(' '));
  const summary=log.slice(log.lastIndexOf('Summary:'));
  const LUFS=Number(summary.match(/\bI:\s*(-?[\d.]+)\s+LUFS/i)?.[1]);
  const truePeakDBTP=Number(summary.match(/\bPeak:\s*(-?[\d.]+)\s+(?:dBFS|dBTP)/i)?.[1]);
  assert(LUFS>=-24 && LUFS<=-12 && truePeakDBTP<0,'Audio level failure: '+LUFS+' LUFS, '+truePeakDBTP+' dBTP');
  return {decodedFrames:decoded,continuousFrameTimestamps:true,flags,LUFS,truePeakDBTP};
}
function mono(file,frames) {
  const length=frames*rate/fps;
  const buf=ff(file,['-v','error','-map','0:a:0','-t',String(frames/fps),'-ar',String(rate),'-ac','1','-f','f32le','-'],
      length*4+1024*1024).stdout;
  const arr=new Float32Array(buf.buffer,buf.byteOffset,buf.byteLength/4);
  assert(Math.abs(arr.length-length)<=rate*.024,'Audio sample length '+arr.length+' expected '+length);
  return arr;
}
function compare(src,out,start,end,offset) {
  assert(start>=0 && end>start && end<=src.length && start+offset>=0 && end+offset<=out.length,'Invalid audio comparison range');
  let a=0,b=0,c=0;
  for(let i=start;i<end;i++) {
    const x=src[i],y=out[i+offset];
    a+=x*x;b+=y*y;c+=x*y;
  }
  const rms=Math.sqrt(a/(end-start)), ratio=Math.sqrt(b/a);
  return {rms,ratio,corr:c/Math.sqrt(a*b)};
}
function sound({file,base,theme,first,after,total,added,lines},frames) {
  const src=mono(base,total),out=mono(file,frames),intro=mono(theme,added);
  const width=rate/fps,shift=(first+added-after)*width;
  const opening=compare(intro,out,0,Math.min(intro.length,added*width,out.length-first*width),first*width);
  assert(opening.corr>.97 && opening.ratio>.55 && opening.ratio<1.6,'Opening audio mismatch '+JSON.stringify(opening));
  let windows=0,minWindow=1;
  const dialogue=lines.map((q,i)=>{
    const before=q.end<=first/fps;
    assert(before || q.t>=after/fps,'Dialogue touches replaced region, line '+(i+1));
    const a=Math.round(q.t*rate),b=Math.round(q.end*rate),delta=before?0:shift;
    const r=compare(src,out,a,b,delta);
    assert(r.rms>.0005 && r.corr>.97 && r.ratio>.65 && r.ratio<1.45,'Dialogue mismatch at line '+(i+1)+' '+JSON.stringify(r));
    // Check short active windows as well as whole lines to detect local truncation.
    for(let s=a;s<b;s+=rate/10) {
      const e=Math.min(s+rate/10,b);
      if(e-s<rate/50)continue;
      const w=compare(src,out,s,e,delta);
      if(w.rms<.003)continue;
      assert(w.corr>.82 && w.ratio>.5 && w.ratio<1.7,'Local audio loss near '+round(s/rate)+'s in source line '+(i+1));
      windows++;minWindow=Math.min(minWindow,w.corr);
    }
    return {line:i+1,speaker:q.id,sourceStart:q.t,outputStart:round(q.t+delta/rate),outputEnd:round(q.end+delta/rate),correlation:round(r.corr)};
  });
  return {linesVerified:dialogue.length,activeWindows:windows,minActiveWindowCorrelation:windows?round(minWindow):null,
    minLineCorrelation:dialogue.length?Math.min(...dialogue.map(d=>d.correlation)):null,
    openingCorrelation:round(opening.corr),comparisonRateHz:rate,dialogue};
}
function check(options) {
  const {file,first,after,total,added,captions,lines}=options;
  assert([first,after,total,added].every(Number.isInteger) && first>=0 && first<=after && after<=total && added>0,'Invalid frame ranges');
  assert(Array.isArray(lines) && Array.isArray(captions),'Expected dialogue and caption arrays');
  const frames=total+first+added-after;
  const format=probe(file,frames);
  const subtitles=checkCaptions(file,captions,frames);
  const decode=fullDecode(file,frames);
  const audio=sound(options,frames);
  return {pass:true,...format,...subtitles,...decode,...audio};
}
module.exports={check};
