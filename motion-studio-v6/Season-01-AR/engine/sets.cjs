'use strict';
// Painted layers for The Kubernetes Adventures. World coordinates are 1920 x 1080.
// Everything here is vector-generated. Only integer pixel offsets move cached planes.
const {createCanvas}=require('@napi-rs/canvas');
const W=1920,H=1080,pi=Math.PI,tau=pi*2,ink='#10172e',ice='#87ffff',gold='#ffc665';
const {sin,cos}=Math;
const memo=new Map();
let c,seed=1,baking=false;
function rand(){seed=(Math.imul(seed,1664525)+1013904223)>>>0;return seed/4294967296}
function at(x,y,s,r,fn){c.save();c.translate(x,y);if(r)c.rotate(r);if(s!==1)c.scale(s,s);fn();c.restore()}
function finish(f,l,w){if(f){c.fillStyle=f;c.fill()}if(l){c.strokeStyle=l;c.lineWidth=w||2;c.stroke()}}
function p(a,f,l,w){c.beginPath();c.moveTo(a[0],a[1]);for(let i=2;i<a.length;i+=2)c.lineTo(a[i],a[i+1]);if(f)c.closePath();finish(f,l,w)}
function b(x,y,w,h,f,r,l,d){c.beginPath();if(r)c.roundRect(x,y,w,h,Math.min(w/2,h/2,r));else c.rect(x,y,w,h);finish(f,l,d)}
function e(x,y,rx,ry,f,l,d){c.beginPath();c.ellipse(x,y,rx,ry,0,0,tau);finish(f,l,d)}
function cyl(x,y,w,h,d,f,t,l=ink){e(x,y+h,w,d,f,l,4);b(x-w,y,w*2,h,f);p([x-w,y,x-w,y+h],null,l,4);p([x+w,y,x+w,y+h],null,l,4);e(x,y,w,d,t,l,4)}
function grad(y,z,...colors){let g=c.createLinearGradient(0,y,0,z);colors.forEach((v,i)=>g.addColorStop(i/(colors.length-1),v));return g}
function glow(x,y,r,f,alpha=1){let g=c.createRadialGradient(x,y,0,x,y,r);g.addColorStop(0,f);g.addColorStop(1,f+'00');let o=c.globalAlpha;c.globalAlpha=o*alpha;b(x-r,y-r,2*r,2*r,g);c.globalAlpha=o}
function line(a,f,w=2){p(a,null,f,w)}
function spark(x,y,r,f){p([x,y-r,x+.14*r,y-.14*r,x+.84*r,y,x+.14*r,y+.14*r,x,y+r,x-.14*r,y+.14*r,x-.84*r,y,x-.14*r,y-.14*r],f)}
function cable(x,y,a,d,sag,l,w){c.beginPath();c.moveTo(x,y);c.quadraticCurveTo((x+a)/2,(y+d)/2+sag,a,d);finish(null,l,w)}
function layer(key,shift,fn,margin=88){
 if(baking){seed=9843+key.length*9;fn();return}
 if(!memo.has(key)){
   const canvas=createCanvas(W+margin*2,H),old=c;c=canvas.getContext('2d');c.translate(margin,0);c.lineJoin='round';c.lineCap='round';
   seed=9843+key.length*9;fn();c=old;memo.set(key,canvas);
 }
 c.drawImage(memo.get(key),Math.round(shift)-margin,0);
}
function starField(){
 for(let n=0;n<490;n++){let x=rand()*2160-120,y=rand()*610,r=.3+rand()*1.7;
  e(x,y,r,r,'#d7f0ffb3');if(n%27===0){glow(x,y,24,'#51d9ff',.5);spark(x,y,rand()*8+3,'#ecfbff')}}
}
function cloud(x,y,s,f,light){
 at(x,y,s,0,()=>{
  const pile=[];for(let i=0;i<14;i++){let dx=i*35-200,dy=-75*Math.sin(i/14*pi)-rand()*38,r=25+rand()*53;pile.push([dx,dy,r]);e(dx,dy-3,r,r*.79,light)}
  for(let [a,q,r] of pile)e(a,q+1,r+1,r*.79,f);
  e(15,-40,246,52,f);e(31,-13,332,14,f);
  for(let i=0;i<10;i++){let a=rand()*540-235;e(a,rand()*22-43,rand()*110+42,3+rand()*7,f)}
 })
}
function world(sunset=false,deep=false){
 b(-120,0,2160,H,sunset?grad(0,H,'#162650','#775285','#ff9874','#ffcb86','#9e597c','#283362'):grad(0,H,'#0a1435','#292968','#654f9b','#fa9391','#7f6fb6','#292861'));
 starField();
 const x=sunset?570:1370,y=sunset?422:282,r=sunset?195:151;
 glow(x,y,627,sunset?'#ffbf6a':'#ffb693',.74);glow(x,y,229,'#fa955a',.65);
 at(x,y,1,-.28,()=>{for(const r of [654,665,790,794,1056])e(0,0,r,r*.27,null,'#fff5b534',r===790?5:1.6)});
 for(let i=0;i<3;i++)e(x,y,r+14+i*10,r+14+i*10,null,'#fff5b94c',1.8);
 e(x,y,r,r,grad(y-r,y+r,'#fffde0','#ffda86','#ff896b'));
 c.save();c.clip();for(let j=0;j<20;j++){let a=x+(rand()-.5)*r*2,z=y+(rand()-.55)*r*2,w=rand()*32;e(a,z,w,w*.91,'#ffc07540')}
 for(let j=0;j<9;j++){let z=y+rand()*r;b(x-r,z,2*r,rand()*6,'#ffeeb037')}
 c.restore();
 for(let i=0;i<25;i++){let x=rand()*2140-120,y=rand()*480+114,s=rand()+.45;e(x,y,s*rand()*193,s*4,'#ffe3bd40');e(x-62,y-8,s*rand()*140,s*2,'#ffe3bd52')}
 for(let i=0;i<3;i++)for(let j=0;j<10;j++)cloud(-200+256*j,593+170*i+rand()*136,.62+rand()*.83,(sunset?['#ec917d','#b76183','#62447e']:['#a16a9c','#6959a1','#433c80'])[i],sunset?'#ffdf95':'#ffa49d');
 if(deep)b(-120,0,2160,H,'#061b4680');
}
function tower(x,y,w,h,a,f,distant=false){
 const u=x-w/2,v=y-h,side=w*.28,tint=rand()>.42?'#ffc372':'#69faf1';
 b(u,v,w,h,f);b(u,v,side,h,'#4e71a066');b(u,v,w,2,'#fdb991');
 if(a%3===0){b(x-w*.27,v-w*.25,w*.54,w*.27,f);line([x,v,x,v-w*.95],f,3);e(x,v-w*.95,3,3,'#ffc36b')}
 else if(a%3===1){p([u,v,u+w*.7,v-w*.48,u+w,v-w*.48,u+w,v+1],f);line([u,v,u+w*.7,v-w*.48],tint,1.8)}
 else {b(u-3,v-6,w+6,10,f,3);b(u-3,v-4,w+6,2,tint)}
 const inc=distant?7:10;
 for(let j=7;j<h;j+=inc){
  if(a%4===0&&rand()>.6){b(u+2,v+j,w-5,3,tint+'cc');continue}
  for(let k=4;k<w-2;k+=inc*.87)if(rand()>.51)b(u+k,v+j,inc*.45,inc*.39,tint+(rand()>.3?'ad':'50'))
 }
 if(w>47){b(u+w-7,v+1,4,h-1,'#0a153e80');if(a%2===0)b(u+4,v+5,3,h*.75,'#80e7ff')}
}
function district(x,y,s,kind=0){
 at(x,y,s,0,()=>{
  const body='#172548',edge='#45466f';
  for(let i=0;i<12;i++){
   let x=rand()*510-255,h=36+rand()*121;
   b(x-12,44,24,h,'#1d2242');b(x-10,h+42,18,4,ice);b(x-4,h+56,3,rand()*71,'#49e7ff80')
  }
  for(const a of [-176,176]){
    cyl(a,78,61,60,14,body,'#365071');
    for(let i=0;i<4;i++)e(a,137+i*7,49-i*9,8,'#2cbad3',ink,2);
    glow(a,158,139,'#42dfff',.75);e(a,156,24,5,ice)
  }
  cyl(0,9,258,64,54,body,edge);
  e(0,74,237,42,null,'#53b7cf',4);
  cyl(0,-6,314,49,59,'#292d58','#657095');
  for(let i=0;i<32;i++){
   let a=pi*(i+.1)/32,w=Math.max(2,sin(a)*19),x=cos(a)*313,y=sin(a)*58;
   b(x-w/2,y+5,w,13,'#0b1c3e');b(x-w/2,y+8,w,5,i%6===0?gold:ice);b(x-w/2,y+22,w*.6,14,body)
  }
  cyl(0,-16,321,7,59,ink,'#375479');
  e(0,-13,313,52,null,'#7df1e6',3);
  e(0,-13,288,44,null,'#162e50',8);
  for(let i=0;i<24;i++){
   let a=i%12,x=-234+a*43,y=(i>11?0:-26)+sin(a/11*pi)*20,w=28+rand()*35;
   const h=32+(sin(a/11*pi)*.75+.25)*(55+rand()*163);
   tower(x,y,w,h,i,i>11?'#18294b':'#344374',true)
  }
  at(0,0,1,0,()=>{
   let h=kind===2?396:318;
   p([-68,23,-54,-h+75,-29,-h+42,-20,-h,20,-h,29,-h+42,54,-h+75,68,23],body,ink,4);
   p([-63,21,-50,-h+76,-25,-h+41,-11,-h+32,-26,21],edge);
   for(let i=0;i<9;i++)b(-36,-h+82+i*16,72,5,i%2?ice:'#51759a');
   for(let i=0;i<2;i++)cyl(0,-h+36+i*17,76-i*9,10,9,ink,'#89e9f4');
   line([0,-h,0,-h-99],ink,5);e(0,-h-99,6,6,gold);glow(0,-h-99,31,'#ffb157',.75);
   e(0,-h+2,29,6,'#74fefd');glow(0,-h,60,'#2efffd',.48);
  });
  for(let i=0;i<11;i++){let x=i*44-224;tower(x,13+22*sin(i/10*pi),33,29+rand()*64,i,'#11284d',true)}
 })
}
function skyline(warm=false){
 for(let j=0;j<2;j++){
  const y=warm?655:674;
  for(let i=-3;i<61;i++){let x=i*35,h=42+rand()*156+cos(i*.38)*27;tower(x,y+j*92,22+rand()*47,h,i,j?'#323568':'#665185',true)}
  b(-120,y-83+j*92,2160,291,grad(y-83+j*92,y+207+j*92,'#ca88ab00',warm?'#ec947d':'#9a759d','#7566aa00'));
 }
}
function airwayY(x,l){return 476+l*140+97*Math.sin(x*.00253+l*2)}
function airways(){
 for(let l=0;l<3;l++){let points=[];for(let x=-105;x<2050;x+=16)points.push(x,airwayY(x,l));
  line(points,'#122044',10);line(points,'#5295ae',4);line(points,'#94f3ea',1.5)
 }
}
function traffic(t,shift,n=15){
 for(let i=0;i<n;i++){
 let l=i%3,dir=l===1?-1:1,x=((i*385.9+dir*t*(100+17*(i%4)))%2250+2250)%2250-155;
 let y=airwayY(x,l);line([x+shift,y,x-dir*27+shift,airwayY(x-dir*27,l)],dir<0?'#ffe496':'#68fafa',4);e(x+shift,y,4,3,'#ffffea')
 }
}
function city(t,d){
 let sh=Math.round(d*33);
 layer('nightSky',d*6,()=>world());
 layer('skyline',sh,()=>{skyline();district(970,498,.34);district(1840,349,.38);b(-120,0,2160,H,'#923fa92b');airways()});
 if(!baking)traffic(t,sh);
 layer('turbines',d*56,()=>{district(374,567,1.03,2);district(1521,762,.76);district(931,871,.51);
  cloud(151,978,1.08,'#413d83','#ac91d6');cloud(1822,1010,1.11,'#443e83','#a691d5')});
 layer('lip',d*85,()=>{for(let i=0;i<7;i++)cloud(i*413-163,1165+rand()*67,1.52,'#202658','#8366a7');
   for(let i=0;i<8;i++){tower(i*43-93,1100,58,427-i*38+rand()*78,i,ink);tower(2013-i*49,1100,63,375-i*42+rand()*94,i,ink)}});
}
function glass(x,y,s,warm){
 at(x,y,s,0,()=>{
  const rim=warm?'#ffc76e':'#55b6da',nf=warm?'#ffd88d':'#1c4066';
  e(0,142,221,37,ink);
  p([-166,136,-147,-147,147,-147,166,136],grad(-130,143,'#193d54',nf,'#192a4e'),ink,7);
  for(const side of [-1,1]){b(side*157-14,-137,28,292,'#192139',9,ink,5);b(side*157-11,-129,5,269,'#517593',3)}
  for(let i=0;i<12;i++){let y=i*22-128,r=92+37*sin(i*pi/11);e(0,y,r,19,grad(y-16,y+16,'#44627b',warm?'#ffcb71':'#6dc3cd','#21506d'),ink,4);e(0,y-3,r-4,9,null,rim,2)}
  e(0,-7,61,131,'#1c3c5588',rim,4);e(0,-7,33,78,warm?'#ffecb3':'#31607a',ink,4);
  p([-100,-123,-68,-124,-118,64,-144,65],'#d2ffff42');
  for(let s of [-1,1]){
    cyl(0,s*143-10,206,23,29,'#14223e','#50647b');
    for(let i=0;i<13;i++){let a=(i+.52)*pi/13;b(204*cos(a)-7,28*sin(a)+s*143-5,14,11,i%4===0?gold:'#314360',2)}
    cyl(0,s*177,157,12,22,ink,rim)
  }
 })
}
function beam(x,y,r,t,power){
 if(power<=0)return;
 c.save();c.translate(x,y);const phase=t*1.52;
 c.rotate(.115*sin(phase));c.globalAlpha*=power;
 const z=.4+.6*Math.abs(cos(phase)),s=r/180;
 const w=1950*z;
 for(const d of [1,-1]){
   c.save();c.scale(d,1);
   const g=c.createLinearGradient(0,0,w,0);g.addColorStop(0,'#fffceca0');g.addColorStop(.23,'#fff7b85c');g.addColorStop(1,'#ffcf8500');
   p([0,-51*s,w,-360*s,w,340*s,0,46*s],g);
   p([0,-7*s,w,-62*s,w,23*s,0,13*s],g);c.restore();
 }
 glow(0,0,r*2.7,'#ffb948',.72);glow(0,0,r,'#ffec7f');glow(0,0,r*.58,'#fff8c6');
 spark(0,0,r*(.5+.26*sin(t*4)),'#fffce5');
 c.restore()
}
function lighthouse(x,y,s){
 at(x,y,s,0,()=>{
  p([-203,875,-112,168,112,168,203,875],grad(164,880,'#452e52','#101b35'),ink,12);
  p([-198,855,-109,179,-26,179,-88,861],'#af5d58');p([-86,856,-26,179,34,179,76,856],'#72465c');
  for(let i=0;i<6;i++)b(-34,250+i*108,41,52,'#ffc369',19,ink,7);
  for(let i=0;i<3;i++){cyl(0,342+i*180,153+i*18,23,24,'#172a46','#966867');e(0,364+i*180,158+i*18,28,null,ice,2)}
  p([-198,-159,0,-301,198,-159],ink,ink,8);
  p([-193,-159,0,-293,-65,-150],'#90505a');
  line([0,-255,0,-398],ink,8);e(0,-398,8,8,gold);glow(0,-398,49,'#ffc762');
  glass(0,0,1,true);
  cyl(0,185,256,32,28,'#15203b','#714862');
  for(let a=0;a<tau;a+=.17){line([247*cos(a),185+26*sin(a),247*cos(a),113+26*sin(a)],ink,5)}
  e(0,113,247,26,null,ink,6)
 })
}
function harbor(t,d,power){
 layer('dawn',d*7,()=>world(true));
 layer('islands',d*24,()=>{skyline(true);district(131,571,.67);district(879,628,.47);b(-120,0,2160,H,'#fe985529');
  for(let i=0;i<5;i++)cloud(417*i,974,.98,'#af6785','#ffd58b')});
 const x=1453+Math.round(d*51);
 layer('beacon',d*51,()=>{lighthouse(1453,375,.69);
  cable(1453,521,2040,352,326,ink,7);cable(1453,510,2040,240,371,ink,5);
  for(let i=0;i<13;i++)tower(i*54+1336,1090,65,191+rand()*161,i,ink)});
 beam(x,375,117,t,power);
 layer('dock',d*80,()=>{
  for(let x=-120;x<2104;x+=129){
    line([x,938,x+129,1080,x+258,938],ink,24);
    b(x,790,7,151,ink);e(x+3,787,7,7,gold);glow(x,785,31,'#ffad4d',.87)
  }
  b(-98,800,2130,10,ink);b(-97,874,2140,5,ink);
  b(-120,945,2160,63,ink);b(-120,945,2160,7,'#db8760');
  for(let i=0;i<21;i++)b(i*113-115,964,88,7,i%3===0?ice:'#544768');
  for(let a of [-110,1840]){b(a,720,193,368,ink,9);b(a-14,711,229,32,'#754457',6,ink,6);b(a,719,172,4,gold)}
 })
}
function instrument(x,y,s){
 at(x,y,s,0,()=>{
  b(-147,-106,294,212,'#354467',23,ink,8);
  b(-133,-92,266,184,'#0b1933',17,ink,5);
  for(let i=0;i<5;i++){
   e(-31,-3,14+i*15,14+i*15,null,'#29617a',1.8);
   line([-121,-69+i*31,110,-69+i*31],'#2d5a704a',2);
  }
  line([-114,-3,53,-3],'#397387');line([-31,-86,-31,80],'#397387');
  for(let i=0;i<24;i++)at(-31,-3,1,tau*i/24,()=>line([0,72,0,81],i%4?'#5ea0ae':ice,2));
  p([-31,-3,12,-60,34,-28],'#5bfff748');
  for(let i=0;i<12;i++)e(rand()*93-76,rand()*87-45,3,3,i%4?ice:'#ff8671');
  for(let i=0;i<7;i++)b(68,62-i*21,rand()*32+12,9,i>4?gold:'#73cde5',3);
  glow(-11,-15,123,'#19d8ff',.26)
 })
}
function bridgeFrame(){
 // Color reflected by the bubble in the ship's windshield.
 b(0,0,W,H,grad(0,H,'#03142f77','#253f6b0a','#20518c22','#152f57b0'));
 p([305,36,535,36,23,770,5,734],'#94dbf518');
 p([626,23,656,23,208,685,190,694],'#9cdcff1c');
 p([1395,25,1428,25,932,720,887,750],'#9cdcff0e');
 for(let sign of [1,-1]){
   c.save();if(sign===-1){c.translate(W,0);c.scale(-1,1)}
   function arc(x,y,x1,y1,x2,y2,f,w){c.beginPath();c.moveTo(x,y);c.quadraticCurveTo(x1,y1,x2,y2);finish(null,f,w)}
   arc(632,-78,154,544,261,980,ink,25);arc(632,-78,154,544,261,980,'#438298',9);
   arc(657,-78,177,544,280,980,'#a8fdff5d',4);
   p([0,0,617,0,438,53,270,169,140,324,74,501,43,780,292,850,483,988,969,1013,969,1080,0,1080],ink);
   for(const [color,w] of [[ink,138],['#354368',105],['#11183a',71],['#436388',41],['#75dada',9]])arc(-39,840,15,-42,873,-59,color,w);
   arc(45,881,89,20,873,-12,'#8efaff',7);
   arc(52,881,96,23,881,-4,'#225079',6);
   for(let j=0;j<3;j++){
    at(88+j*108,394-j*155,1,-1.15+j*.24,()=>{
     b(-64,-60,128,121,'#243154',14,ink,7);b(-48,-34,96,45,'#0c1932',5,ink,4);
     for(let i=0;i<5;i++)b(-38+i*16,-21,8,17,i>2?'#516890':gold,2);
     b(-47,26,99,10,'#7ba1b5',4)
    })
   }
   for(let j=0;j<5;j++)cable(4,187+j*62,348,119,76+j*41,j%2?'#24566c':ink,8);
   p([-10,579,103,618,222,757,487,841,537,955,785,1008,1020,1021,1020,1094,-10,1094],'#293953',ink,12);
   p([18,676,247,788,486,853,500,871,255,826,0,709],'#5ecdda');
   p([1,705,332,838,479,883,551,953,709,997,482,1034,1,998],'#0c1834',ink,7);
   at(136,814,.94,.33,()=>instrument(0,0,1));
   at(387,933,.93,.266,()=>{
    b(-86,-44,172,90,'#0f223a',12,ink,6);
    for(let i=0;i<3;i++)for(let j=0;j<5;j++)b(-72+j*30,-31+i*23,22,15,[ice,'#55b6cf','#496286',gold,'#ee7458'][Math.floor(rand()*5)],4);
   });
   p([0,979,227,970,641,1041,892,1057,1010,1170,0,1170],'#10172e',ink,8);
   for(let i=0;i<7;i++)b(24+i*41,1019+i*2,28,21,i%4===0?'#ec7869':'#324459',5);
   glow(153,774,279,'#1572b7',.36);
   c.restore()
 }
 p([473,0,553,58,787,82,831,117,1089,117,1133,82,1367,58,1447,0],'#263a60',ink,11);
 p([547,0,594,38,800,54,834,88,1086,88,1120,54,1326,38,1373,0],ink);
 b(840,52,240,26,'#2d4863',10);
 for(let i=0;i<17;i++)b(853+i*13,57,7,15,i%3?ice:'#295572',3);
 b(790,-3,340,29,'#294662',12);b(810,14,300,8,'#78f2fb',3);
 for(let i of [623,1258])b(i,16,40,17,gold,6);
 glow(960,4,284,'#41f3ff',.26);
}
function bridge(t,d){
 const pan=Math.sin(t*.16);
 layer('bridgeView',d*25+pan*39,()=>{world(false,true);skyline();district(1430,528,.49);district(258,584,.39);b(-120,0,2160,H,'#08285445')});
 if(!baking)for(let i=0;i<23;i++){
  const x=2250-(i*127+t*(83+i*3))%2240,y=190+((i*437)%576);
  line([x,y,x+12+(.7*i),y-2],'#8efbff88',1.8);
 }
 layer('canopy',0,bridgeFrame,0);
 if(!baking)for(let x of [136,1784]){
  const a=t*1.7+x;line([x,811,x+45*sin(a),811+45*cos(a)],ice,2.4)
 }
}
function stationBack(){
 b(-120,0,2160,H,grad(0,985,'#07112a','#1a3055','#265573','#142943','#172344'));
 for(let i=0;i<20;i++)b(i*113-132,0,11,811,'#14223e');
 for(let i=0;i<3;i++){b(-120,251+i*182,2160,22,'#14203a');b(-120,251+i*182,2160,3,'#417394')}
 for(let a of [354,1566]){
  b(a-136,122,272,596,'#3e5b7a',136,ink,14);
  b(a-112,145,224,550,grad(179,693,'#334077','#ffaa84','#f0a2b3','#253256'),111,ink,9);
  c.save();c.clip();e(a,364,214,11,'#ffd9a144');e(a,332,153,4,'#fff6bd5d');
  for(let i=0;i<11;i++)tower(a-120+i*24,724,26,121+rand()*138,i,'#2c3763',true);
  c.restore(); b(a-6,139,12,567,ink);
  for(let i=0;i<3;i++)b(a-116,268+i*152,230,12,ink);
  glow(a,420,346,'#ffa171',.35)
 }
 // Circular maintenance hatch, gear teeth and crane ribs.
 for(let [r,f] of [[505,ink],[475,'#24416a'],[440,'#132645'],[413,'#264667'],[375,'#142846'],[323,'#223b5c'],[275,'#0e203b']])e(960,436,r,r,f,ink,7);
 for(let i=0;i<72;i++)at(960,436,1,tau*i/72,()=>{
  b(-8,444,16,27,i%3===0?'#81c9cc':'#0e1d39',4);
  if(i%4===0){b(-21,369,42,38,'#304f71',7,ink,4);e(0,388,6,6,'#7d95a2')}
  if(i%2===0)b(-8,302,16,30,'#142241');
 });
 e(960,436,343,343,null,'#427e98',7);
 for(let x of [-89,642,1242,1820]){
   b(x,0,107,768,ink,12);b(x+8,0,64,768,'#2c4260');b(x+55,0,13,768,'#497492');
   for(let i=0;i<4;i++){b(x-3,i*175+64,114,49,'#2c4760',11,ink,5);b(x+12,i*175+75,80,7,'#7292a1')}
 }
 for(let sign of [1,-1]){
  c.save();if(sign<0){c.translate(W,0);c.scale(-1,1)}
  for(let i=0;i<6;i++)cable(-36,179+i*40,735,-58,211-i*63,i===4?'#99454e':ink,i===1?13:7);
  for(let i=0;i<4;i++){let x=i*38+51;b(x,0,36,764,i===1?'#824756':'#294561',14,ink,6);b(x+7,0,5,764,i===1?'#e98d67':'#47839b')}
  for(let y of [162,213,388,649])b(0,y,229,37,'#385777',7,ink,7);
  for(let i=0;i<4;i++){
   const x=44+i*149;
   b(x,555,8,232,ink);e(x+4,555,7,7,ice)
  }
  b(-120,567,850,9,ink);b(-120,624,850,7,ink);
  p([-110,714,717,714,790,829,-110,829],'#25435e',ink,7);
  b(-120,744,817,37,ink);b(-120,736,817,8,'#68bbc6');
  for(let i=0;i<17;i++)b(i*44,757,26,8,i%3===0?gold:'#28425f');
  c.restore()
 }
 // Seamed floor in perspective.
 b(-120,822,2160,278,grad(822,1080,'#426785','#213753','#0e1931'));
 for(let i=0;i<22;i++)line([960+(i-11)*120,818,960+(i-11)*305,1092],ink,4);
 for(let y of [828,865,927,1028]){b(-120,y,2160,6,ink);b(-120,y+6,2160,3,'#6cb0c06b')}
 e(960,911,670,96,'#141e38',ink,6);e(960,908,589,71,'#294562','#4b8797',5);e(960,904,512,54,'#192e48');
 // Soft grazing light.
 for(let a of [354,1566]){
   let sign=Math.sign(960-a);p([a-91,264,a+91,264,a+sign*682+192,1033,a+sign*682-201,1033],grad(264,1033,'#ffb58524','#ffae7600'))
 }
}
function stationFront(){
 cyl(960,748,344,81,61,'#12203a','#4a7387');cyl(960,704,278,55,47,'#1b334d','#346c80');
 cyl(960,572,236,117,39,'#25405d','#5896a4');
 for(let i=0;i<13;i++)b(960+225*cos((i+.58)*pi/13)-10,630+sin(i*pi/13)*29,18,42,'#12223e',5);
 for(let i=0;i<14;i++){let a=pi*(i+.54)/14;b(960+339*cos(a)-14,764+sin(a)*61,28,15,i%3?ice:gold,3)}
 for(let y of [647,662])e(960,y,243,38,null,ink,8);
 cyl(960,-64,122,305,20,'#253950','#487893');
 for(let x=861;x<1073;x+=31)b(x,0,17,212,ink);
 for(let y of [111,151,192])cyl(960,y,155,15,23,ink,'#49647e');
 for(let a of [-1,1]){
  let x=960+a*252;
  b(x-27,142,54,569,'#1c3550',19,ink,8);b(x-20,157,8,532,'#54869b',4);
  for(let y of [155,222,532,593,653]){b(x-37,y,74,42,'#345476',8,ink,6);b(x-21,y+12,42,8,'#7cabc4',3)}
  b(x-12,309,24,183,ink,8);
  for(let j=0;j<6;j++)b(x-7,321+j*28,14,20,j<3?'#3a6381':ice,5)
 }
 glass(960,413,1,false);
 // Left and right control bays hide the seam to the front of the stage.
 for(let sign of [1,-1]){
  c.save();if(sign<0){c.translate(W,0);c.scale(-1,1)}
  p([-120,615,152,615,306,841,306,1099,-130,1099],'#101d37',ink,10);
  p([-120,605,168,605,321,842,-130,842],'#294763',ink,10);
  p([-120,619,155,619,283,818,-120,818],'#14243e',ink,6);
  for(let i=0;i<4;i++)for(let j=0;j<4;j++)b(-17+43*i+j*13,649+j*41,30,21,[ice,'#4185a8','#3b5978',gold][Math.floor(rand()*4)],5);
  b(-44,870,306,31,'#293a57',8);b(-24,877,252,4,'#467080');
  for(let i=0;i<7;i++)b(-22+i*40,929,16,125,'#243653',7);
  at(106,496,.71,-.06,()=>instrument(0,0,1));
  c.restore()
 }
}
function station(t,d,power){
 layer('vault',d*19,stationBack);
 const x=960+Math.round(d*51);
 layer('fresnel',d*51,stationFront);
 if(baking)return;
 stationMotion(t,d,power,x)
}
function stationMotion(t,d,power,x){
 if(power>.01)beam(x,410,221,t,power);
 else {e(x,407,12,51,'#7ae6ff48');glow(x,408,94,'#57d2ff',.18+.064*Math.sin(t*3))}
 for(let i=0;i<29;i++){
  const y=828-(i*39+t*(12+i%7))%777;
  e(196+(i*243)%1520+20*Math.sin(i+t*.6)+d*70,y,1+i%3,1+i%3,'#ffe9b354')
 }
}
function tunnelBack(){
 b(-120,0,2160,H,'#0d1533');
 at(960,541,1,0,()=>{
  glow(0,0,912,'#3a3188');
  for(let i=0;i<28;i++){
   at(0,0,1,tau*i/28,()=>{
    p([-101,1170,-12,110,12,110,101,1170],i%5===0?'#2b71aa':'#191f52',ink,4);
    line([-86,1180,-6,111],i%3?'#2b638f':'#52e4ee',4);
    if(i%3===0){p([-39,1140,-10,165,10,165,39,1140],i%2?'#6388e1':'#00e0f8');line([0,1140,0,156],ice,9)}
    for(let j=0;j<5;j++){let z=rand()*1041;line([-z*.074,z,z*.074,z],i%2?'#495d9977':'#4cccf344',3)}
   })
  }
  for(let i=0;i<10;i++){let r=72*Math.pow(1.34,i);e(0,0,r,r,null,'#0c112d99',r*.024)}
  glow(0,0,526,'#2a9ce4');glow(0,0,174,'#9bfff2');e(0,0,55,55,'#ddfffb');
 })
}
function tunnel(t,d){
 const offset=Math.round(d*58);
 layer('conduit',offset,tunnelBack);
 at(960+offset,541,1,t*.438,()=>{
  for(let i=0;i<6;i++){
   const u=(i/6+t*.247)%1,r=68*Math.pow(17,u),wire=i%3?'#69f5ff':'#ffb695';
   e(0,0,r,r,null,'#0f153ecc',r*.073);
   e(0,0,r*.98,r*.98,null,wire,r*.011);
   for(let j=0;j<8;j++){
    const a=pi*j/4+i*.6; c.beginPath();c.arc(0,0,r,a,a+.134);finish(null,j%3?wire:'#fff4d3',r*.045)
   }
  }
  for(let i=0;i<45;i++){
   let u=(i*.107+t*(.63+.13*(i%4)))%1,r=49*Math.pow(24,u),x=cos(i*8)*r,y=sin(i*8)*r;
   line([x,y,x*1.3,y*1.3],i%6?'#c2fffe99':'#ffd893',.7+u*3)
  }
 });
}
function alarm(t,panic){
 if(panic<.01)return;
 c.save();c.globalAlpha*=panic*(.59+.4*Math.sin(t*5.2));
 const g=grad(0,361,'#ff2b4395','#f21c3021','#ff273500');b(0,0,W,361,g);
 for(let x of [177,1743]){glow(x,71,249,'#ff2840',.87);glow(x,71,108,'#ff764d');b(x-47,63,94,14,'#ffe3bd',7)}
 c.restore()
}
// One baked painting per location cuts compositing work on CPU-only machines.
// Moving particles, traffic, lens light and cockpit sweeps remain independent.
function fast(id,t,d,power){
 const sh=Math.round(d*(id==='bridge'?14:51));
 layer('flat-'+id,sh,()=>{
  baking=true;
  try{
   if(id==='station')station(0,0,0);
   if(id==='city')city(0,0);
   if(id==='harbor')harbor(0,0,0);
   if(id==='bridge'){
    // Extend the dark frame to allow a slight ship bob in a tight two-shot.
    b(-20,0,1960,1080,ink);
    bridge(0,0);b(-20,0,20,1080,ink);b(1920,0,20,1080,ink)
   }
  }finally{baking=false}
 },id==='bridge'?16:56);
 if(id==='station')stationMotion(t,d,power,960+sh);
 if(id==='harbor')beam(1453+sh,375,117,t,power);
 if(id==='city'){
  c.save();c.beginPath();
  for(const [x,y,w,h] of [[106,698,462,147],[713,307,513,319],[1109,599,144,167],[1787,312,166,345]])c.rect(x+sh,y,w,h);
  c.clip();traffic(t,sh,24);c.restore();
  for(let i=0;i<23;i++){
   let x=(i*339+t*(29+i))%2210-135+d*74,y=60+i%6*56+7*sin(t*1.1+i);
   line([x,y,x+14,y],i%4?'#bcb8fa89':'#ffe99fa4',1.8);
  }
  for(const [x,y] of [[374,55],[1519,446],[930,662]]){
   let r=9+6*sin(5*t+x);spark(x+sh,y,r,'#ffd9a1')
  }
 }
 if(id==='bridge'){
  for(let i=0;i<19;i++){
   let x=830-(i*158+t*(49+i*7))%1660+960+sh+d*62,y=197+((i*437)%509);
   if(((x-960)/658)**2+((y-536)/419)**2<1)line([x,y,x+16+.7*i,y-2],'#9fe7ff8c',1.9)
  }
  for(let x of [136,1784]){
   const a=t*1.7+x;line([x+sh,811,x+45*sin(a)+sh,811+45*cos(a)],ice,2.4)
  }
 }
}
function drawSet(ctx,id,t,opt={}){
 const previous=c;c=ctx;c.save();c.lineJoin='round';c.lineCap='round';
 const d=Math.min(1,Math.max(-1,opt.drift||0)),power=opt.power??(id==='harbor'?1:0);
 try{
  if(!opt.layers&&['station','city','bridge','harbor'].includes(id))fast(id,t,d,power);
  else switch(id){
   case 'city':city(t,d);break; case 'bridge':bridge(t,d);break; case 'station':station(t,d,power);break;
   case 'tunnel':tunnel(t,d);break; case 'harbor':harbor(t,d,power);break;
   default:throw new Error('Unknown set '+id)
  }
  alarm(t,opt.panic||0)
 }finally{c.restore();c=previous}
}
module.exports={drawSet}
