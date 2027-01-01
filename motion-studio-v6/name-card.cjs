'use strict';
// Episode-specific intertitle. All coordinates are 1920 × 1080 at 24 fps.
const fs = require('node:fs');
const path = require('node:path');
const {spawn} = require('node:child_process');
const {createCanvas,GlobalFonts} = require('@napi-rs/canvas');
const {drawSet} = require('./sets.cjs');
const W=1920,H=1080,FPS=24,ink='#101533';
const typeface=path.join(__dirname,'audio','SignalFlight','visual','Montserrat_700Bold.ttf');
const registered=GlobalFonts.registerFromPath(typeface,'FlightTitle');
function ease(t) {const x=Math.min(1,Math.max(0,t)); return x*x*(3-2*x)}
function spark(c,x,y,r,color) {
  if (r<.4) return;
  c.save();
  c.translate(x,y);
  const g=c.createRadialGradient(0,0,0,0,0,r*2.15);
  g.addColorStop(0,color+'c0');g.addColorStop(1,color+'00');
  c.fillStyle=g; c.fillRect(-r*2.2,-r*2.2,r*4.4,r*4.4);
  c.beginPath(); c.moveTo(0,-r*1.25);
  c.quadraticCurveTo(.12*r,-.12*r,r,0);
  c.quadraticCurveTo(.12*r,.12*r,0,r*1.25);
  c.quadraticCurveTo(-.12*r,.12*r,-r,0);
  c.quadraticCurveTo(-.12*r,-.12*r,0,-r*1.25);
  c.fillStyle=color;c.fill();c.restore();
}
function font(c,size){ c.font='700 '+size+'px "FlightTitle"'; }
function titleRows(c,title) {
  const words=title.trim().split(/\s+/);
  if(words.length===1)return words;
  font(c,100);
  let split=1, score=Infinity;
  for(let i=1;i<words.length;i++){
    const a=c.measureText(words.slice(0,i).join(' ')).width;
    const b=c.measureText(words.slice(i).join(' ')).width;
    const penalty=Math.abs(Math.log(a/(b*1.38)));
    if(penalty<score){score=penalty;split=i;}
  }
  return [words.slice(0,split).join(' '),words.slice(split).join(' ')];
}
function lettering(c,text,y,px,colors,entry) {
  c.save(); c.globalAlpha=entry;
  c.translate(0,y+55*(1-entry));
  const size=px*(.922+.078*entry);font(c,size);
  const width=c.measureText(text).width;
  c.scale(Math.min(1,1618/width),1);
  const g=c.createLinearGradient(0,-.8*size,0,.12*size);
  colors.forEach((v,i)=>g.addColorStop(i/(colors.length-1),v));
  c.strokeStyle=ink;c.lineWidth=size*.135;c.strokeText(text,0,size*.058);
  c.strokeText(text,0,0);
  c.fillStyle=colors[3];c.fillText(text,0,size*.035);
  c.fillStyle=g;c.fillText(text,0,0);
  c.restore();
}
function paint(c,index,n,rows,episode){
  const u=index/(n-1), t=index/FPS, drift=.86-1.72*u;
  c.save();
  c.translate(960,540);const z=1.006+.066*u;c.scale(z,z);c.translate(-960,-540);
  drawSet(c,'city',21+t,{drift});
  c.restore();
  c.save();
  const g=c.createLinearGradient(0,0,0,H);
  for(const [a,b] of [[0,'#090d2c28'],[.24,'#0b113b85'],[.47,'#0b103be0'],[.66,'#0b103bb0'],[.86,'#0b123736'],[1,'#0b123748']]) g.addColorStop(a,b);
  c.fillStyle=g;c.fillRect(0,0,W,H);
  for(let i=0;i<38;i++) {
    const x=(i*883+u*(52+i%7*4))%1980-30,y=(i*281+99-114*u+1090)%1090;
    const r=(2.7+3.8*(i%4))*(.5+.5*Math.sin(i*3+t*4.4));
    spark(c,x,y,r,i%3?'#acfaff':'#ffe6a1');
  }
  c.translate(960,517-8*u);
  const scale=.991+.022*u;c.scale(scale,scale);
  c.textAlign='center';c.textBaseline='alphabetic';c.lineJoin='round';c.lineCap='round';
  const single=rows.length===1;
  const offset=single?92:0;
  const settle=ease((t+.03)/.30);
  c.save();c.globalAlpha=settle;c.translate(0,-245+offset-28*(1-settle));
  const label='EPISODE '+episode;
  font(c,54);
  const w=c.measureText(label).width/2;
  for(const side of [-1,1]){
    c.save();c.scale(side,1);
    const line=c.createLinearGradient(w+34,0,w+359,0);
    line.addColorStop(0,'#7effff');line.addColorStop(1,'#7effff00');
    c.fillStyle=line;c.fillRect(w+42,-2,333*settle,4);
    spark(c,w+38,0,17+4*Math.sin(5*t),'#abffff');
    c.restore();
  }
  c.strokeStyle=ink;c.lineWidth=12;c.strokeText(label,0,19);
  c.fillStyle='#98ffff';c.fillText(label,0,19);c.restore();
  lettering(c,rows[0],single?46:0,146,['#ffffff','#fffbe1','#e7fbff','#83d7ef'],ease((t+.02)/.33));
  if(!single)lettering(c,rows[1],202,197,['#fffde6','#ffdf72','#ffb033','#ff7141'],ease((t-.07)/.36));
  for (const [i,x,y] of [[0,-694,-106],[1,537,143],[2,747,-22],[3,-536,99]]){
    const r=Math.max(0,1-Math.abs(t-.45-.54*i)/.34);
    spark(c,x,y,32*r*r,'#fff9c6');
  }
  c.restore();
}
async function renderTitle({dest,poster,frames=67,title,number}) {
  if(!registered) throw Error('Cannot load Montserrat Bold');
  if(!Number.isInteger(frames)||frames<2||!String(title||'').trim()) throw Error('Invalid episode intertitle');
  if(![dest,poster].every(file=>path.isAbsolute(file)&&!fs.existsSync(file))||dest===poster) throw Error('New absolute file paths required');
  const episode=String(number).trim().replace(/^(episode\s*|e)/i,'').padStart(2,'0');
  if(!/^\d{2,6}$/.test(episode))throw Error('Use an episode number such as 01');
  const canvas=createCanvas(W,H),c=canvas.getContext('2d');
  const rows=titleRows(c,title);
  const proc=spawn('ffmpeg',['-nostdin','-v','error','-n','-f','rawvideo','-pix_fmt','rgba','-s','1920x1080','-r','24','-i','pipe:0','-an',
    '-filter_threads','1','-vf','scale=out_color_matrix=bt709:out_range=tv,format=yuv420p',
    '-colorspace','bt709','-color_primaries','bt709','-color_trc','bt709','-color_range','tv',
    '-c:v','libx264','-preset','veryfast','-threads','2','-crf','13','-bf','2','-g','48','-movflags','+faststart',dest],
    {stdio:['pipe','ignore','inherit'],windowsHide:true});
  const done=new Promise(resolve=>{
    proc.once('error',resolve);
    proc.once('close',code=>resolve(code===0?null:Error('Episode card encoder exited '+code)));
  });
  let thumbnail;
  proc.stdin.on('error',()=>{});
  try {
    for(let i=0;i<frames;i++) {
      paint(c,i,frames,rows,episode);
      if(i===Math.floor(frames*.57)) {
        const small=createCanvas(480,270);small.getContext('2d').drawImage(canvas,0,0,480,270);
        thumbnail=small.toBuffer('image/jpeg',94);
      }
      await new Promise((ok,fail)=>proc.stdin.write(canvas.data(),err=>err?fail(err):ok()));
    }
  } finally { proc.stdin.end(); }
  const error=await done;
  if(error) throw error;
  fs.writeFileSync(poster,thumbnail,{flag:'wx'});
}
module.exports={renderTitle};
