'use strict';
const {kit,sat,ease,ink,snow,red,aqua,gold}=require('./props.cjs'),{drawSet}=require('./sets.cjs'),{drawActor}=require('./cast.cjs'),{drawOcean,drawMail,drawCart}=require('./ocean.cjs');
const {sin,cos,PI}=Math;
const locations=['dive','post','post','bridge','post','post','bridge','harbor'];
function draw(c,t,chapters){
 const {at,dot,box,path,text,glow,ship,ferry,toast}=kit(c);
 c.save();c.lineCap='round';c.lineJoin='round';
 let n=Math.max(0,Math.min(7,Math.floor((t-35)/220))),sec=chapters[n],d=t-35-n*220;
 let rows=sec.lines,idx=rows.findLastIndex(r=>r.t<=d+.24);idx=Math.max(idx,0);
 let q=rows[idx],u=d-q.t,phase=sat(u/(q.end-q.t)),talk=d>=q.t&&d<q.end,choice=q.clue==='QUIZ',num=n+1;
 let set=locations[n];
 if(n===0&&idx>4)set='post';
 if(n===7&&idx<8)set='post';
 if(n===6&&idx>19)set='post';
 if(n===3&&(idx<2||idx>19))set='post';
 if(n===2&&idx>4&&idx<18)set='bridge';
 if(t<35)set='dive';
 let warn=(n===0&&idx<4||n===4&&idx<3||n===7&&idx>=4&&idx<=7);
 let drift=.68*sin(t*.31)+.17*sin(t*.66);
 if(set==='dive'||set==='post')drawOcean(c,set,t,{power:.67+.28*sin(.7*t),drift,panic:warn?.52:0});
 else drawSet(c,set,t,{power:.88,drift,panic:warn?.31:0});
 const tick=()=>{box(0,1073,1920*t/1800,7,0,aqua)};
 function shade(color){c.fillStyle=color;c.fillRect(0,0,1920,1080)}
 function fit(s,x,y,size,limit,col=snow,stroke=0,mono=false){
  c.font='900 '+size+'px Arial, Tahoma, "DejaVu Sans", sans-serif';
  c.direction=/[\u0600-\u06ff]/.test(s)?'rtl':'ltr';let w=c.measureText(s).width;text(s,x,y,size*Math.min(1,limit/Math.max(1,w*1.04)),col,stroke,mono)
 }
 function clock(x,y,s){
  at(x,y,s,.045*sin(t),()=>{
   dot(0,0,157,'#bd6d39',ink,9);dot(0,0,137,snow,ink,6);
   for(let j=0;j<12;j++)at(0,0,1,j*PI/6,()=>box(-5,-123,10,23,3,ink));
   for(let [a,m] of [[-.31+.25*sat(t/1610),-81],[-2.2+2.17*sat(t/1610),-115]])at(0,0,1,a,()=>path([[0,17],[0,m]],null,ink,12));
   at(0,0,1,t*1.16,()=>path([[0,24],[0,-115]],null,red,4));dot(0,0,13,gold,ink,4)
  })
 }
 function octo(x,y,s){
  at(x,y+21*sin(t*2.7),s,.1*sin(t),()=>{
   for(let j=-4;j<4;j++){let i=j+.5;
    let a=[ [i*19,28],[i*26,171,i*51+27*sin(t*3+i),132+26*sin(t*2+i)],[i*53,154+28*sin(t*2+i)] ];
    path(a,null,ink,34);path(a,null,'#eb6882',23)}
   dot(0,-12,120,'#e55785',ink,8,113);dot(-11,-42,93,'#ff8384',null,0,71);
   for(let z of [-1,1]){dot(z*43,-12,34,snow,ink,6,40);dot(z*43+7*sin(t*1.7),-9,15,ink);dot(z*43+5,-15,6,snow)}
   path([[-17,37],[0,56,17,37]],null,ink,7);clock(98,92,.31)
  })
 }
 function stamp(x,y,s,rot=0){at(x,y,s,rot,()=>drawMail(c,0,0,1,0))}
 function lever(x,y,s){
  at(x,y,s,0,()=>{
   box(-132,59,264,78,26,'#ce673c',ink,9);box(-103,47,206,45,19,gold,ink,8);
   at(0,30,1,-.36+.63*ease((t-1629)/5),()=>{box(-20,-146,40,162,9,'#78a0b7',ink,6);box(-79,-180,158,64,28,red,ink,9);box(-53,-165,62,12,5,'#ffccaf')})
  })
 }
 function rain(a=1){
  for(let j=0;j<8;j++){let f=(t*.24+j*.271)%1;stamp((j*373+79)%2024+49*cos(t+j),-100+f*1280,(.37+.22*(j%3))*a,.42*sin(t*3+j))}
 }
 function plain(id,x,y,sz,pose,mood,speaking=false){
  let p=sec.lips.charCodeAt(Math.max(0,Math.min(5279,Math.floor(d*24))));
  let v=p>=97?p-97:p-65+26;
  let m=speaking&&talk?(v%16)/15:0;
  let drift=id==='Luma'?sin(t*2.1)*34:id==='Pip'?sin(t*2.4)*7:5*sin(t*2.1);
  at(x+sin(t*1.7+.3*x)*9,y+drift,Math.abs(sz),.017*sin(t*2.2),()=>{
    if(sz<0)c.scale(-1,1);
    drawActor(c,id,t,{pose,mood,mouth:m,shape:v>=32?'wide':v>=16?'round':'rest',look:.52+.42*sin(t*2.1)})
  })
 }
 if(d<5||t>=1795){
  if(t<35){
   let u=(t-25)/10;
   at(-440+2740*u,320+115*cos(7*u),.6+.53*sin(PI*u),.11*sin(t*1.32),()=>ship(t,.52*sin(t*2)));
   box(0,490,1920,437,0,'#071931dd');text('مغامرات Kubernetes    /    الوحدة  03',960,570,38,aqua);
   fit(sec.episode,960,695,102,1710,snow,11);
   fit(sec.subject,960,800,50,1540,gold);text('أصوات الشخصيات مولّدة بالذكاء الاصطناعي',960,907,32,snow);
  }else if(t>=1795){
   shade('#061029cb');stamp(957,332,.95+.14*sin(t*2),.12*sin(t));text('الرسالة  31',960,526,51,gold,7);text('مَن طلب الـ access؟',960,648,82,snow,8);text('من إبداع Mohamed Ali Ghouma',960,811,42,aqua);text('أصوات الشخصيات مولّدة بالذكاء الاصطناعي',960,907,32,snow);
   shade('rgba(2,7,21,'+ease((t-1799.24)/.76)+')')
  }else{
   shade('#07122ab5');at(960,515+47*(1-ease(d/.72)),.965+.035*ease(d/2),0,()=>{
    text('الفصل   0'+num+'    /    08',0,-159,45,gold,7);fit(sec.title,0,-13,102,1650,snow,13);fit(sec.topic,0,129,54,1510,aqua,7)
   });for(let j=0;j<8;j++)box(624+85*j,809,69,11,5,j<=n?gold:'#65718a')
  }
  c.restore();return
 }
 let k=idx+1;
 let isQuiz=choice&&d>=q.end-.1;
 let active=q.id;
 let next=rows[idx+1]?.id||rows[idx-1]?.id;
 if(next===active)next=['Sol','Rin','Luma','Pip'].find(z=>z!==active);
 const map={Rin:1,Sol:-1,Pip:1,Luma:-1};
 let side=map[active]*(n%3===2?-1:1);
 let left=side>0,actorX=left?477:1443,stageX=left?1346:574;
 const wire=active==='Luma'?'#d9b4ff':active==='Pip'?aqua:active==='Rin'?'#ff8b76':gold;
 const hum=z=>z==='Rin'||z==='Sol';
 let pose=q.mood==='fear'?'reach':q.mood==='shock'?'shrug':q.mood==='sad'?'idle':choice?'wave':q.clue?'point':['hold','reach','idle','shrug','point'][(idx+num)%5];
 let dramatic=n===0&&[1,2,3,4,5].includes(k)||n===7&&[6,7,8,9,10,23,24].includes(k)||n===4&&k<=3;
 let prop='';
 if(n===0&&k<=5)prop='dive';
 if((n===0&&[6,8].includes(k))||(n===1&&k>=18&&k<=22)||(n===6&&k>=23)||(n===7&&[1,2,3,4,6,7,8,21,22,23,24].includes(k)))prop='mail';
 if((n===0&&[22].includes(k))||(n===1&&k===14)||(n===5&&k>=22)||(n===6&&[1,2,3,21].includes(k))||(n===7&&k===5))prop='lever';
 if(n===0&&k>=23||n===1&&[1,15].includes(k)||n===2&&k===24||n===3&&k===1||n===5&&[1,2].includes(k)||n===6&&k===14)prop='octo';
 if(n===3&&[2,3,5,6,7,9,10,11,12,18].includes(k))prop='watch';
 if(n===4&&k<4||n===3&&k===23)prop='flood';
 if(n===7&&k>=9&&k<=14)prop='ferry';
 if((n===0&&k===7)||(n===2&&k<=3)||(n===4&&[4,5,6].includes(k)))prop='cart';
 if(n===1&&k===23||n===1&&k===24)prop='fish';
 let demo=(n===2&&[6,7,8,9,10,11,12,14,16,17,20].includes(k))||
   (n===3&&k>=13&&k<=17)||(n===4&&k>=8&&k<=21)||
   (n===5&&k>=7&&k<=17)||(n===6&&k>=5&&k<=18)||
   (n===0&&[12,14,16,19,20].includes(k))||(n===1&&[2,4,7,10,12,16].includes(k));
 let caption=q.clue&&q.clue!=='QUIZ'?q.clue:'';
 if(choice){demo=false;prop=''}
 if(demo)prop='';
 let close=!choice&&!prop&&!demo&&!caption&&[0,2,6].includes((k+num)%7);
 if(n===7&&[11,12].includes(k)){close=true;prop=''}
 let solo=demo||!!prop||close||choice;
 shade('#05173138');
 if(prop==='dive'){
  if(k===1||k===5)clock(stageX+92,332,1.02);
  at(stageX-214+443*phase,594+92*cos(t*1.3),.86+.25*phase,.22*sin(t*1.7),()=>ship(t,.58*cos(3*t)))
 }else if(prop==='flood')rain(.87);
 else if(prop==='mail'){
   let vy= k===8&&n===7?-340*ease(phase):0;
   stamp(stageX+43*sin(t*1.42),483+vy+45*sin(t*1.8),1.71+.14*sin(t*2),.16*sin(t*1.8));
   if(n===7&&k>=22){box(stageX-95,428+45*sin(t*1.8),190,78,15,ink,gold);text(k===22?'?':'MCP',stageX,469+45*sin(t*1.8),49,aqua)}
 }else if(prop==='lever')lever(stageX,522,1.52);
 else if(prop==='cart')drawCart(c,stageX-127+287*phase,685,1.32,t);
 else if(prop==='octo')octo(stageX,501,1.57);
 else if(prop==='watch')clock(stageX,479,1.39);
 else if(prop==='ferry'){at(stageX-165+295*phase,424+35*cos(3*t),1.08,-.09,()=>ferry(t,sin(t*4)**8));if(k===13)toastAt()}
 else if(prop==='fish'){
  at(stageX+100*sin(t),459+62*sin(2*t),1.5,.15*sin(t*2),()=>{path([[65,0],[183,-80],[171,88],[65,0]],gold,ink,8);dot(0,0,127,'#ff9461',ink,7,73);dot(-54,-11,32,snow,ink);dot(-65,-9,16,ink);path([[-67,34],[-43,49,-29,24]],null,ink,7)})
 }
 function toastAt(){at(stageX-35,699,.87,.15,()=>toast(t,1,true))}
 if(!solo){
  let s=hum(next)?1.49:1.75;
  let ypos=hum(next)?429:next==='Luma'?401:665;
  plain(next,stageX+(left?50:-50),ypos,-side*s,active==='Sol'?'hold':'idle',q.mood==='fear'?'fear':(idx%3===1?'joy':'think'));
  if((n*24+idx)%5===0)stamp(960,740+27*sin(t*2.2),.76,.18*sin(t))
 }
 let scl=close?2.59+.19*phase:hum(active)?1.76:2.08;
 let px=close?(left?793:1127):choice?(left?568:1352):actorX;
 let py=close?477:hum(active)?424:active==='Luma'?422:606;
 if(set==='dive'){dot(px,py+55,339,'#75fbff26','#93f3fa',7,402);path([[px-244,py-129],[px-188,py-279,px-57,py-274]],null,'#d7fdfb',15)}
 if(dramatic){px+=side*(phase-.5)*140;py+=38*sin(phase*PI)}
 if(n===7&&k===6){pose='run';px+=side*254*ease(phase)}
 if(n===7&&k===7)pose='reach';
 if(n===7&&k===9)pose='wave';
 if(n===7&&k===8)py-=89*sin(PI*phase);
 if(n===0&&k===3)py+=26*sin(t*16);
 if(n===7&&k===12)py+=41*phase;
 if(!talk&&u>0&&q.mood==='shock')pose='idle';
 plain(active,px+side*24*sin(phase*PI),py,side*scl*(1+.022*sin(PI*phase)),pose,q.mood,talk);
 if(demo&&!isQuiz){
  let xx=left?1326:594;
  at(xx,441+10*sin(t),.95+.05*ease((u+.3)/.6),0,()=>{
   box(-434,-249,868,498,40,'#061b32ef',wire,5);box(-391,-199,99,8,4,wire);
   fit(sec.topic,0,-182,36,525,wire);
   function bar(y,frac,col,w=619){box(-w/2,y,w,35,13,'#273b52');box(-w/2,y,Math.max(5,w*sat(frac)),35,13,col)}
   function cells(str,y=0){
    let m=str.length,w=Math.min(210,743/m);
    for(let j=0;j<m;j++){let x=(j-(m-1)/2)*w;box(x-w*.46,y-55,w*.92,110,15,'#184365',j===Math.floor((u+10)*1.16)%m?gold:aqua,3);fit(str[j],x,y+1,36,w*.8)}
   }
   if(n===0){if(k>=19)cells(['The','lamp','glows','.']);else cells(['prompt','runtime','model']);fit(k>=19?'توقّع الـ token التالي':'يحتاج الـ model إلى software لتشغيله',0,146,34,740,gold)}
   if(n===1){
    fit(k===7||k===10?'qwen2.5:0.5b':k===12?'الـ model يطلب tool':'ollama run qwen2.5:0.5b',0,-45,53,775,snow,0,true);
    fit(k===12?'لا توجد tool متصلة':k===10?'Apache 2.0':'Local model • بيانات تدريبية',0,83,42,745,gold)
   }
   if(n===2){
    if(k<12){fit(k<9?'2,048 tokens':'2,000 + 64 = 2,064',0,-67,57,721);bar(7,k<9?.77:k===11?.56:.978,aqua);if(k>=9&&k<11)box(296,5,37,39,7,red);
    fit(k<9?'اترك مساحة للرد':k===11?'اختصر الـ input':'تجاوزنا الحد بـ 16 tokens',0,139,39,720,gold)}
    else {cells(k<17?['weights','KV cache','work']:['K','V','K','V']);bar(113,.41+.32*phase,aqua)}
   }
   if(n===3){for(let j=0;j<10;j++){let x=-337+j*75,h=(j?29:172)*(.87+.13*phase);box(x-24,67-h,48,h,8,j?aqua:gold);text(j?'2':'12',x,99,28,snow)}
     fit(k>15?'Mean 3 s   /   Median 2 s':'10 requests   /   30 s',0,176,35,720,gold)}
   if(n===4){
    if(k<=16){
      let step= k<=12?Math.min(2,Math.floor(phase*3)):Math.min(6,2+Math.floor(phase*5));
      for(let j=0;j<2;j++){let y=-74+j*122;
       text(j?'B':step>2?'C':'A',-324,y,51,j?gold:aqua);
       for(let f=0;f<(j?6:step>2?3:2);f++)box(-237+f*92,y-28,76,56,11,(j?step:step>2?step-2:step)>f?j?gold:aqua:'#284761')}
      fit(k<14?'ينتظر C مكانا':'يأخذ C أول slot متاح',0,175,38,714,gold)
    }else{cells(['07','02','11'],-38);for(let z=0;z<12;z++)box(-298+50*z,49,42,32,5,z<9?aqua:'#40516a');
      fit('9 tokens   /   4 per block',0,166,35,719,gold)}
   }
   if(n===5){
    if(k<12){for(let j=0;j<2;j++){let y=-111+125*j;
     fit(j?'vLLM    12 replies / 8 s':'Ollama   12 replies / 12 s',0,y+14,35,721);bar(y+48,Math.min(1,(phase+.1)*(j?1.5:1)),j?aqua:gold)}
     fit('سباق تجريبي   /   4 clients',0,174,33,714,aqua)}
    else if(k<16){fit('First token',-183,0,39,297);fit('Last token',186,0,39,313);bar(73,phase,aqua);fit('احسب الـ queue time أيضا',0,162,34,731,gold)}
    else {cells(['11 صحيحة','1 خاطئة']);fit('راجع كل priority',0,157,39,727,gold)}
   }
   if(n===6){
    let top=k<=8?'€24 + €0.01 × jobs':k<=12?'€0.01 + €0.03':k<=14?'€24 / €0.03':k===17?'€25  vs  €4':k===18?'€34  vs  €40':'€32  =  €32';
    fit(top,0,-40,64,759,snow);
    fit(k<=8?'Local monthly cost':k<=12?'Remote cost per job':k===17?'100 jobs':k===18?'1,000 jobs':'800 jobs per month',0,83,40,744,gold);
    fit('أسعار افتراضية',0,177,28,721,aqua)
   }
  })
 }
 if(caption&&!demo&&!isQuiz){let x=close?960:prop?stageX:960,y=prop?804:807;box(x-368,y-45,736,90,35,'#081833ed',wire,4);fit(caption,x,y,40,687,snow)}
 if(isQuiz){
  shade('#081630c7');let a=sec.flip?sec.other:sec.correct,b=sec.flip?sec.correct:sec.other;
  box(202,180,1516,688,66,'#0c203af7',aqua,6);text('القرار لك     /     0'+num,960,284,46,gold);
  fit(sec.question,960,405,54,1404);
  for(let [i,ans] of [a,b].entries()){let x=603+i*714;box(x-330,506,660,150,29,'#153e56',i?gold:aqua,5);fit((i?'B    ':'A    ')+ans,x,580,43,614)}
  let nextTime=rows[idx+1]?.t??219;box(369,746,1182,20,10,'#233c55');box(369,746,1182*sat((nextTime-d)/(nextTime-q.end)),20,10,aqua)
 }
 if(!isQuiz){
  box(43,40,110,57,19,'#091830df');text('03 / '+num,98,70,25,aqua);
  if(n===3||n===5||n===6){box(1504,41,375,52,19,'#091830e8');text('مثال افتراضي',1692,69,23,gold)}
 }
 tick();c.restore()
}
module.exports={draw};
