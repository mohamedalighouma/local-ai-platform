'use strict';
const fs=require('node:fs'),{drawSet}=require('./sets.cjs'),{drawActor}=require('./cast.cjs');
const {kit,sat,ease,pulse,ink,aqua,red,gold,snow}=require('./props.cjs');
const {sin,cos,PI}=Math;
const names={R:'Rin',P:'Pip',S:'Sol',L:'Luma'};
const shots=fs.readFileSync('shots.txt','utf8').trim().split(/\r?\n/).map((line,i)=>{
 let [t,set,key,cast,z,action]=line.split('|');
 return {i,t:+t,set,key,z:+z,action,actors:cast?cast.split(',').map(p=>{let [id,x,y,s,pose,mood]=p.split(' ');return {id:names[id],x:+x,y:+y,s:+s,pose,mood}}):[]}
});
shots.forEach((s,i)=>s.end=shots[i+1]?.t??300);
const cues=require('./audio/cues.json'),lips=require('./work/lips.json');
const panels={
 alert:[1314,'PROMETHEUS','Container restarts','beacon  /  5 min',red],
 route:[596,'KESTREL  /  COURSE','Node Nine','NARROW PASSAGE',gold],
 heat:[1303,'THERMAL SCAN','96°C','Source unknown',red],
 event:[1273,'POD EVENTS','BackOff','Restarting failed container',gold],
 wait:[619,'CrashLoopBackOff','Retry delay','Longer after each failure',gold],
 logs:[1268,'BEACON  /  LOGS','--previous','Last container instance',aqua],
 bad:[1260,'STARTUP  /  EXIT 1','808O','Invalid port',red],
 guess:[630,'PORT','808O','Four digits?',gold],
 letter:[1280,'INVALID PORT','808O','Last character is a letter',red],
 diff:[616,'LAST GOOD  /  PORT','8080','All four are digits',aqua],
 lock:[623,'LUMA  /  PERMISSIONS','Read only','Cluster writes denied',gold],
 patch:[1283,'PROPOSED  /  PORT','8080','Deployment template',aqua],
 test:[604,'ISOLATED TEST','Starting…','Same image  /  port 8080',gold],
 pass:[1292,'ISOLATED TEST','HTTP 200','GET /healthz',aqua],
 review:[611,'GIT  /  REVIEW','808O → 8080','PORT  /  one edit',gold],
 approve:[590,'RIN  /  REVIEW','Approved','Merge to Git',aqua],
 sync:[1268,'GITOPS','Syncing','Git     →     Deployment',aqua],
 monitor:[617,'5 MINUTES LATER','0 new restarts','Prometheus  /  beacon',aqua],
 deep:[1288,'SIGNAL ORIGIN','Below the city','Return path unknown',gold],
 zero:[616,'UNMAPPED DISTRICT','NODE  0','No records found',red]
};
function frame(c,n){
 let t=n/24,s=shots.find(a=>t<a.end),k=s.key,d=t-s.t,u=d/(s.end-s.t),e=ease(u),alt=s.i%2?1:-1;
 const {at,dot,glow,box,text,path,ship,ferry,rocks,toast}=kit(c);
 c.save();c.lineCap='round';c.lineJoin='round';
 let z=s.z>1?1.013+(s.z-1)*e:1.014+(1-s.z)*(1-e);
 let bank=k==='bank'?-.062*sin(PI*u):k==='dodge'?.096*sin(PI*u):0;
 let shock=[4,8.48,70.15,85.94,97.13,244].reduce((r,x)=>r+Math.max(0,1-Math.abs(t-x)*2.1),0);
 z+=Math.abs(bank)*1.8+.036*shock;
 c.translate(960+alt*(z-1)*323*(e-.5)+shock*14*sin(t*53),540+shock*12*sin(t*47)-(z-1)*42*sin(u*PI));
 c.rotate(bank);c.scale(z,z);c.translate(-960,-540);
 const power=t<3.99?.44+.4*sin(5*t):t<9?.52*ease(1-Math.abs(t-7.72)*2.5):k==='retry'?.74*ease(1-Math.abs(t-85.62)*2.2):ease((t-243.6)/1.93);
 let panic=t<8.6?1:t>26.88&&t<51.6?.46:t>69.75&&t<72?.7:t>202&&t<208?.73:0;
 drawSet(c,s.set,t,{panic,power,drift:.37*sin(t*.4)+.48*alt*(u-.5),layers:process.env.MS_LAYERS==='1'});
 function shade(color){c.fillStyle=color;c.fillRect(0,0,1920,1080)}
 if(s.actors.length)shade(k==='wish'||k==='lonely'||k==='who'?'#060d29a1':'#07153346');
 if(k==='hazard'||k==='danger'){
  shade('#15133064');rocks(t);
  let x=k==='hazard'?1401-439*u:877-288*u;
  at(x,416+55*u+9*sin(t*2),1.11+.28*u,.05+.08*sin(t*1.35),()=>{c.scale(-1,1);ferry(t,0)});
  at(1085-190*u,818-51*u+13*sin(3*t),1,-.12,()=>{box(-20,-112,40,164,9,'#db7355',ink,6);box(-39,-42,78,69,14,red,ink);dot(0,-111,20,gold);glow(0,-111,98,'#ff5533',.66+.22*sin(t*6))});
 }
 if(k==='fly'||k==='lift'){
  let a=k==='fly';at(-630+3190*u,(a?702:261)+(a?-269:408)*u+83*sin(u*PI*2),.53+1.01*sin(u*PI),(a?-.12:.19)+.18*cos(6*u),()=>ship(t,.72*sin(PI*2*u)));
  for(let i=0;i<4;i++){let x=2350-2700*((u*1.2+i*.27)%1);path([[x,1160],[x+101,928-i*27],[x+174,1122]],'#152441',ink,7)}
 }
 if(k==='flight'||k==='dodge'){
  const fast=k==='dodge',a=fast?6.6:4.7;
  at(959+345*sin(a*u-1),518+167*sin(5.5*u),fast?1.13-.9*e:.62+.46*e,.34*cos(6*u),()=>ship(t,sin(6*u)));
  for(let j=0;j<2;j++){let off=(fast?1-e:e)*215;at(0,j?1080:0,1,0,()=>{if(j)c.scale(1,-1);box(0,-55,1920,115+off,4,'#132039',ink);box(0,23+off,1920,13,5,red);for(let i=0;i<26;i++)box(i*86-120*(u*7%1),off+2,49,10,4,gold)})}
 }
 if(k==='title'){
  shade('#080f2b89');let entry=ease(d/.62);
  at(960,501+(1-entry)*90,.9+.1*entry+.025*u,0,()=>{
   text('THE  KUBERNETES',0,-210,91,aqua,17);
   text('ADVENTURES',0,-72,166,gold,25);
   text('JOURNEY INTO THE AI CLUSTER',0,61,44,snow,10);
   if(d>.88){box(-585,155,1170,108,54,'#111831eb',gold,4);text('01    The CrashLoopBackOff Mystery',0,210,51,snow)}
   text('Created by Mohamed Ali Ghouma',0,354,36,snow,7);
  })
 }
 if(k==='go'||k==='bank'||k==='launch'){
  let offset=k==='go'?ease(d/1.12):.94;
  at(k==='go'?1115:879,1001,1,0,()=>{
   box(-475,-67,950,217,47,'#16274b',ink,11);
   for(let j=0;j<12;j++)box(-414+j*69,-28,48,14,7,j<offset*12?aqua:'#3b5978');
   at(0,31,1,offset*1.07-.66,()=>{box(-24,-198,48,220,16,'#637897',ink,6);box(-72,-203,144,61,24,red,ink,9);box(-48,-195,84,12,6,snow)})
  })
 }
 if(k==='call'||k==='pulse'||k==='ping'||k==='echo'){
  let x=k==='call'?489:k==='echo'?605:k==='pulse'?559:987,y=k==='echo'?731:k==='call'?540:458;
  let p=pulse(t-({call:17.6,pulse:31.75,ping:30.3,echo:277.87}[k]));
  let r=k==='ping'?51:102;
  glow(x,y,r*(1.9+p*1.3),'#79ffe8',.44+p*.56);
  for(let j=0;j<3;j++){let v=(t*.63+j/3)%1;c.save();c.globalAlpha=.75*(1-v);dot(x,y,r*(.35+v*1.67),null,aqua,5);c.restore()}
  for(let j=-1;j<2;j++)dot(x+j*r*.46,y,r*(.09+.066*p),snow)
 }
 if(k==='pop'){at(699,686,1.66,0,()=>toast(t,ease((d-.18)/.63)*(1-.66*ease((d-.85)/.67))+.025*sin(4*d),false))}
 if(k==='memory'||k==='answer'||k==='sister'){
  if(k==='memory')shade('#ffd68929');
  at(k==='answer'?109+801*e:481+392*u,k==='memory'?435-117*u:446+59*sin(4*u),k==='memory'?.84:1.14+.15*u,-.09+.065*cos(t*2),()=>ferry(t,pulse(t-(k==='memory'?125.3:k==='answer'?260.2:265.65))));
 }
 if(k==='light'||k==='wake'||k==='fail'||k==='retry'){
  for(let j=0;j<27;j++){
   let f=(j*.211+t*.44)%1,x=960+sin(62*j)*f*400,y=412+cos(j*32)*f*405;
   c.save();c.globalAlpha=(1-f)*(.15+power*.82);
   path([[x,y],[x+8*sin(62*j),y+9*cos(j*32)]],null,gold,5);c.restore()
  }
 }
 if(k==='roll'){let r=ease((d-.3)/3.3);at(970,525,.8+.17*r,.07*sin(2*t),()=>{
  box(-308,-91,616,182,43,'#0c2036ee',aqua,6);text('NEW POD',0,-24,49,snow);box(-228,26,456,19,9,'#24435d');box(-228,26,3+r*438,19,9,aqua)
 })}
 if(panels[k]){
  // Volumetric desk projection opens from a ring and collapses back into it.
  const X=panels[k][0],Y=814,entry=ease(d/.31)*ease((s.end-t)/.26);
  at(X,Y,1,0,()=>{
   dot(0,0,149,'#12203f',ink,6,26);dot(0,-6,122,'#29506a',panels[k][4],4,17);
   dot(0,-6,86,panels[k][4],null,0,11);
   glow(0,-8,129,panels[k][4],.35);
   c.globalAlpha=entry*.13;path([[-76,-8],[-418,-461],[418,-461],[76,-8]],panels[k][4],null)
  });
  c.save();c.globalAlpha=entry;
  let [x,head,big,foot,col]=panels[k],y=457;
  at(x,y+7*sin(t*1.8)+45*(1-ease(d/.45)),.94+.06*ease(d/.53),0,()=>{
   box(-422,-226,844,452,46,'#081833ef',col,5);
   box(-383,-185,17,17,7,col);text(head,0,-147,37,col);
   if(['bad','guess','letter','diff','patch'].includes(k)){
    for(let i=0;i<4;i++){
     let X=(i-1.5)*116,v=i===3&&k!=='guess',bad=big[i]==='O';
     box(X-50,-82,100,150,20,v?bad?'#7b3442':'#16605d':'#183457',v?col:'#3e547e',3);
     text(big[i],X,-10,99,v?col:snow,0,true);
     if(big[i]==='0')path([[X-18,18],[X+18,-41]],null,v?col:snow,6);
     if(v)box(X-49,80,98,6,2,col);
    }
    text(foot,0,143,38,snow)
   }else{
    let chart=['alert','monitor','route','wait','heat','deep','zero','sync','test'].includes(k);
    text(big,0,chart?-57:-13,big.length>15?56:big.length>10?66:82,snow,0,k==='review');
    text(foot,0,chart?148:117,foot.length>23?35:39,col);
    if(chart){
     let pts=[];
     for(let j=0;j<7;j++){
      let py=k==='alert'?96-15*j:k==='route'?54+sin(j*4)*32:k==='monitor'?66:k==='heat'?89-65*sat((j-2)*.7):k==='wait'?57:k==='sync'||k==='test'?57:43+8*j;
      let px=k==='wait'?-319+10*j*j*1.76:-318+106*j;
      pts.push([px,py]);
      dot(px,py,8,col);
     }
     path(pts,null,col,4);
     let v=((t-s.t)*.37)%1*5.999,idx=v|0,pa=pts[idx],pb=pts[idx+1],xx=pa[0]+(pb[0]-pa[0])*(v-idx),yy=pa[1]+(pb[1]-pa[1])*(v-idx);
     dot(xx,yy,12,snow);glow(xx,yy,41,col,.67)
    }
   }
  })
  c.restore();
 }
 const q=cues.find(a=>t>=a.t-.021&&t<a.end);
 for(let a of s.actors){
  let x=a.x,y=a.y,scale=a.s,pose=a.pose,active=q?.id===a.id;
  let [amp,shape]=lips[n]||[0,'rest'];
  let mood=active?q.mood:a.mood;
  if(k==='alert'||k==='heat'||k==='logs'||k==='letter'||k==='sync'||k==='zero')x+=(scale>0?1:-1)*57*ease(d/1.26);
  if(k==='ask'&&a.id==='Luma')y+=67*e;
  if(k==='apology'||k==='wrong')y+=58*sin(PI*u);
  if(k==='caught')x+=86*e;
  if(k==='rush'&&a.id==='Pip')x+=152*e;
  if(k==='friends'&&a.id==='Pip')x+=106*e;
  if(k==='arrive'&&a.id!=='Pip'){x-=(1-ease(d/2.5))*857;if(d>2.47)pose='idle'}
  if(k==='go'||k==='bank')x+=32*sin(PI*u);
  if(k==='together'){x+=(scale>0?1:-1)*82*e;y-=20*sin(PI*u)}
  if(k==='fail'||k==='caught'||k==='pop')y-=49*sin(PI*sat(d/.55));
  if(a.id==='Pip'&&['ready','answer','friends'].includes(k))y-=49*Math.max(0,sin(d*5.4));
  if(a.id==='Luma'){y+=23*sin(t*2.7);x+=37*sin(t*1.31)}
  if(k==='bread'&&a.id==='Sol'&&t>108.9)pose='shrug';
  if(k==='promise'&&a.id==='Sol')y+=e*57;
  if(k==='wave')x-=129*e;
  if(k==='wish')y+=12*e;
  let rot=(k==='bank'?bank*1.5:0)+(k==='arrive'&&pose==='run'?.13:0)+.017*sin(2*t+a.x)+.029*shock;
  at(x,y,Math.abs(scale),rot,()=>{
   if(scale<0)c.scale(-1,1);
   drawActor(c,a.id,t,{mood,pose,look:.6+.29*sin(t*2.1),mouth:active?amp/100:0,shape:active?shape:'rest'})
  })
 }
 if(k==='bread'||k==='relic'){
  let drop=k==='relic'?ease((d-4.9)/1.25):0;
  at(957+29*sin(t*3)+131*drop,559+40*sin(3*t)+801*drop,1.29,.19*sin(t*3)+4*drop,()=>toast(t,1,true))
 }
 if(k==='end'){
  shade('#030820cf');let p=pulse((d-.1)*.7);glow(960,418,217+188*p,'#4fc4ff',.27+.68*p);dot(960,418,78+82*p,null,aqua,4);text('0',960,414,95,aqua,5,true);
  text('Created by Mohamed Ali Ghouma',960,742,48,snow,9);text('THE  KUBERNETES  ADVENTURES',960,822,29,gold,6);
  c.fillStyle='rgba(4,9,24,'+ease((t-299.4)/.59)+')';c.fillRect(0,0,1920,1080)
 }
 c.restore()
}
module.exports={frame,shots};
