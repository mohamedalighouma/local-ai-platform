'use strict';
const fs=require('node:fs'),cp=require('node:child_process'),assert=require('node:assert/strict');
const id=require('./frames/1.json').module,meta='Module-'+id+'-AR';
function ff(...a){cp.execFileSync('ffmpeg',['-hide_banner','-nostdin','-v','warning',...a],{stdio:['ignore','inherit','inherit'],windowsHide:true})}
const info=JSON.parse(cp.execFileSync('ffprobe',['-v','error','-select_streams','v:0','-show_entries','stream=codec_name,width,height,nb_frames,duration','-of','json','frames/film.mp4'])).streams[0];
assert(info.codec_name==='h264'&&info.width===1920&&info.height===1080&&+info.nb_frames===21300&&+info.duration===1775,'Damaged render');
ff('-threads','2','-i','opening.mp4','-map','0:v:0','-an','-sn','-video_track_timescale','24000','-c:v','libx264','-threads','3','-preset','veryfast','-crf','22','-tune','animation','-pix_fmt','yuv420p','-g','48','-y','frames/intro.mp4');
fs.writeFileSync('frames/concat.txt',"file 'intro.mp4'\nduration 25.000\nfile 'film.mp4'\nduration 1775.000\n");
// 24 fps intro, 12 fps animation, common 24000 Hz clock. Exact presentation grid and a constant decoder lead.
const clock="setts=pts=PTS:dts='if(lt(N,600),1000*N-4000,600000+2000*(N-600)-4000)':duration='if(lt(N,600),1000,2000)'";
ff('-f','concat','-safe','0','-i','frames/concat.txt','-i','mix.m4a','-i',meta+'.ar.srt','-f','ffmetadata','-i','chapters.ffmeta','-map','0:v:0','-map','1:a:0','-map','2:s:0','-map_metadata','3','-map_chapters','3','-metadata:s:a:0','language=ara','-metadata:s:s:0','language=ara','-disposition:s:0','default','-c:v','copy','-bsf:v',clock,'-c:a','copy','-c:s','mov_text','-movflags','+faststart','-video_track_timescale','24000','-y','frames/assembly.tmp.mp4');
fs.renameSync('frames/assembly.tmp.mp4','frames/candidate.mp4');
console.log('Candidate ready for verification');
