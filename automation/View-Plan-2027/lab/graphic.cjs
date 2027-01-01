const fs=require('fs'),{createCanvas,GlobalFonts,Path2D}=require('@napi-rs/canvas');
for(const [alias,path] of Object.entries({B:'space-grotesk/SpaceGrotesk_700Bold',M:'dm-mono/DMMono_400Regular',S:'dm-sans/DMSans_700Bold',C:'caveat/Caveat_700Bold',I:'inter/Inter_400Regular',D:'barlow-condensed/BarlowCondensed_700Bold',F:'barlow-condensed/BarlowCondensed_700Bold_Italic'}))GlobalFonts.registerFromPath((process.env.FONT_ROOT||'/usr/share/fonts/truetype/artifacts/')+path+'.ttf',alias);
const fps=24,W=1920,H=1080,can=createCanvas(W,H),end=24;
let g=can.getContext('2d'),t,T,k,title,u,d,m,si,beats,theme,BG={},A;
const N='#0c1024',K='#161936',Y='#ffcf43',U='#95f6e8',G='#48edac',L='#aa9bff',B='#83caff',P='#ff735e',WHT='#fff9eb',WT='#fffdf8',GREY='#b4c3da',INK='#191d38',PI=Math.PI;
const pad=i=>String(i).padStart(2,'0'),cf=q=>Math.max(0,Math.min(1,q)),E=q=>cf(q)**2*(3-2*cf(q)),O=q=>1-(1-cf(q))**3,X=q=>1+2.6*(cf(q)-1)**3+1.6*(cf(q)-1)**2, mix=(a,b,f)=>a+(b-a)*f, s=Math.sin,c=Math.cos,rand=i=>Math.abs(s(i*842.998)*8321)%1;
function at(i,f=0){let l=beats[Math.min(i,beats.length-1)];return l[1]-m[2]+f*(l[2]-l[1])}
function anim(start=0,len=.45){return E((t-start)/len)}
function fl(a,fn){if(a<=0)return;g.save();g.globalAlpha*=cf(a);fn();g.restore()}
function tr(x,y,z,r,fn){g.save();g.translate(x,y);if(z!==1)g.scale(z,z);if(r)g.rotate(r);fn();g.restore()}
function pop(x,y,a,fn,z=1,r=0){let f=cf((t-a)/.45);fl(f*2,()=>tr(x,y+47*(1-O(f)),z*(.75+.25*X(f)),r+(1-f)*.09,fn))}
function slam(x,y,a,fn,z=1,r=0){let f=cf((t-a)/.28);fl(f*2,()=>tr(x,y,z*(2.5-1.5*X(f)),r-(1-f)*.13,fn))}
function finish(fill,b,w=4,path){if(fill){g.fillStyle=fill;path?g.fill(path):g.fill()}if(b){g.strokeStyle=b;g.lineWidth=w;path?g.stroke(path):g.stroke()}}
function p(str,fill,b,w){finish(fill,b,w,new Path2D(str))}
function rect(x,y,w,h,r,fill,b,z){if(w<=0||h<=0)return;g.beginPath();g.roundRect(x,y,w,h,Math.min(r,w/2,h/2));finish(fill,b,z)}
function ln(x,y,x1,y1,color,w=4){g.beginPath();g.moveTo(x,y);g.lineTo(x1,y1);finish(null,color,w)}
function oval(x,y,r,h,fill,b,w=4,angle=0){if(r<=0||h<=0)return;g.beginPath();g.ellipse(x,y,r,h,angle,0,PI*2);finish(fill,b,w)}
function dot(x,y,r,fill,b,w=4){oval(x,y,r,r,fill,b,w)}
function grad(x,y,x1,y1,...colors){let a=g.createLinearGradient(x,y,x1,y1);colors.forEach((v,i)=>a.addColorStop(i/(colors.length-1),v));return a}
function glow(x,y,r,col){let a=g.createRadialGradient(x,y,.1,x,y,r);a.addColorStop(0,col);a.addColorStop(1,col.slice(0,7)+'00');rect(x-r,y-r,r*2,r*2,0,a)}
function text(str,x,y,z=36,col=WT,f='B',align='center',w=1510,border=null,th=5){
 str=String(str);g.font=z+'px '+f;g.textAlign=align;g.textBaseline='middle';let width=g.measureText(str).width;if(width>w){z=z*w/width;g.font=z+'px '+f}
 if(border){g.lineWidth=th;g.strokeStyle=border;g.strokeText(str,x,y)}
 g.fillStyle=col;g.fillText(str,x,y);return Math.min(w,width)
}
function tag(str,x,y,width,col=Y,fg=N,h=54,z=28,f='B',r=10){rect(x-width/2,y-h/2,width,h,r,col);text(str,x,y-1,z,fg,f,'center',width-26)}
function paperbox(x,y,w,h,color,rad=17){rect(x+5,y+11,w,h,rad,'#050818c2');rect(x,y,w,h,rad,color,N,5)}
function hit(x,y,z,col){tr(x,y,z,0,()=>p('M-16 -1L-5 11 17 -13',null,col,8))}
function miss(x,y,z,col){ln(x-13*z,y-13*z,x+13*z,y+13*z,col,z*8);ln(x+13*z,y-13*z,x-13*z,y+13*z,col,z*8)}
function spark(x,y,z,col=Y,r=0){tr(x,y,z,r,()=>p('M0 -34Q4 -4 25 0Q4 4 0 34Q-4 4 -25 0Q-4 -4 0 -34Z',col))}
function badge(name,x,y,width,color=Y,size=46,rot=-.05){
 tr(x,y,1,rot,()=>{rect(-width/2+4,-33,width,82,9,N);rect(-width/2,-40,width,82,7,color,N,4);rect(-width/2+8,-32,width-16,65,4,null,N,2.4);text(name,0,-1,size,N,'D','center',width-30)})
}
function outline(txt,x,y,size,color=Y,align='left',w=800,f='D'){
 text(txt,x+6,y+9,size,N,f,align,w,N,10);text(txt,x,y,size,color,f,align,w,N,7)
}
function rays(x,y,r,col=Y,rot=0){tr(x,y,r,rot,()=>{for(let j=-1;j<2;j++)tr(0,0,1,j*.5,()=>p('M-4 -31L-8 -82 7 -85 4 -32Z',col,N,2))})}
function burst(x,y,delay,col=Y){
 let f=cf((t-delay)/.88);if(!f||f==1)return;fl(1-f**2,()=>{for(let i=0;i<15;i++){let r=70+O(f)*(80+110*rand(i+11)),a=2*PI*i/15;tr(x+c(a)*r,y+s(a)*r+60*f**2,1-f*.6,a+f*3,()=>rect(-5,-14,10,26,2,[col,WT,G,L][i%4]))}})
}
function arrow(x,y,x1,y1,progress=1,col=Y,wt=6){
 let f=cf(progress);if(!f)return;tr(x,y,1,Math.atan2(y1-y,x1-x),()=>{let h=Math.hypot(x1-x,y1-y)*f;ln(0,0,h,0,col,wt);ln(h-17,-14,h,0,col,wt);ln(h-17,14,h,0,col,wt);if(f==1){dot((t*.8%1)*h,0,wt+1,WT)}})
}
function backdrop(theme){
 let cold=theme==='night',hot=theme==='rose',desk=theme==='desk',blue=theme==='sea';
 const cols=cold?['#122548','#0b1638','#090d25']:hot?['#6f2640','#3d1a37','#140f26']:blue?['#155263','#0b2d49','#07142a']:desk?['#482d42','#27213e','#191531']:['#432f79','#201e4a','#0d122c'];
 let gr=grad(0,0,0,900,...cols);rect(0,0,1600,900,0,gr);
 if(cold||hot||blue){
  glow(1280,380,690,blue?'#2ba79999':hot?'#ff8b466e':'#4456ee9e');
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
function back(theme){
 if(!BG[theme]){let tmp=g,cw=createCanvas(W,H);g=cw.getContext('2d');g.scale(W/1600,H/900);backdrop(theme);BG[theme]=cw;g=tmp}
 g.save();g.resetTransform();g.drawImage(BG[theme],0,0);g.restore()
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
  let wave=mode=='wave'||mood=='joy';ln(104,144,157,wave?80:157,N,47);ln(104,144,157,wave?80:157,Y,35);hand(154,wave?68+10*s(7*T):157,1.08,wave?.4*s(T*7):.8)
  tr(0,-13+bob*.3,1,rot,()=>{
   rect(-210,-57,420,120,49,grad(0,-52,0,52,'#ffea9c','#ff8433','#aa3e2e'),N,9)
   rect(-182,-127,364,238,93,grad(-90,-119,130,130,'#fffcdd','#ffca45','#ed7937'),N,9)
   rect(-155,-86,310,167,68,N,'#ce5826',6)
   rect(-143,-74,286,141,56,grad(0,-103,0,63,'#305575','#101d37','#13142a'),'#ffecab',3)
   p('M-136 -16Q-126 -68 -85 -67L16 -67L-12 -40L-136 4Z','#b6ecff13')
   let blink=(Math.abs((T+.7)%3.07-1.53)<.066);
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
  if(mode=='glass'){let scan=s(T*2.7);glass(-160+scan*13,18+scan*14,.995,-.22+scan*.08);text('?',-160+scan*13,18+scan*14,81,WHT,'B')}
  if(mood==='panic'){rays(183,-112,.88,P,.76)}
 })
}
function file(x,y,z,id,label,clue='',col=Y,rot=0,mood='ask'){
 tr(x,y,z,rot,()=>{
  p('M-159 -179Q-159 -198 -135 -198L90 -198L163 -123L163 184Q163 203 140 203L-134 203Q-159 203 -159 178Z',grad(-120,-173,130,206,'#fffae5','#fffdf8','#f1dcbe'),N,7)
  p('M88 -196L89 -124Q88 -113 103 -115L161 -122Z',col,N,5)
  tag(id,-89,-148,93,col,N,51,29,'M')
  text(label,0,-66,46,INK,'B','center',285)
  if(!clue){
   for(let j of [-1,1]){oval(j*54,25,11,mood=='joy'?9:20,INK);oval(j*71,48,16,6,'#ff917c');if(mood=='sus')ln(j*33,-1,j*69,-11,N,6)}
   if(mood=='joy')p('M-17 42Q0 68 17 42',null,N,5);else if(mood=='sus')ln(-15,50,12,44,N,6);else oval(0,42,8,11,null,N,4)
  }else{
   rect(-140,-7,280,75,7,col);text(clue,0,31,34,INK,'S','center',264)
  }
  for(let i=0;i<3;i++)rect(-129,98+28*i,[233,256,184][i],10,5,'#c4b8aa')
 })
}
function frame(secs){
 T=secs;
 si=T<5?0:T<11?1:T<16?2:3;
 t=T-[0,5,11,16][si];
 g.setTransform(W/1600,0,0,H/900,0,0); g.lineCap='round';g.lineJoin='round';
 back(['night','violet','rose','sea'][si]);
 tag('CASE B',142,73,170,Y,N,50,31,'D');
 text('CONFIGMAP   /   PYTHON LAB',259,73,28,WT,'M','left');
 text('MOHAMED ALI GHOUMA   •   DEVOPS ENGINEER',1538,73,26,WT,'D','right');
 function banner(txt,color=Y){outline(txt,72,190,103,color,'left',1432)}
 function bar(txt,c=Y){text(txt,808,791,54,c,'B','center',1460,N,7)}
 switch(si){
  case 0:
   banner('THE APP STILL SAYS BLUE');
   byte(1280,491,.91,'ask',.07,'glass',-1)
   pop(298,478,-.4,()=>file(0,0,1.00,'01','ConfigMap','CORAL','#ff846e',-.055));
   pop(792,484,.36,()=>file(0,0,1.00,'02','App output','BLUE',B,.059));
   arrow(490,476,593,476,anim(.87,.75));
   fl(anim(1.38),()=>bar('Which runbook page applies?'));
   break;
  case 1:
   banner('PAGE ONE WINS ON WORDS');
   pop(535,464,-.2,()=>{
    paperbox(-456,-186,912,372,WHT,19);
    tag('p.1',-353,-124,126,N,WHT,64,37,'M');
    text('7 shared terms',392,-126,39,N,'M','right');
    ln(-390,-72,390,-72,'#b8b2ad',3);
    rect(-397,-25,798*anim(.85,.96),66,5,Y);
    text('A full ConfigMap volume eventually',-382,6,43,N,'B','left',760);
    text('receives the changed value.',-382,84,43,N,'B','left');
   },1,-.027)
   byte(1271,479,.94,'sus',-.07,'glass',-.82);
   fl(anim(2.07),()=>bar('Real quote. Right workload?',WT))
   break;
  case 2:
   banner('ONE FIELD CHANGES THE ANSWER',WHT);
   pop(537,464,-.24,()=>{
     paperbox(-456,-186,912,372,N,19);
     text('env:',-376,-109,52,Y,'M','left');
     text('- name: COLOR',-330,-38,46,WT,'M','left');
     text('valueFrom:',-260,34,46,WT,'M','left');
     rect(-209,75,646*anim(.88,.52),64,4,P);
     text('configMapKeyRef: ...',-190,104,48,t<1.37?WT:N,'M','left')
   })
   byte(1288,483,.90,'panic',-.09,'hands',-.9)
   fl(anim(1.6),()=>bar('An environment variable!',Y))
   break;
  case 3:
   banner('PAGE TWO FITS THE CASE',U);
   pop(535,464,-.22,()=>{
    paperbox(-456,-186,912,372,WHT,19);
    tag('p.2',-353,-124,126,N,WHT,64,37,'M');
    text('env   /   update',392,-126,39,N,'M','right');
    ln(-390,-72,390,-72,'#b8b2ad',3);
    rect(-400,58,760*anim(.75,.85),64,7,G);
    text('A ConfigMap edit leaves the existing',-382,6,43,N,'B','left',779);
    text('process environment unchanged.',-382,88,43,N,'B','left',758);
   },1,.013)
   byte(1289,476,.92,'joy',.05,'hands',-.9)
   fl(anim(2),()=>bar('Check how the Pod gets its value.',U))
   burst(1468,282,2.1,U);
   break;
 }
 if(si>0&&t<.22){let v=O(t/.22);tr(2070*v-66,0,1,.087,()=>{rect(-235,0,201,931,0,Y);rect(-9,0,18,941,0,P)})}
}
if(process.argv[2]==='probe'){for(const i of [3,9,15,20]){frame(i); fs.writeFileSync('still'+i+'.png',can.toBuffer('image/png'))}}
else (async()=>{for(let i=0;i<end*fps;i++){frame(i/fps);if(!process.stdout.write(can.data()))await new Promise(r=>process.stdout.once('drain',r))}})()
