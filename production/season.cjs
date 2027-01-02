'use strict';
// Repaint the 1,775 seconds following the original 25-second opening.
const path = require('node:path');
const {spawn} = require('node:child_process');
const {once} = require('node:events');
const {createRequire} = require('node:module');
const [version, out, mode] = process.argv.slice(2);
const studio = createRequire(path.resolve(__dirname, '../motion-studio-v6/package.json'));
const {createCanvas} = studio('@napi-rs/canvas');
const {draw} = studio(version === 'v6.0-ar' ? './Season-01-AR/engine/action.cjs' : './Season-01/engine/action.cjs');
const chapters = Array.from({length:8}, (_,i) => require('./cues/'+version+'/'+(i+1)+'.json'));
const canvas = createCanvas(1920,1080);
const ctx = canvas.getContext('2d');
const fps = mode === 'draft' ? 1 : 12;
async function render() {
  const encoder = spawn('ffmpeg',['-nostdin','-v','error','-n','-f','rawvideo','-pix_fmt','rgba',
    '-s','1920x1080','-framerate',String(fps),'-i','pipe:0','-an','-filter_threads','2',
    '-pix_fmt','yuv420p','-threads','3','-c:v','libx264','-preset','veryfast','-crf','20',
    '-tune','animation','-g',String(fps*5),path.join(out,'body.mp4')],{stdio:['pipe','inherit','inherit']});
  const done=once(encoder,'close');
  try {
    for(let i=0;i<1775*fps;i++) {
      draw(ctx,25+i/fps,chapters);
      if(!encoder.stdin.write(canvas.data())) await once(encoder.stdin,'drain');
      if(i%(fps*60)===0) console.log('Story',i/fps,'of 1775 seconds');
    }
  } finally { encoder.stdin.end(); }
  if((await done)[0]!==0) throw Error('Season render failed');
}
render().catch(e=>{console.error(e);process.exitCode=1;});
