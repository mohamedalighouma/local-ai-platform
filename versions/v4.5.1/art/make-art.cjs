// Byte • Original field-notes artwork for Mohamed Ali Ghouma.
// Run node make-art.cjs with @napi-rs/canvas. No network or external artwork.
'use strict';
const fs=require('node:fs'),path=require('node:path');
const {createCanvas,Path2D}=require('@napi-rs/canvas');
let g, T=0;
const W=1920,H=1080;
const N='#0c1024',K='#161936',Y='#ffcf43',U='#95f6e8',G='#48edac',L='#aa9bff',B='#83caff',P='#ff735e',WHT='#fff9eb',WT='#fffdf8',GREY='#b4c3da',INK='#191d38',PI=Math.PI;
const s=Math.sin,c=Math.cos,rand=i=>Math.abs(s(i*842.998)*8321)%1;
function tr(x,y,z,r,fn){g.save();g.translate(x,y);if(z!==1)g.scale(z,z);if(r)g.rotate(r);fn();g.restore()}
function finish(fill,b,w=4,path){if(fill){g.fillStyle=fill;path?g.fill(path):g.fill()}if(b){g.strokeStyle=b;g.lineWidth=w;path?g.stroke(path):g.stroke()}}
function p(str,fill,b,w){finish(fill,b,w,new Path2D(str))}
function rect(x,y,w,h,r,fill,b,z){if(w<=0||h<=0)return;g.beginPath();g.roundRect(x,y,w,h,Math.min(r,w/2,h/2));finish(fill,b,z)}
function ln(x,y,x1,y1,color,w=4){g.beginPath();g.moveTo(x,y);g.lineTo(x1,y1);finish(null,color,w)}
function oval(x,y,r,h,fill,b,w=4,angle=0){if(r<=0||h<=0)return;g.beginPath();g.ellipse(x,y,r,h,angle,0,PI*2);finish(fill,b,w)}
function dot(x,y,r,fill,b,w=4){oval(x,y,r,r,fill,b,w)}
function grad(x,y,x1,y1,...colors){let a=g.createLinearGradient(x,y,x1,y1);colors.forEach((v,i)=>a.addColorStop(i/(colors.length-1),v));return a}
function glow(x,y,r,col){let a=g.createRadialGradient(x,y,.1,x,y,r);a.addColorStop(0,col);a.addColorStop(1,col.slice(0,7)+'00');rect(x-r,y-r,r*2,r*2,0,a)}
function spark(x,y,z,col=Y,r=0){tr(x,y,z,r,()=>p('M0 -34Q4 -4 25 0Q4 4 0 34Q-4 4 -25 0Q-4 -4 0 -34Z',col))}
function rays(x,y,r,col=Y,rot=0){tr(x,y,r,rot,()=>{for(let j=-1;j<2;j++)tr(0,0,1,j*.5,()=>p('M-4 -31L-8 -82 7 -85 4 -32Z',col,N,2))})}
function backdrop(theme){
 let cold=theme==='night',hot=theme==='rose',desk=theme==='desk',blue=theme==='sea';
 const cols=cold?['#122548','#0b1638','#090d25']:hot?['#6f2640','#3d1a37','#140f26']:blue?['#155263','#0b2d49','#07142a']:desk?['#482d42','#27213e','#191531']:['#432f79','#201e4a','#0d122c'];
 let gr=grad(0,0,0,900,...cols);rect(0,0,1600,900,0,gr);
 if(cold||hot||blue||theme==='purple'){
  glow(1280,380,690,blue?'#2ba79999':hot?'#ff8b466e':theme==='purple'?'#9061d788':'#4456ee9e');
  dot(1350,230,139,hot?'#ffb25158':'#c6ebff32');
  for(let i=0;i<78;i++)dot(rand(i+20)*1600,155+rand(i+70)*330,.65+rand(i)*1.6,'#fffcd994')
  for(let l=0;l<2;l++)for(let j=0;j<20;j++){
    let h=230+Math.floor(rand(j+24*l)*320),x=j*98-45+l*26,y=900-h+l*110,clr=l?'#080c1dbb':'#0a14265e';
    rect(x,y,97,620,0,clr);if(j%3==1){rect(x+12,y-38,64,40,0,clr);ln(x+27,y,x+27,y-80,clr,4)}
    for(let o=0;o<16;o++)for(let q=0;q<4;q++)if(rand(10*j+o*45+q+1)>.75)rect(x+7+q*23,y+16+o*34,10,16,2,(q+j)%3?'#98c4ff24':'#ffc57450')
  }
  for(let i=0;i<6;i++)ln(1107,-170+i*58,1680,117+i*58,'#050e201a',17)
 }else if(desk){
  for(let i=-1;i<10;i++){ln(-45,95+i*118,1674,11+i*118,'#140c235c',6);for(let z=0;z<20;z++){let x=1600*rand(i*28+z+3),y=103+i*118+rand(z+2)*92-x*.05;ln(x,y,x+98,y-5,'#c5827540',1)}}
  glow(639,295,790,'#fcaf5350');
 }else{
  glow(665,461,690,'#875dff4e');for(let i=0;i<32;i++)tr(800,430,1,i*PI/16,()=>p('M0 0L-34 -1090L28 -1090Z','#f0cfff09'))
 }
 for(let x=0;x<1600;x+=16){let r=Math.abs(x-800)/800;if(r<.67)continue;for(let y=85;y<760;y+=16)dot(x,y,3.8*(r-.65)*2,'#ced4ff29')}
 rect(0,0,1600,900,0,grad(0,0,0,900,'#05081d8a','#080d1e00','#050a190b','#05081dc0'))
}
function hand(x,y,z,r,hold=false){tr(x,y,z,r,()=>{
 rect(-36,-21,68,73,23,'#c4642e',N,6);rect(-40,-7,79,22,10,Y,N,5)
 oval(0,-29,42,37,grad(-13,-60,18,14,'#fff7dd','#eccdaf','#b28581'),N,6);
 for(let a=-1;a<=1;a++)rect(a*24-12,-62,26,40,13,'#fff6d8',N,3.3);
 oval(-25,-26,24,16,WHT,N,4,-.54)
})}
function glass(x,y,z,r){tr(x,y,z,r,()=>{
 ln(-58,61,-140,147,N,39);ln(-58,61,-140,147,'#bc5833',27);ln(-65,67,-100,104,'#fdac43',11)
 dot(0,0,89,N);dot(0,0,81,grad(-78,-78,56,84,'#fff7a1','#cb6426','#ffce46'));dot(0,0,70,'#0e203c');dot(0,0,65,grad(-45,-59,37,68,'#468bab','#1d486c','#276c89'));
 p('M-52 -9Q-44 -52 -5 -52',null,'#bafff7',9);p('M25 51Q39 47 49 33',null,'#87ccf1',4);
 p('M-54 31L36 -50L51 -33L-40 48Z','#ffffff21');spark(66,-58,.65)
})}
function byte(x,y,z=1,mood='ask',tilt=0,mode='glass',look=0){
 let bob=6*s(T*3.1+.2),rot=.034*s(T*2.7)+tilt;tr(x,y+bob,z,0,()=>{
  // The brass collar, raincoat and tiny battery boots.
  for(let side of [-1,1]){tr(side*68,207,1,side*.13,()=>{rect(-26,-37,52,80,18,N);rect(-44,14,92,42,16,'#292139',N,7);ln(-31,24,9,24,'#765064',6)})}
  p('M-91 46Q-122 58 -138 205Q0 234 138 205Q122 58 91 46Z',grad(-53,82,81,216,'#ffec75','#ffac38','#bf4828'),N,7)
  p('M-37 71L37 71L0 167Z','#fffbea',N,4);p('M-22 98L-9 80L12 80L22 98L9 112L18 144L0 166L-17 144L-8 112Z','#d93847',N,3)
  for(let e of [-1,1]){g.save();g.scale(e,1);p('M15 171L60 57L114 79L80 108L103 122Z','#ffdc5d',N,4);for(let j=0;j<2;j++)dot(50,166+27*j,7,'#ad4525',N,3);g.restore()}
  if(mode==='glass'){
   ln(-105,157,-178,125,N,48);ln(-105,157,-178,125,'#ef8d36',31);hand(-192,110,1.19,-.45);
  }else hand(-129,147,1.02,-.58)
  let wave=mode=='wave'||mood=='joy';
  if(wave){
   let dx=241,dy=69+10*s(7*T);
   p('M100 149Q199 192 233 99',null,N,56);
   p('M100 149Q199 192 233 99',null,Y,41);
   hand(dx,dy,1.08,.27+.38*s(T*7))
  }else{
   ln(104,144,157,157,N,47);ln(104,144,157,157,Y,35);hand(154,157,1.08,.8)
  }
  tr(0,-13+bob*.3,1,rot,()=>{
   rect(-210,-57,420,120,49,grad(0,-52,0,52,'#ffea9c','#ff8433','#aa3e2e'),N,9)
   rect(-182,-127,364,238,93,grad(-90,-119,130,130,'#fffcdd','#ffca45','#ed7937'),N,9)
   rect(-155,-86,310,167,68,N,'#ce5826',6)
   rect(-143,-74,286,141,56,grad(0,-103,0,63,'#305575','#101d37','#13142a'),'#ffecab',3)
   p('M-136 -16Q-126 -68 -85 -67L16 -67L-12 -40L-136 4Z','#b6ecff13')
   let blink=mood==='blink';
   for(let j of [-1,1]){
    let a=j*62+look*14,clr=mood==='panic'?P:U;
    tr(a,-8,1,0,()=>{
     if(blink)ln(-18,1,18,1,clr,7)
     else if(mood==='joy')p('M-23 6Q0 -32 23 6',null,clr,13)
     else if(mood==='panic'){dot(0,0,22,null,clr,9);dot(0,0,5,WT)}
     else{let h=mood=='sus'&&j==1?12:mood=='ask'&&j==-1?22:29;oval(0,0,16,h,clr);dot(-4,-7,4.6,WT)}
     if(mood=='sus')ln(-22,-29-8*j,20,-29+8*j,Y,8)
    })
    for(let i=0;i<3;i++)ln(89*j+i*8,22,86*j+i*8,29,'#fd7d6e',3.3)
   }
   if(mood=='panic'||mood=='ask')oval(0,30,mood=='panic'?14:8,mood=='panic'?17:8,null,U,4)
   else p(mood=='sus'?'M-15 33L15 29':'M-16 24Q0 44 16 24',null,U,5)
   // Tilted detective hat with ribbon, brass buckle and quill.
   tr(0,-104,1,-.078,()=>{
    p('M-142 -13L-107 -111Q-95 -148 -56 -137L1 -119L68 -135Q107 -143 114 -112L145 -9Z',grad(-115,-130,93,-10,'#ffe381','#dc7634','#883233'),N,7)
    p('M-96 -110Q-77 -137 -21 -108L-4 -101L-36 -98Q-90 -121 -96 -83Z','#8d392f')
    p('M-132 -60Q-47 -48 130 -66L143 -8L-141 -9Z','#442033',N,6);
    rect(57,-65,56,46,9,Y,N,5);rect(69,-54,32,23,4,'#59233a')
    p('M100 -72Q96 -186 192 -193Q203 -113 100 -72Z','#65e8c1',N,6);ln(104,-74,172,-168,N,4);ln(136,-120,165,-122,N,4)
    p('M-154 -31Q-40 -7 157 -32Q244 -42 215 -9Q187 23 12 16Q-162 25 -212 -10Q-236 -47 -154 -31Z',grad(-53,-32,-53,18,'#ffcb59','#cd5b29','#934129'),N,8)
    p('M-190 -16Q-105 5 54 1',null,'#ffde82',5)
   })
  })
  if(mode=='glass'){let scan=s(T*2.7);glass(-160+scan*13,18+scan*14,.995,-.22+scan*.08);tr(-160+scan*13,18+scan*14,1,0,()=>{p('M-16 -14C-16 -35 19 -35 19 -15Q19 -7 7 0Q0 3 0 11',null,WHT,10);dot(0,26,6,WHT)})}
  if(mood==='panic'){rays(183,-112,.88,P,.76)}
 })
}

function setup(canvas){
 g=canvas.getContext('2d');
 g.lineCap='round';g.lineJoin='round';
 g.imageSmoothingEnabled=true;g.imageSmoothingQuality='high';
}
function save(image,name,q=89){
 const target=path.join(__dirname,name+'.webp');
 const encoded=image.toBuffer('image/webp',q);
 fs.writeFileSync(target,encoded);
 console.log(name,encoded.length);
}
function pose(mood,t0,tilt,mode,look){
 const scale=2,side=800*scale;
 const tmp=createCanvas(side,side);setup(tmp);
 g.scale(scale,scale);T=t0;
 byte(400,400,1,mood,tilt,mode,look);
 const pixels=g.getImageData(0,0,side,side).data;
 let x0=side,x1=0,y0=side,y1=0;
 for(let y=0;y<side;y++)for(let x=0;x<side;x++){
   if(!pixels[(y*side+x)*4+3])continue;
   if(x<x0)x0=x;if(x>x1)x1=x;if(y<y0)y0=y;if(y>y1)y1=y;
 }
 const sourceWidth=x1-x0+1,sourceHeight=y1-y0+1;
 const factor=570/Math.max(sourceWidth,sourceHeight),w=sourceWidth*factor,h=sourceHeight*factor;
 const out=createCanvas(660,660); setup(out);
 g.drawImage(tmp,x0,y0,sourceWidth,sourceHeight,330-w*.5,330-h*.5,w,h);
 save(out,'byte-'+mood);
}
pose('ask',.26,-.04,'glass',-.35);
pose('panic',1.45,.085,'wave',-.5);
pose('joy',1.21,.06,'wave',-.25);
pose('sus',.25,-.11,'plain',-.84);
pose('calm',.18,0,'plain',0);
pose('blink',.18,0,'plain',0);
for(const name of ['night','sea','rose','purple']){
 let frame=createCanvas(W,H);setup(frame);g.scale(W/1600,H/900);backdrop(name);
 save(frame,name,84)
}
