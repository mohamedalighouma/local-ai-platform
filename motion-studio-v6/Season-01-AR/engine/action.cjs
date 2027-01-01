'use strict';
// Cluster City. The director is a pure function of script and time, including on seeks.
const {kit,sat,ease,ink,snow,red,aqua,gold}=require('./props.cjs');
const {drawActor}=require('./cast.cjs'),{drawSet}=require('./sets.cjs'),{drawOcean,drawMail}=require('./ocean.cjs');
const {sin,cos,PI}=Math;
const human=id=>id==='Rin'||id==='Sol';
const homes={h:'harbor',b:'bridge',s:'station',c:'city',p:'post',d:'dive',t:'tunnel'};
const scripts={
 1:'hcbssbch',2:'cbsccsbd',4:'pdbpsbch',5:'hscbssbh',6:'hcbhscbh',7:'hbhcsbch',
 8:'ctsbcsbh',9:'hssbcsbh',10:'hsbsbssh',11:'chbsccsh',12:'hcbscsbh',13:'dhbpcbdh',14:'ccbschbc',15:'hcsbphch'
};
const theme={1:'bell',2:'bot',4:'sealed',5:'prints',6:'ferry',7:'baton',8:'stairs',9:'radar',10:'tower',11:'key',12:'span',13:'pearl',14:'fair',15:'map'};
const accent={Sol:gold,Pip:aqua,Rin:'#ff9385',Luma:'#d7b6ff'};
const moods=['#03172829','#1d12412d','#08203833','#250c272a','#0414402e','#0f252337','#04193338','#3f1c1225'];
const labTest=/\b(test|deploy|build|rollout|pipeline|release|CI|checks?|pass|publish|steps?|fixed|sequence|compile|automat\w*|job|workflow)\b/i;
const branchTest=/\b(agent\w*|choos\w+|paths?|investigat\w*|question|options?|fork|branch\w*|rout\w*|decid\w*|decision|adaptive|reasoning)\b/i;
const proofTest=/\b(logs?|read|events?|messages?|output|records?|error|observ\w+|evidence|proof|clue|trace|findings|report|inspect|investigate|changes?|versions?|history|diff|entries)\b/i;
const guardTest=/\b(safe\w*|approv\w*|review\w*|policy|authoriz\w*|human|permissions?|scope|denied|allow\w*|deny|reject\w*|boundar\w*|privilege\w*|secret\w*|block\w*|protect\w*|gates?|locked)\b/i;
const badgeTest=/\b(pods?|containers?|node\w*|cluster|district|replicas?|hosts?|servers?|CPU|GPU|capacity|requests?|workloads?|instances?)\b/i;
const signalTest=/\b(metrics?|health|restart\w*|detection|watch|latency|alert\w*|signa\w*|monitor\w*|warning|timeline|trend|times?)\b/i;
const limitTest=/\b(budget|call\w*|tokens?|counter|chances?|moves?|attempts?)\b/i;
function symbol(s,m){
 if(m===1&&limitTest.test(s))return 'calls';
 if(guardTest.test(s))return 'lock';
 if(proofTest.test(s))return 'report';
 if(labTest.test(s))return 'rail';
 if(branchTest.test(s))return 'fork';
 if(signalTest.test(s))return 'pulse';
 if(badgeTest.test(s))return 'pods';
 if(/\b(cost\w*|price\w*|bill\w*|coins?|fees?|euro\w*|weigh\w*|balance|charg\w+)\b/i.test(s))return 'scale';
 if(/\b(loop|retries|retry|escalate|cycle|repeat|again|backoff|delay)\b/i.test(s))return 'loop';
 return '';
}
const props=[
 [/\b(footprints?|prints?|footsteps?|boot\w*)\b/i,'prints'],[/\b(magnif\w+|glass lens|magnifier|detective)\b/i,'lens'],
 [/\b(coins?|pearls?|shells?)\b/i,'pearl'],[/\b(porters?|courier\w*|baton|relay|hand\s?off)\b/i,'baton'],
 [/\b(keys?|keyhole)\b/i,'key'],[/\b(lever|switch|toggle)\b/i,'lever'],[/\b(bells?|clang\w*|chimes?|dong)\b/i,'bell'],
 [/\b(lighthouse|beacon|light tower|lantern tower)\b/i,'tower'],[/\b(ferries|ferry|rescue boats?|tugboats?)\b/i,'ferry'],
 [/\b(bridge span|spans?|arches|bridge deck|bridge towers?)\b/i,'span'],[/\b(robots?|little bots?|tiny bots?|droids?)\b/i,'bot'],
 [/\b(fairground|tents?|booths?|carnival|fair)\b/i,'fair'],[/\b(stairs?|staircase|stairway|landings?)\b/i,'stairs'],
 [/\b(envelopes?|sealed letters?|postcards?)\b/i,'sealed'],[/\b(map|compass|star chart)\b/i,'map'],
 [/\b(Kestrel|landing gear|flying|engines?|pilot|turbines?|flying ship)\b/i,'ship']
];
function draw(c,t,chapters){
 const {at,dot,box,path,text,glow,ship,ferry}=kit(c);
 const n=Math.max(0,Math.min(7,Math.floor((t-35)/220))),sec=chapters[n],d=t-35-n*220;
 const m=+sec.module,ident=String(m).padStart(2,'0'),episode=sec.episode,themeProp=theme[m]||'map';
 const lines=sec.lines,idx=Math.max(0,lines.findLastIndex(r=>r.t<=d+.17)),q=lines[idx],u=d-q.t;
 const phase=sat(u/Math.max(.25,q.end-q.t)),talk=d>=q.t&&d<q.end,choice=q.clue==='QUIZ',quiz=choice&&d>=q.end-.09;
 const k=idx+1,seed=k+3*n+7*m,chapter=n+1,stressed=q.mood==='fear'||q.mood==='shock';
 const twilight=n>5,flight=/\b(fly|dive|bank|zoom|hang on|turbo|swoop|take off|thrusters?|launch|blast off|buckl\w*|hold tight|brace)\b/i.test(q.original);
 let place=homes[(scripts[m]||'hcsbcsbh')[n]];
 if(t<35)place=m===4||m===13?'dive':m===2||m===14?'city':'harbor';
 else if(d>5&&t<1795&&flight&&k<=23)place='tunnel';
 else if(t>=1795)place='harbor';
 const focused=d>=5&&t<1795;
 const drift=.53*sin(.29*t)+.21*cos(.61*t)+.24*sin(phase*PI);
 const opt={power:.81+.16*sin(.77*t),drift,panic:focused&&!quiz&&stressed?(.43-.16*phase):0};
 c.save();c.lineJoin='round';c.lineCap='round';
 if(place==='post'||place==='dive')drawOcean(c,place,t,opt);else drawSet(c,place,t,opt);
 function shade(color){c.fillStyle=color;c.fillRect(0,0,1920,1080)}
 function fit(s,x,y,size,limit,col=snow,stroke=0){
  s=String(s||'');if(!s)return;
  c.font='900 '+size+'px "Arial", "Tahoma", "DejaVu Sans", sans-serif';
  c.direction=/[\u0600-\u06ff]/.test(s)?'rtl':'ltr';let w=c.measureText(s).width;
  text(s,x,y,size*Math.min(1,limit/Math.max(1,w*1.03)),col,stroke)
 }
 function twinkle(x,y,r,f=snow){
  path([[x-r,y],[x-r*.14,y-r*.13],[x,y-r*1.44],[x+r*.17,y-r*.16],[x+r,y],[x+r*.17,y+r*.13],[x,y+r*1.44],[x-r*.14,y+r*.15],[x-r,y]],f,null)
 }
 function ring(x,y,r,a,b,color,width=6){c.beginPath();c.arc(x,y,r,a,b);c.strokeStyle=color;c.lineWidth=width;c.stroke()}
 function port(x,y,r,col,face='blank'){
  dot(x,y,r,ink,col,5);dot(x,y,r*.79,'#193d60');
  if(face==='blank')dot(x,y,r*.43,col);
  if(face==='eye'){dot(x,y,r*.38,aqua);dot(x-r*.11,y-r*.12,r*.13,snow)}
  if(face==='question')text('?',x,y+2,r*1.21,col)
 }
 function beam(x0,y0,x1,y1,w=12,wire=aqua,speed=.54,offset=0){
  const u=(t*speed+offset)%1;
  path([[x0,y0],[x1,y1]],null,ink,w+9);path([[x0,y0],[x1,y1]],null,wire,w);
  dot(x0+u*(x1-x0),y0+u*(y1-y0),w*.9,snow,ink,2)
 }
 function gem(x,y,r,w=red){
  path([[x,y-r],[x+r*.82,y],[x,y+r],[x-r*.82,y],[x,y-r]],w,ink,4);
  path([[x,y-r*.78],[x+r*.6,y],[x,y+r*.12],[x-r*.61,y],[x,y-r*.78]],snow,null)
 }
 function metal(x,y,w,h,top=gold,bottom='#C26735'){
  box(x,y,w,h,h*.28,bottom,ink,7);box(x+3,y+3,w-6,h*.5,h*.25,top);
  box(x+12,y+6,w*.34,5,2,snow)
 }
 // Chapter-specific hand props. All elements share the same local origin.
 function prop(id,x,y,sz=1,spin=0){
  at(x,y,sz,spin,()=>{
   if(id==='ship')return ship(t,.51*sin(t*2.7));
   if(id==='ferry'){
    for(let i=0;i<6;i++)dot(-271-i*24,61+i*8+9*sin(t*7+i),25-i*3,'#9bfcffaa',ink,3,7);
    return ferry(t,.18+.78*sin(t*2.6)**12)
   }
   if(id==='bell'){
    // A pendulum at the crown swings first. The clapper follows.
    at(0,-158,1,.28*sin(t*4.4),()=>{
     dot(0,-2,32,ink,gold,12);box(-13,-3,26,50,5,'#c38b46',ink,5);
     at(0,90,1,-.38*sin(t*4.4-1.1),()=>{box(-10,0,20,167,8,'#b85436',ink,6);dot(0,174,34,red,ink,9);dot(-8,164,11,snow)});
     path([[-150,235],[-95,199,-104,131,-91,97],[-68,7,67,5,92,97],[102,131,98,195,150,235],[-150,235]],'#be5930',ink,9);
     path([[-121,217],[-78,154,-108,55,-13,38],[39,41,59,80,54,137],[57,169,66,201,87,217]],'#ffba44',null);
     path([[-63,120],[-63,73,-25,64]],null,'#fffada',13);
     path([[-91,171],[-3,155,91,171]],null,'#813e2f',9);path([[-92,180],[-6,164,92,180]],null,gold,9);
     metal(-158,211,316,41);gem(0,121,37,'#dd5b49')
    });
    let r=189+27*Math.abs(sin(4.4*t));
    for(let side of [-1,1])at(0,0,1,side<0?PI:0,()=>{ring(0,0,r,-.31,.31,aqua,7);ring(0,0,r+27,-.18,.18,snow,4)});
    return
   }
   if(id==='sealed'){
    drawMail(c,0,0,1.19,.04);
    at(0,29,.54,-.74,()=>{box(-12,-173,24,198,12,'#ffc056',ink,8);box(-54,-184,108,52,10,'#55dace',ink,8);dot(0,7,41,'#c44140',ink,6);twinkle(0,6,24)});
    return
   }
   if(id==='key'){
    at(0,0,1,-.47,()=>{metal(-86,-23,255,48);metal(76,-12,33,78);metal(132,-11,32,95);
     dot(-85,0,87,'#d3763c',ink,9);dot(-85,-6,72,gold,ink,5);dot(-85,-5,45,'#224c68',ink,6);
     gem(-85,-6,27,'#20d3c8');twinkle(151,-22,14+9*sin(4*t))
    });return
   }
   if(id==='lens'||id==='prints'){
    if(id==='prints'){
     for(let j=0;j<4;j++)at(-150+104*j,78-j*46+21*(j%2),1,.7,()=>{
      dot(0,5,25,'#fee9b8',ink,5,37);
      for(let f=-1;f<=1;f++)dot(25*f,-37+9*Math.abs(f),11,gold,ink,5,15)
     })
    }
    at(-38+60*sin(t*1.32),-19+29*cos(t*1.32),1,-.75,()=>{
     metal(-27,96,54,157,'#55acbb','#2b6073');dot(0,0,111,'#5fffee37',ink,20);
     dot(0,0,111,null,gold,10);ring(0,0,86,3.54,4.52,snow,11);
     if(id==='lens')twinkle(15,9,38)
    });return
   }
   if(id==='bot'){
    const b=13*sin(3*t);
    for(let i of [-1,1]){at(i*97,12,.9,.42*sin(3.1*t)*i,()=>{
     path([[0,0],[i*43,27],[i*62,-7]],null,ink,21);path([[0,0],[i*43,27],[i*62,-7]],null,gold,12);dot(i*67,-22,25,'#32d3ca',ink,7)
    });dot(i*60,101,36,ink,gold,7);dot(i*60,101,14,aqua)}
    box(-108,-69,216,157,49,'#37abc0',ink,9);box(-82,-57,164,96,30,ink,snow,5);
    for(let s of [-1,1])dot(s*37,-13,13,aqua,null,0,17+5*cos(3*t));path([[-16,9],[0,24,16,9]],null,aqua,5);
    metal(-40,-82,80,21);path([[0,-86],[b,-125]],null,ink,12);dot(b,-128,19,red,ink,6);dot(b-4,-132,7,snow);return
   }
   if(id==='baton'){
    at(0,0,1,.71,()=>{
     box(-34,-136,68,272,24,'#2f8eab',ink,8);box(-20,-97,40,186,14,ink);
     for(let z=0;z<6;z++)box(-12,63-z*28,24,18,4,((z+6-Math.floor(t*4)%6)%6)>1?aqua:snow);
     for(let i of [-1,1]){metal(-58,110*i-20,116,41);dot(0,i*152,27,aqua,ink,7);glow(0,i*152,63,'#39fff7',.56)}
    });return
   }
   if(id==='tower'){
    path([[-83,144],[-49,-62],[49,-62],[84,144],[-83,144]],snow,ink,8);
    path([[-62,41],[53,-15],[64,39],[-72,106]],red,null);
    box(-65,-132,130,86,8,'#144377',ink,7);
    path([[-98,-131],[0,-187],[98,-131],[-98,-131]],red,ink,7);metal(-93,-62,186,29);
    let far=271*sin(t*2.4);path([[0,-93],[far,-165],[far,-25],[0,-93]],'#fff9cd70',null);
    dot(0,-92,26,gold,ink,5);dot(0,-95,16,snow);glow(0,-92,100,'#ffec91',.7);
    box(-29,71,58,79,22,ink);dot(5,107,6,gold);box(-119,133,238,31,9,'#12859c',ink,8);
    return
   }
   if(id==='lever'){
    box(-149,85,298,59,17,'#307995',ink,8);metal(-126,52,252,44);
    at(0,57,1,.26*sin(2*t),()=>{metal(-18,-171,36,191,'#87d0e7','#18406a');box(-98,-206,196,64,26,red,ink,9);box(-67,-193,77,14,6,'#ffd3c3')});
    dot(0,75,25,ink);dot(0,73,11,aqua);return
   }
   if(id==='stairs'){
    for(let j=0;j<6;j++){
     let x=j*61-181,y=100-41*j;
     path([[x,y],[x+61,y],[x+61,144],[x,144],[x,y]],'#235477',ink,5);
     box(x-6,y-8,73,19,6,j===Math.floor((t*1.6)%6)?gold:'#8af5f3',ink,4)
    }
    let step=t*1.6%6;
    gem(-152+Math.floor(step)*61,49-41*Math.floor(step)-29*sin(PI*(step%1)),26);return
   }
   if(id==='span'){
    for(let side of [-1,1]){const x=side*156;
     box(x-21,-123,42,269,9,'#3990a5',ink,8);metal(x-34,-125,68,42);
     path([[x,-80],[side*85,18,0,18]],null,ink,13);path([[x,-80],[side*85,18,0,18]],null,aqua,5);
     for(let j=1;j<=4;j++){let i=side*28*j;path([[i,18-3.1*j*j],[i,51]],null,snow,5)}
    }
    metal(-235,46,470,39);
    for(let j=0;j<4;j++)dot(-235+((t*55+103*j)%470),114+sin(t*3+j)*8,29,aqua,ink,3,7);return
   }
   if(id==='pearl'){
    for(let j=-4;j<=4;j++)at(0,104,1,.28*j,()=>{
     dot(0,-138,46,j%2?'#eb8b82':'#df625c',ink,5,113)
    });
    dot(0,-8+12*sin(2*t),91,'#b3a5ff',ink,8);dot(-9,-16+12*sin(2*t),80,'#bff6ff');dot(-34,-48+12*sin(2*t),31,snow);
    twinkle(50,-77,14+8*sin(4*t));path([[-184,47],[-105,213,109,213,184,47],[0,116,-184,47]],'#ee815e',ink,9);return
   }
   if(id==='fair'){
    box(-142,-53,284,184,12,'#723950',ink,8);box(-102,-19,204,107,14,'#1c4963',ink,8);
    for(let j=0;j<7;j++){
     let x=-175+j*50;path([[0,-162],[x,-35],[x+50,-35],[0,-162]],j%2?snow:red,ink,4);
     box(x,-52,50,46,14,j%2?snow:red,ink,4)
    }
    path([[0,-162],[0,-216],[69,-199+5*sin(5*t)],[0,-182]],gold,ink,6);
    for(let j=-1;j<2;j++)gem(j*64,34+sin(2*t+j)*9,26,j===0?aqua:gold);metal(-161,91,322,37);return
   }
   if(id==='map'){
    dot(0,0,166,'#204b6a',ink,14);dot(0,0,150,ink,gold,8);
    for(let j=0;j<16;j++)at(0,0,1,j*PI/8,()=>box(-4,-134,8,j%4?13:27,3,j%4?snow:aqua));
    at(0,0,1,.72+.26*cos(1.7*t),()=>{path([[0,-123],[-29,13],[29,13],[0,-123]],red,ink,6);path([[0,117],[-29,3],[29,3],[0,117]],snow,ink,6)});
    dot(0,0,25,gold,ink,8);twinkle(103,-120,18);return
   }
   dot(0,0,152,'#154564',ink,11);
   for(let j=0;j<3;j++)dot(0,0,47+45*j,null,aqua,4);
   at(0,0,1,1.4*t,()=>{path([[0,0],[120,-73],[137,0],[0,0]],'#87ffcc88',null);path([[0,0],[137,0]],null,snow,5)});
   dot(63,58,10,red);glow(63,58,37,'#ff5949',.65+.32*sin(4*t))
  })
 }
 // The Fifth Move. Five brass tickets become five receipts. The whale stays
 // dark until Pip tries the first visitor preview in the final chapter.
 const earned=m===1&&n===7&&k>=7;
 function whale(x,y,s,r=0,lit=earned){
  at(x,y,s,r,()=>{
   let wing=.31*sin(3*t),warm=lit?'#ffbf4a':'#5cc8e7';
   if(lit)glow(0,0,323,'#ffb14d',.56+.13*cos(3*t));
   path([[-75,43],[-103,150,-30,136,-65,199]],null,'#f8deb4',4);
   gem(-65,201,14,gold);
   at(-122,7,.99,wing,()=>{
    path([[7,24],[-41,60,-99,52,-111,95],[-161,0,-94,-5,-63,3],[-134,-11,-126,-83,-93,-110],[-84,-62,-27,-41,18,-38],[7,24]],warm,ink,8);
    path([[-105,-86],[-64,-6],[2,-9],[-102,-28]],snow,null);
    path([[-105,64],[-60,15],[-38,19],[-105,64]],'#1c8b9b',null)
   });
   path([[-167,-27],[-105,-29],[-14,-141],[16,-139],[160,-117],[204,-36],[196,51],[127,108],[-5,98],[-87,52],[-160,31],[-167,-27]],warm,ink,8);
   path([[-145,13],[-42,45],[8,65],[154,73],[184,42],[122,101],[-1,95],[-89,44]],snow,null);
   path([[-93,-34],[-9,-136],[42,-62],[-93,-34]],lit?'#ff963f':'#49a6c8',ink,3);
   path([[45,-62],[12,-132],[156,-111],[190,-41],[45,-62]],lit?'#ffda6f':'#99ecfb',null);
   path([[-68,-24],[-90,-123],[-42,-90],[-26,-146],[4,-72],[-68,-24]],lit?'#ff8241':'#4e86d4',ink,6);
   at(3,13,1,-.38+wing,()=>path([[-8,-17],[-120,11],[-74,78],[16,5],[-8,-17]],lit?'#ff8141':'#3785b8',ink,6));
   dot(124,-16,26,snow,ink,6);dot(132,-16,15,ink);dot(129,-22,6,snow);
   path([[91,-61],[110,-72,145,-64]],null,ink,9);path([[121,32],[160,46,185,17]],null,ink,6);
   at(74,-125,1,.13,()=>{box(-52,-42,104,51,17,snow,ink,7);box(-72,-8,144,21,10,'#1c4970',ink,7);twinkle(0,-21,14,'#dd8435')});
   if(lit){twinkle(-32,-1,18+sin(2*t)*9);twinkle(55,30,15+sin(4*t)*10)}
  })
 }
 function ticket(x,y,s,used=false){
  at(x,y,s,.08*sin(t*2.7+x*.012),()=>{
   box(-59,-79,118,158,13,used?'#325069':'#bf6431',ink,7);
   box(-53,-73,106,135,8,used?'#608699':gold);
   for(let z of [-1,1])dot(z*57,36,13,ink);
   for(let z=0;z<5;z++)box(-39+17*z,34,8,5,2,ink);
   if(used)dot(0,-15,21,ink,snow,5);else gem(0,-12,33,'#21a8af')
  })
 }
 const spent= n<3?0:n===3?(k===1?0:k<9?1:2):n===4?(k<13?3:4):n===5&&k<6?4:5;
 function special(id,x,y,sz){
  at(x,y,sz,.03*cos(2*t),()=>{
   if(id==='whale')return whale(0,0,1.08,sin(t*1.72)*.11);
   if(id==='house'){
    for(let i=0;i<4;i++){let p=(t*.42+i*.092)%1;dot(70+23*sin(5*p),-127-129*p,18+26*p,'rgba(226,250,255,'+.71*(1-p)+')')}
    box(-130,-67,260,197,18,'#3777cb',ink,8);box(47,-153,51,107,9,'#254281',ink,8);
    path([[-167,-36],[0,-187],[165,-36],[147,-11],[0,-139],[-145,-11],[-167,-36]],'#7ceeef',ink,8);
    box(-35,14,70,115,24,ink);dot(17,78,7,gold);
    for(let i of [-1,1]){box(i*84-26,3,52,54,9,n===6&&k>=23?gold:'#174564',ink,6);path([[i*84,4],[i*84,59]],null,ink,4)}
    metal(-154,124,308,32);return
   }
   if(id==='crab'){
    for(let a of [-1,1]){
     for(let j=0;j<3;j++)path([[a*77,27],[a*(115+j*16),35-8*j],[a*(123+26*j),104-21*j+10*sin(t*4+j)]],null,ink,14);
     path([[a*58,17],[a*128,-9],[a*159,-55]],null,ink,23);path([[a*58,17],[a*128,-9],[a*159,-55]],null,red,13);
     at(158*a,-64,1,.14*a+.15*sin(t*6),()=>path([[-42,-59],[-15,-22],[0,-6],[19,-59],[60,-22,58,43,0,42],[-41,39,-57,-1,-42,-59]],red,ink,6));
     box(a*51-8,-75,16,75,7,red,ink,6);dot(a*51,-74,33,snow,ink,6);dot(a*51+6*sin(3*t),-67,14,ink)
    }
    dot(0,26,111,red,ink,8,75);dot(0,55,67,'#ffa453',null,0,28);path([[-33,23],[0,59,33,23]],null,ink,8);
    if(k>=8)at(-49,-104,1,-.21,()=>{box(-51,-56,102,57,14,'#19435d',ink,7);metal(-61,-21,122,24);twinkle(0,-38,12)});
    if([4,6,16,17,18].includes(k))at(158,-67,1,.21+.16*cos(t*6),()=>{
     path([[0,19],[0,-126]],null,ink,10);path([[0,-119],[103,-80+sin(4*t)*12],[0,-37],[0,-119]],red,ink,6)
    });
    return
   }
   if(id==='spoon'){
    at(0,0,1,.52,()=>{metal(-18,-31,36,221,'#a5e6f4','#49627e');dot(0,-94,65,'#d7f0f8',ink,8,105);dot(6,-95,49,'#6793ab',null,0,81);dot(-11,-60,26,gold,ink,3,32);twinkle(33,-145,19)});
    return
   }
   if(id==='ticket'){
    box(-256,-113,512,226,29,'#c37436',ink,9);box(-247,-103,494,187,22,'#ffdc84');
    for(let side of [-1,1])dot(252*side,-15,23,ink);
    for(let j=0;j<4;j++){
     let pass=j!==3||n===6&&k>=23,xx=-156+104*j;
     dot(xx,-15,43,pass?'#0c8b79':'#dd4b42',ink,6);
     if(pass)path([[xx-22,-18],[xx-5,0],[xx+24,-32]],null,snow,10);
     else{path([[xx-15,-31],[xx+15,2]],null,snow,9);path([[xx+15,-31],[xx-15,2]],null,snow,9)}
    }
    for(let j=-10;j<=10;j++)box(j*21-5,55,12,6,3,'#90532c');
    return
   }
   if(id==='train'){
    for(let j=0;j<13;j++)box(j*46-292,79,22,44,5,'#275193',ink,6);
    box(-323,80,646,25,11,'#57d6ff',ink,7);
    at(-147+275*ease(phase*.94),0,1,0,()=>{
     box(-143,-55,295,99,21,'#2a9abd',ink,8);box(-128,-151,150,129,20,red,ink,7);metal(-145,-160,186,30);
     box(-99,-114,94,58,15,ink,aqua,4);box(77,-113,38,64,3,'#0c4f7b',ink,6);metal(58,-128,77,32);
     for(let i of [-1,0,1])at(94*i,44,1,4*phase,()=>{dot(0,0,40,ink,gold,8);path([[-31,0],[31,0]],null,snow,7);dot(0,0,12,red,ink,5)});
     dot(138,-21,21,snow,ink,6);glow(143,-22,63,'#fff09a',.6)
    });return
   }
   if(id==='clock'){
    dot(0,0,167,gold,ink,9);dot(0,0,145,snow,ink,7);
    for(let j=0;j<12;j++)at(0,0,1,j*PI/6,()=>box(-5,-132,10,26,4,ink));
    at(0,0,1,t*.53,()=>path([[0,8],[0,-119]],null,red,8));
    at(0,0,1,-1.7+.34*phase,()=>path([[0,8],[0,-81]],null,ink,14));dot(0,0,12,gold,ink,5);return
   }
   if(id==='sandwich'){
    at(0,0,1,.14*sin(2*t),()=>{path([[-147,104],[-185,8],[-36,-139],[153,32],[124,111],[-147,104]],gold,ink,8);
     for(let j=0;j<3;j++)box(-171,21+j*19,346,26,12,[red,aqua,'#699534'][j],ink,5);
     path([[-165,12],[-185,-25],[9,-162],[168,-29],[157,16],[-165,12]],snow,ink,7);
     for(let j=0;j<7;j++)dot(-65+24*j,-49+21*sin(j*6.8),6,'#d79e49');
    });return
   }
   prop(id,0,0,1)
  })
 }
 function planned(){
  if(m!==1)return '';
  const plan=[
   {1:'whale',2:'whale',3:'ship',4:'ship',5:'bell',6:'bell',8:'ferry',9:'ferry',10:'whale',11:'bell',12:'bell',16:'bell',17:'sandwich',19:'train',20:'train',21:'ship',22:'ticket',23:'ticket',24:'train'},
   {1:'whale',2:'ticket',4:'tower',5:'crab',6:'whale',9:'train',10:'ticket',12:'ticket',14:'train',15:'train',20:'train',21:'clock'},
   {1:'spoon',2:'spoon',13:'lever',16:'spoon',19:'whale',20:'whale',24:'whale'},
   {1:'whale',5:'house',6:'house',7:'house',10:'house',14:'house',18:'house',21:'whale',22:'house'},
   {2:'sealed',3:'sandwich',8:'sandwich',19:'ferry',20:'whale',24:'whale'},
   {1:'ship',2:'whale',3:'clock',4:'whale',5:'whale',9:'whale',12:'clock',23:'whale',24:'train'},
   {2:'crab',3:'sandwich',4:'crab',5:'crab',6:'crab',7:'crab',8:'crab',12:'train',16:'crab',17:'crab',18:'crab',19:'train',21:'house',22:'house',23:'ticket',24:'whale'},
   {1:'lever',2:'lever',3:'whale',4:'whale',6:'crab',7:'whale',8:'whale',10:'ferry',11:'ticket',13:'whale',14:'whale',15:'bell',16:'ferry',17:'whale',20:'train',21:'bot',22:'bot',23:'ship',24:'bot'}
  ];
  return plan[n][k]||''
 }
 function dashboard(kind,x,y,clue,wire){
  at(x,y+7*sin(t*1.53),.94+.06*ease((u+.17)/.46),0,()=>{
   box(-440,-266,880,532,52,'#061b32f5',wire,6);
   box(-402,-216,71,7,3,wire);box(331,-216,71,7,3,wire);
   fit(sec.topic,0,-201,37,610,wire);
   if(kind==='calls'){
    for(let j=0;j<5;j++)ticket((j-2)*143,-9+sin(t*3+j)*8,1,j<spent);
    fit((5-spent)+' / 5',0,107,34,350,aqua)
   }else if(kind==='palette'){
    for(let [j,col] of [snow,'#67acfa','#ffb74b'].entries()){
     let xx=(j-1)*191;
     glow(xx,-27,115,col,.46+.11*sin(t*3+j));dot(xx,-27,71,ink,col,7);dot(xx,-27,51,col);dot(xx-12,-42,15,snow);metal(xx-42,41,84,38)
    }
   }else if(kind==='report'){
    box(-236,-121,472,238,23,'#fcebc9',ink,8);
    for(let j=0;j<6;j++)box(-204,-94+34*j,136+183*(.51+.43*cos(j*6.92)),16,6,j===2?'#ee7752':'#40708c');
    at(88+103*sin(2*t),-28,1,-.77,()=>{metal(-16,60,32,115,aqua,'#1777a0');dot(0,0,66,'#aceffe54',ink,13);dot(0,0,65,null,gold,7);ring(0,0,50,3.8,4.7,snow,7)})
   }else if(kind==='lock'){
    ring(0,-25,88,PI,2*PI,'#e1f4ef',27);
    box(-123,-23,246,151,23,'#bb672f',ink,7);box(-113,-14,226,119,15,gold);
    dot(0,28,21,ink);path([[0,40],[-16,78],[16,78],[0,40]],ink,ink);
    for(let i of [-1,1]){beam(i*331,36,i*163,36,9,aqua);box(i*151-7,-11,15,90,6,red)}
   }else if(kind==='fork'){
    let key=seed%2?1:-1;beam(-277,0,-66,0);
    for(let i of [-1,1]){
     let hue=key===i?gold:'#518195';
     beam(-66,0,78,97*i,10,hue);beam(78,97*i,272,97*i,10,hue);
     port(272,97*i,50,hue,i===key?'eye':'question')
    }
    port(-277,0,59,aqua,'eye');gem(-66,0,54,gold)
   }else if(kind==='pulse'){
    for(let j=0;j<4;j++)path([[-328,-108+72*j],[328,-108+72*j]],null,'#33526b',3);
    const points=[];
    for(let j=0;j<48;j++){
     let value=sin(j*.32+t*1.83),peak=Math.max(0,Math.cos(j*.44-t*2))**9;
     points.push([-329+j*14,22+26*value-124*peak])
    }
    path(points,null,aqua,8);const [sx,sy]=points[Math.floor((t*14)%48)];dot(sx,sy,15,gold,ink,4);glow(sx,sy,53,'#ffb45c',.66)
   }else if(kind==='loop'){
    for(let j=0;j<3;j++)at(0,0,1,j*2.094+.3*t,()=>{
     ring(0,0,122,.24,1.52,j===2?gold:aqua,12);
     path([[31,99],[-8,122],[31,149],[31,99]],j===2?gold:aqua,null);
     dot(120,0,15,snow,ink,4)
    });port(0,0,48,gold,'question')
   }else if(kind==='pods'){
    for(let j=0;j<2;j++){
     let xx=-169+j*338;
     box(xx-133,-102,266,204,26,'#193d60',j?aqua:gold,6);
     for(let l=0;l<2;l++)at(xx-56+l*113,11*sin(2*t+l),.25,0,()=>prop('bot',0,0))
    }
    beam(-87,0,87,0,10,snow)
   }else if(kind==='scale'){
    metal(-132,75,264,39);path([[0,83],[0,-84]],null,snow,17);
    at(0,-41,1,.15*sin(t*1.4),()=>{path([[-190,0],[190,0]],null,gold,14);
     for(let z of [-1,1])at(z*178,0,1,-.15*sin(t*1.4),()=>{
      path([[-80,99],[0,0],[80,99]],null,aqua,5);dot(0,73,28,gold,ink,6);
      path([[-84,99],[0,165,84,99],[-84,99]],red,ink,6)
     })
    });dot(0,-41,20,ink,aqua,5)
   }else{
    let count=m===1?4:3;
    for(let j=0;j<count-1;j++)beam(-290+j*580/(count-1),0,-290+(j+1)*580/(count-1),0,11,aqua,.72,j*.13);
    for(let j=0;j<count;j++){
     const beat=m===1&&n===1?({3:0,4:1,8:1,9:2,11:3,13:3})[k]:undefined;
     let xx=-290+j*580/(count-1),pulse=j===(beat??Math.floor((phase*.996)*count));
     port(xx,0,57+pulse*10,pulse?gold:aqua,'eye');
     if(pulse)dot(xx,0,87,null,gold,4)
    }
   }
   fit(clue,0,199,43,789,gold)
  })
 }
 function plain(id,x,y,sz,pose,mood,speaking=false,react=0){
  if((place==='city'||place==='tunnel')&&id!=='Luma'&&Math.abs(sz)<2.33){
   const yy=y+(id==='Pip'?126:337)*Math.abs(sz);
   dot(x,yy+22,203,'#1b3b58',ink,6,40);
   dot(x,yy+7,209,'#385976',aqua,6,39);dot(x,yy+8,137,'#0413239a',null,0,20);
   for(let j=0;j<4;j++)box(x-106+63*j,yy+49,24,7,3,j===Math.floor(4*t)%4?snow:aqua)
  }
  let code=sec.lips.charCodeAt(Math.max(0,Math.min(sec.lips.length-1,Math.floor(d*24))));
  let v=code>=97?code-97:code-65+26;
  let m=speaking&&talk?(v%16)/15:0;
  let bob=id==='Luma'?sin(t*2.16)*27:id==='Pip'?sin(t*2.38)*6:5*sin(t*2.07);
  const tilt=.017*sin(t*2.14)+(speaking&&stressed?-.051:react*.04)*sin(phase*PI);
  const motion=pose==='run'?0:sin(t*1.33+x*.002)*7;
  at(x+motion,y+bob-absorb(mood,react),Math.abs(sz),tilt,()=>{
   if(sz<0)c.scale(-1,1);
   drawActor(c,id,t,{pose,mood,mouth:m,shape:v>=32?'wide':v>=16?'round':'rest',look:.5+.33*sin(t*2.1)})
  })
 }
 function absorb(mood,react){return (mood==='shock'?41:react?19:3)*sin(PI*ease(u/.84))}
 const overlay=moods[(n+m)%8];
 if(!focused){
  if(t<35){
   const f=sat((t-25)/10);
   shade(overlay);
   if(m===1)whale(1476+173*sin(1.7*f),255+53*cos(t),.84+.16*f,.15*cos(t));
   else prop(themeProp,1460+31*sin(t*.71),251+28*sin(2*t),.78+.07*cos(t),-.13);
   at(-416+2698*f,291+81*cos(7*f),.62+.49*sin(PI*f),.14*sin(t*1.37),()=>ship(t,.62*sin(2.1*t)));
   box(0,495,1920,442,0,'#071931e6');
   fit('مغامرات Kubernetes    /    الوحدة  '+ident,960,569,39,1660,aqua);
   fit(episode,960,697,104,1688,snow,9);fit(sec.subject,960,800,54,1640,gold);text('أصوات الشخصيات مولّدة بالذكاء الاصطناعي',960,907,32,snow);
  }else if(t>=1795){
   shade('#061029cb');
   if(m===1)prop('bot',960,300,1.04+.04*sin(t*2),.12*sin(t));
   else prop(m===15?'map':theme[m+1]||'map',960,302,.86+.05*sin(t*2),.1*sin(t));
   fit(episode,960,519,47,1580,gold,7);fit(sec.next,960,649,78,1640,snow,8);
   text('من إبداع Mohamed Ali Ghouma',960,811,42,aqua);text('أصوات الشخصيات مولّدة بالذكاء الاصطناعي',960,907,32,snow);
   shade('rgba(2,7,21,'+ease((t-1799.24)/.76)+')')
  }else{
   shade('#07122ab5');at(960,510+47*(1-ease(d/.72)),.965+.035*ease(d/2),0,()=>{
    text('الفصل   0'+chapter+'    /    08',0,-159,45,gold,7);fit(sec.title,0,-13,102,1650,snow,13);fit(sec.topic,0,129,54,1540,aqua,7)
   });for(let j=0;j<8;j++)box(624+85*j,809,69,11,5,j<=n?gold:'#65718a')
  }
  c.restore();return
 }
 const active=q.id,wire=accent[active],prev=lines[idx-1],next=lines[idx+1];
 const buddy=[next?.id,prev?.id,'Pip','Rin','Sol'].find(id=>id&&id!==active);
 const side=({Pip:1,Rin:1,Sol:-1,Luma:-1})[active]*(n%3===2?-1:1);
 const left=side>0,stageX=left?1346:574;
 const after=prev?.clue==='QUIZ',caption=choice?'':q.clue||(after?sec.correct:'');
 let icon=planned(),demo='';
 if(m!==1&&!choice){
  const best=props.find(p=>p[0].test(q.original));
  if(flight)icon='ship';
  else if(best&&(!caption||seed%3===1))icon=best[1];
  else if(!caption&&(k===1||seed%9===2||k===24))icon=themeProp;
 }
 if(caption&&!choice&&!icon)demo=symbol(q.originalClue||caption,m)||symbol(q.original,m);
 if(m===1&&n===5&&k===7)demo='palette';
 if(m===1&&n===0&&k===13)demo='report';
 if(m===1&&n===2&&[3,4,5,12,18,23].includes(k))demo='calls';
 if(m===1&&n===3&&[2,9,12].includes(k))demo='calls';
 if(m===1&&n===4&&[1,5,13,17,21].includes(k))demo='calls';
 if(m===1&&n===5&&[6,13].includes(k))demo='calls';
 if(m===1&&n===4&&[4,10,14].includes(k))demo='report';
 if(choice){demo='';icon=''}
 const run=!choice&&!demo&&!icon&&/\b(run|move|jump|duck|hurry|catch|quick|climb|chase|pull|reach|sprint|follow|race|grab)\b/i.test(q.original);
 const close=!choice&&!demo&&!icon&&!run&&!caption&&(seed%5===1||q.mood==='sad'||stressed&&seed%3===1);
 const solo=demo||icon||close||choice;
 const cut=(seed%3===0?1:seed%3===1?-1:.55)*(ease(phase)-.5);
 shade(overlay);
 if(earned&&k<=20){
  for(let j=0;j<3;j++)whale(-386+((j*864+t*(91+j*11))%2760),171+42*cos(t+j*4),.33+.06*j,.11*sin(t+j));
  if(k===14||k===17)for(let j=0;j<24;j++)twinkle((143*j+58*t)%1920,55+(j*57)%522,6+3*sin(j+t*4),gold)
 }
 if(!quiz){
  if(icon){
   const arrive=ease((u+.17)/.58),height=icon==='ship'||icon==='ferry'?449:461;
   const scale=icon==='ship'||icon==='train'?1.02:icon==='ferry'||icon==='ticket'?1.23:icon==='whale'?1.25:1.43;
   const speed=icon==='ship'||icon==='ferry'?143:icon==='whale'?91:0;
   const shift=speed*(phase-.5)*2+19*sin(.97*t);
   const y=height+24*sin(1.8*t)+31*(1-arrive);
   if(m===1)special(icon,stageX+shift,y,scale*(.95+.05*arrive+.06*cut));
   else prop(icon,stageX+shift,y,scale*(.95+.05*arrive+.06*cut),.085*sin(t*1.62))
  }else if(!solo){
   const reply=next?.id===buddy&&d>(next?.t??999)-1.4;
   const mood=reply?next.mood:stressed?'fear':q.mood==='sad'?'sad':q.mood==='joy'?'joy':seed%4===0?'shock':'think';
   const listenerX=stageX+side*35-side*42*cut;
   plain(buddy,listenerX,human(buddy)?421:buddy==='Luma'?428:626,-side*(human(buddy)?1.49:1.73)*(1-.05*cut),
    reply?'reach':seed%4===1?'hold':seed%5===3?'shrug':'idle',mood,false,1);
   if(seed%7===2&&n!==0&&!caption){if(m===1&&n>=2&&n<6)ticket(960,723,.7,spent===5);else if(m!==1)prop(themeProp,960,694,.48,.12*cos(t))}
  }
  let pose=run?'run':choice?'wave':q.mood==='fear'?'reach':q.mood==='shock'?'shrug':q.mood==='sad'?'idle':caption?'point':['hold','reach','idle','shrug','point'][seed%5];
  if(!talk&&u>0&&pose!=='run'&&q.mood!=='sad')pose=seed%2?'idle':'hold';
  let scale=close?(human(active)?2.4:2.48):human(active)?1.71:active==='Pip'?2.11:2.08;
  scale*=1+(close?.084:.046)*cut+.009*sin(2*phase*PI);
  let px=close?(left?793:1127):choice?(left?559:1361):left?472:1448;
  let py=close?472:human(active)?424:active==='Luma'?444:596;
  if(run){px+=side*(-163+284*ease(phase));scale*=.86;py+=68}
  else {px+=side*(29*sin(phase*PI)+54*cut);py+=stressed?21*sin(phase*PI):0}
  if(place==='dive'){
   dot(px,py+55,345,'#75fbff26','#93f3fa',7,402);path([[px-244,py-129],[px-188,py-279,px-57,py-274]],null,'#d7fdfb',15)
  }
  plain(active,px,py,side*scale,pose,q.mood,true);
  if(demo)dashboard(demo,left?1341:579,438,caption||(demo==='calls'?'Tool budget':sec.topic),wire);
  if(caption&&!demo){
   let x=icon?stageX:960,y=icon?760:764;
   box(x-375,y-44,750,88,32,'#061833f7',wire,4);fit(caption,x,y,40,698,snow)
  }
  box(42,40,121,58,18,'#07142be9');text(ident+' / '+chapter,102,71,26,aqua);
  if(m===1&&((n===2&&k>=3)||n>2&&n<=5)){
   box(1514,40,362,59,18,'#07142bf5');text('Calls المتبقية',1611,71,23,gold);
   for(let j=0;j<5;j++)box(1708+31*j,55,21,28,6,j<5-spent?gold:'#3a5872')
  }
 }else{
  shade('#081630c7');
  const a=sec.flip?sec.other:sec.correct,b=sec.flip?sec.correct:sec.other;
  box(202,180,1516,688,66,'#0c203af7',aqua,6);text('القرار لك     /     0'+chapter,960,271,45,gold);
  const question=sec.question;
  if(question.length>48){
   const words=question.split(' ');let cut=1;
   while(cut<words.length-1&&words.slice(0,cut).join(' ').length<(question.length/2-3))cut++;
   fit(words.slice(0,cut).join(' '),960,369,51,1402);fit(words.slice(cut).join(' '),960,430,51,1402)
  }else fit(question,960,405,54,1404);
  for(let [i,ans] of [a,b].entries()){
   const x=603+i*714,h=i?gold:aqua;
   box(x-330,507,660,148,29,'#153e56',h,5);
   port(x-263,580,35,h,'letter');text(i?'B':'A',x-263,581,33,snow);
   fit(ans,x+37,581,42,515)
  }
  const nextTime=next?.t??219,f=sat((nextTime-d)/(nextTime-q.end));
  box(369,746,1182,20,10,'#233c55');box(369,746,Math.max(1,1182*f),20,10,aqua);
  at(369+1182*f,756,.37,.11*sin(2*t),()=>{c.scale(-1,1);ship(t,.13*sin(3*t))})
 }
 box(0,1073,Math.max(.5,1920*t/1800),7,0,aqua);c.restore();
}
module.exports={draw};
