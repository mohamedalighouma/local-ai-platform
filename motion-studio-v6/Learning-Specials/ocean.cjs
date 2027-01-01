'use strict';
// The Sunken Exchange. All paths, creatures and architecture are drawn in world coordinates.
// Only the two still paintings are cached. Moving sea life, letters and light are time driven.
const {createCanvas}=require('@napi-rs/canvas');
const drawOcean=(()=>{
 const {PI,sin,cos}=Math,turn=PI*2,ink='#10172e',abyss='#07172f',cream='#fff0bb',jade='#74ffed',gold='#ffd276',red='#ff7153';
 const layers=new Map(),clamp=x=>Math.max(0,Math.min(x,1));
 const loop=(v,n)=>((v%n)+n)%n;
 let c,seed;
 function pick(){seed=(Math.imul(seed,1664525)+1013904223)>>>0;return seed/4294967296}
 function at(x,y,s,r,fn){c.save();c.translate(x,y);if(r)c.rotate(r);if(s!==1)c.scale(s,s);fn();c.restore()}
 function finish(f,l,w){if(f){c.fillStyle=f;c.fill()}if(l){c.lineWidth=w||2;c.strokeStyle=l;c.stroke()}}
 function path(a,f,l,w){c.beginPath();c.moveTo(...a[0]);for(let i=1;i<a.length;i++){let p=a[i];if(p.length===2)c.lineTo(...p);else if(p.length===4)c.quadraticCurveTo(...p);else c.bezierCurveTo(...p)}if(f)c.closePath();finish(f,l,w)}
 function line(a,l,w){path(a,null,l,w)}
 function dot(x,y,rx,ry,f,l,w){c.beginPath();c.ellipse(x,y,rx,ry,0,0,turn);finish(f,l,w)}
 function box(x,y,w,h,r,f,l,s){c.beginPath();if(r)c.roundRect(x,y,w,h,r);else c.rect(x,y,w,h);finish(f,l,s)}
 function wash(y,h,...colors){let g=c.createLinearGradient(0,y,0,h);colors.forEach((v,i)=>g.addColorStop(i/(colors.length-1),v));return g}
 function glow(x,y,r,f,alpha=1){let g=c.createRadialGradient(x,y,0,x,y,r);g.addColorStop(0,f);g.addColorStop(1,f+'00');const a=c.globalAlpha;c.globalAlpha=a*alpha;box(x-r,y-r,2*r,2*r,0,g);c.globalAlpha=a}
 function star(x,y,r,col){path([[x,y-r],[x+.13*r,y-r*.15],[x+r*.82,y],[x+.13*r,y+r*.15],[x,y+r],[x-.13*r,y+r*.15],[x-r*.82,y],[x-.13*r,y-r*.15]],col)}
 function envelope(x,y,s,r){
  at(x,y,s,r,()=>{
   box(-49,-31,98,63,5,'#e79444',ink,5);
   path([[-48,28],[-1,-3],[47,28]],gold,'#a24e35',2.4);
   path([[-47,-29],[48,-29],[3,7],[-5,7]],'#ffe48c','#823e30',2.5);
   line([[-45,-28],[45,-28]],cream,4);dot(0,4,10,10,'#ca3b37','#733039',2.3);dot(-2,1.5,4,3,'#ffb778')
  })
 }
 function wing(x,y,s,flip){
  at(x,y,s,0,()=>{
   if(flip)c.scale(-1,1);
   for(let i=0;i<3;i++){
    let w=104-i*23,v=i*18;
    path([[0,1+v],[w-35,v-5,w,v-23],[w-8,v+9,w-40,v+12],[0,17+v]],i===0?cream:i===1?gold:'#d48042',ink,4)
   }
  })
 }
 function insignia(x,y,s){
  wing(x+s*24,y-s*20,s,false);wing(x-s*24,y-s*20,s,true);
  dot(x,y,56*s,56*s,'#7c3d41',ink,5*s);dot(x,y,48*s,48*s,'#18395a',gold,5*s);envelope(x,y,.76*s,0)
 }
 function current(){
  box(-100,-1,2120,1083,0,wash(0,1080,'#1ea7be','#146991','#13436f','#162e5a','#101e41','#0a1937'));
  glow(772,-130,970,'#78fff4',.66);
  for(let i=0;i<95;i++){
   let x=pick()*2150-100,y=pick()**2*125,w=pick()*137+4;
   dot(x,y,w,pick()*5+1,i%4?'#b4ffff31':'#7bfff478')
  }
  for(let i=0;i<15;i++){
   const x=pick()*2400-100,w=pick()*188+5,z=(x-1062)*.24-485;
   path([[x,-2],[x+w,-2],[x+z+w*2.7,947],[x+z,947]],wash(0,947,i%3?'#acfff21b':'#d5fffa42','#8dfce60a','#70fff800'))
  }
  for(let i=0;i<690;i++){let x=pick()*2120-110,y=pick()*1090,r=.4+pick()*1.7;dot(x,y,r,r,i%6?'#8cffef6c':'#d6ffffa9')}
  // Crevasse walls in fading water, separated by a distant glow.
  for(let plane=0;plane<3;plane++){
   let y0=556+plane*114,points=[[-112,1090]];
   for(let i=0;i<44;i++){
    let x=i*54-134,y=y0-116*pick()+81*sin(i*.36)+Math.max(-335,-Math.abs(x-857)*.27)+66*Math.cos(i*.12);
    points.push([x,y+52],[x+10,y],[x+41,y-18],[x+54,y+41])
   }
   points.push([2150,1090]);path(points,['#11497659','#13345e73','#102a5699'][plane])
  }
  glow(707,621,646,'#1fb5cb',.26);
  for(let i=0;i<10;i++){
   let x=i*235-90,y=804+sin(i*1.3)*97,h=170+pick()*75;
   box(x-21,y-h,42,h+160,9,'#10395e');dot(x,y-h,68,31,'#10395e');dot(x,y-h-10,52,14,'#14628a');
   for(let j=0;j<7;j++)box(x-43+14*j,y-h+1,7,8,2,'#75ded89a')
  }
  for(let i=0;i<3;i++){const y=587+55*i;line([[-84,y],[358,488,880,969,1461,629],[1741,545,2028,632]],'#134468',10-i*2);line([[-84,y],[358,488,880,969,1461,629],[1741,545,2028,632]],'#4bbbb979',2)}
 }
 function ledge(x,y,w,h,near){
  at(x,y,1,0,()=>{
   const base=near?'#111e3c':'#152b52',top=near?'#226376':'#1c5978',dark=near?'#0c1832':'#102444';
   path([[-w*.92,52],[w*.83,35],[w*.44,h],[-w*.48,h]],base);
   for(let i=0;i<13;i++){
    let a=w*(i-6)*.143,v=pick()*97,u=(pick()*.28+.64)*h;
    path([[a-47,v],[a+35,5],[a+41,v+143],[a*.7,u],[a-38,202]],i%2?dark:base);
    path([[a-39,v],[a-13,v+18],[a*.74,u*.72]],'#457d9730')
   }
   const edge=[[-w,0],[-w*.89,-36],[-w*.61,-43],[-w*.27,-66],[w*.46,-58],[w*.85,-31],[w,3],[w*.96,41],[w*.39,57],[-w*.67,70],[-w*.99,34]];
   path(edge,top,abyss,6);
   path([[-w,0],[-w*.49,16],[w*.38,9],[w,3],[w*.96,41],[w*.39,57],[-w*.67,70],[-w*.99,34]],base);
   for(let i=0;i<42;i++){let a=pick()*w*1.8-w*.91,v=pick()*38-30,r=pick()*12;dot(a,v,r,r*.44,'#40a1a48f')}
   for(let i=0;i<21;i++){
    let a=w*(i-10)*.084,v=pick()*42+19,u=pick()*146+54;
    line([[a,v],[a-3,v+u*.44,a+6,v+u]],'#15737f',3+pick()*8);
    dot(a+6,v+u,3,7,'#60fff3');if(i%3===0)glow(a+6,v+u,36,'#35efe1',.58)
   }
  })
 }
 function fern(x,y,s,r,bright){
  at(x,y,s,r,()=>{
   const edge=bright?'#309ead':'#195177',dark=bright?'#17647e':'#102b52',rib=bright?'#62d1b3':'#21819b';
   line([[0,0],[-5,-110,36,-170,1,-247]],dark,6);
   for(let i=0;i<13;i++){
    let a=i/13,h=63*(1-a*.57);
    at(13*sin(a*PI),-i*18-12,1,0,()=>{
     if(i%2)c.scale(-1,1);
     path([[0,0],[12,-29,h-15,-16,h,-55],[h+3,-20,h*.7,6,0,0]],dark,ink,2.4);
     path([[0,0],[14,-3,h*.75,-11,h,-55],[h-3,-12,h*.52,6,0,0]],edge);
     line([[0,-1],[h*.47,-6,h*.79,-23]],rib,1.8)
    })
   }
  })
 }
 function coral(x,y,s,r,pink){
  at(x,y,s,r,()=>{
   const dark=pink?'#973e69':'#604d96',lit=pink?'#ff8b72':'#ad90ff',pale=pink?'#ffdf98':'#b7eeff';
   const branches=[[[0,0],[-6,-62,19,-102,-7,-163]],[[2,-43],[-35,-48,-58,-70,-47,-102]],[[-39,-67],[-66,-58,-76,-85]],[[2,-71],[54,-75,69,-107,55,-142]],[[43,-88],[83,-91,84,-121]],[[8,-113],[-23,-111,-36,-125,-36,-146]],[[4,-128],[26,-127,30,-172]]];
   for(let j=0;j<2;j++)branches.forEach((a,i)=>line(a,j?lit:dark,(i===0?18:12)-j*6));
   for(let a of branches){let v=a[a.length-1];dot(v[v.length-2],v[v.length-1],6,7,pale)}
  })
 }
 function sponge(x,y,s,r){
  at(x,y,s,r,()=>{
   for(let i=0;i<5;i++){
    const h=37+pick()*80;
    at(i*25-50,0,1,(i-2)*.18,()=>{
     path([[-9,0],[-12,-h*.6,-20,-h],[20,-h],[12,-h*.6,9,0]],'#a45278',ink,3);
     path([[-16,-h],[-5,-h],[-6,-9]],'#f58077');
     dot(0,-h,22,10,'#ffae79',ink,3);dot(0,-h,14,5,'#662e5b');
     for(let j=1;j<5;j++)dot(4*sin(j*4),-h*j/5,3,4,'#592850')
    })
   }
  })
 }
 function reef(x,y,s){
  at(x,y,s,0,()=>{
   for(let i=0;i<12;i++)fern(i*41-220,pick()*59,.52+pick()*.98,(pick()-.5)*1.6,i%3===0);
   for(let i=0;i<5;i++)coral(i*105-228,35,.58+pick()*.58,(i-2)*.33,i%2);
   sponge(-109,38,.85,-.13);sponge(83,51,1.08,.12);
   for(let i=0;i<22;i++){
    let x=i*23-254,y=66+sin(i*1.7)*10,w=23+pick()*24;
    dot(x,y,w,w*.79,ink,abyss,3);dot(x,y-w*.5,w*.71,w*.21,'#234a6d')
   }
  })
 }
 function exterior(){
  // Glass sorting dome and airlock. Winged postmarks match the interior.
  const teal='#145277',bronze='#b86b47';
  for(let i=0;i<3;i++){
   let a=285+i*56;
   line([[a,265],[a+53,418,a+286,309,a+523,128]],ink,17);
   line([[a,265],[a+53,418,a+286,309,a+523,128]],i===1?gold:'#1e7993',5)
  }
  for(let s of [-1,1])at(s*255,82,s===-1?.89:1.04,0,()=>{
   box(-58,-126,116,318,33,'#193352',ink,7);box(-42,-114,17,278,8,teal);
   for(let i=0;i<6;i++)box(-59,-43+i*37,118,12,4,i%2?bronze:'#219895',ink,4);
   box(-44,-186,88,96,24,'#1b436b',ink,6);dot(0,-182,40,44,'#40cabd',ink,6);
   dot(-8,-196,17,8,cream);box(-62,-163,124,27,9,bronze,ink,6);
   for(let i=0;i<7;i++)box(-49+i*15,-158,8,13,3,gold);
   line([[0,-227],[0,-269]],ink,7);dot(0,-267,9,9,gold);glow(0,-267,48,'#ffd56d',.88)
  });
  box(-202,-15,404,271,53,'#284261',ink,8);
  for(let i=0;i<13;i++){
   let x=i*28-168;box(x-8,20,16,178,7,i%3?'#ffb855':'#ffa950',ink,4);
   box(x-4,33,6,109,3,cream)
  }
  dot(0,-28,204,182,wash(-201,0,'#92f3db','#31abbd','#245988'),ink,9);
  for(let i=-2;i<=2;i++){let x=76*i;line([[x*.49,-193],[x*1.14,-121,x,-12]],'#153657',7)}
  path([[-178,-91],[-106,-242,26,-199],[-96,-184,-151,-76]],'#c5fffaae');
  box(-91,-216,182,32,14,bronze,ink,7);box(-57,-252,114,42,12,teal,ink,6);
  line([[0,-256],[0,-333]],ink,6);dot(0,-334,14,14,gold,ink,5);glow(0,-334,69,'#ffb356');
  for(let y of [-24,41,185]){
   box(-230,y,460,37,14,bronze,ink,7);box(-219,y+5,437,7,3,gold);
   for(let i=0;i<17;i++)dot(-204+i*25,y+24,4,4,ink)
  }
  box(-89,36,178,213,84,'#122747',ink,8);box(-68,54,136,188,61,teal,gold,5);
  line([[0,60],[0,232]],ink,5);dot(0,163,32,32,bronze,ink,6);dot(0,163,19,19,jade,ink,5);
  for(let k=0;k<4;k++)box(-98-k*18,219+k*13,196+k*36,16,6,'#286584',ink,4);
  insignia(0,-43,1.22);glow(0,-38,169,'#ffbf6a',.19)
 }
 function divePaint(){
  current();
  ledge(193,543,272,651,false);reef(54,492,.84);
  for(let j=0;j<3;j++){
   let x=119+j*83,y=475-pick()*119,h=491-y;
   box(x-13,y,26,h,10,'#1e476c',ink,3);dot(x,y,27,12,'#3392a7',ink,4);
   dot(x,y-4,19,6,'#96ffff');glow(x,y-4,64,'#3fefff',.62)
  }
  ledge(1534,734,482,602,true);
  at(1503,455,.914,0,exterior);
  fern(1238,701,.81,-.48,true);fern(1763,731,1,.43);coral(1219,720,.74,-.6,true);sponge(1672,726,.74,.12);
  for(let x of [1264,1764]){let y=729;line([[x,y],[x,y-75]],ink,6);dot(x,y-77,9,9,gold);glow(x,y-78,42,'#ffbf72')}
  path([[-126,703],[235,661,289,988,651,972],[912,955,1019,1158,1383,983],[1582,924,1996,795,2100,833],[2110,1100],[-142,1100]],wash(688,1080,'#16355b',abyss));
  reef(138,889,1.51);reef(1790,952,1.36);
  for(let i=0;i<15;i++){
   let x=i*158-125,y=1101-141*(1-Math.sin(i/15*PI));
   fern(x,y+76,.47+pick()*.42,(pick()-.5)*1.17,false)
  }
  glow(792,1004,475,'#6a68ff',.26)
 }
 function chamber(){
  box(-114,0,2160,1080,0,wash(0,970,'#0c1932','#273658','#352744','#201a36'));
  for(let i=0;i<20;i++){let x=i*120-139;box(x,0,109,900,20,i%2?'#362f4d':'#292948',ink,5);box(x+7,93,7,621,1,'#664059')}
  // Bronze pressure ribs and patinated vertical pipes.
  for(let s of [-1,1])at(960,0,1,0,()=>{
   c.scale(s,1);
   for(let i=0;i<4;i++){
    let x=403+i*59;
    box(x,-30,57,823,22,'#245274',ink,7);box(x+8,-7,11,761,4,'#67acb7');
    for(let k=0;k<6;k++)box(x-7,53+k*136,68,33,8,'#844858',ink,5);
   }
   for(let i=0;i<3;i++){let x=822+i*57;box(x,-44,50,914,8,'#975044',ink,7);box(x+7,-15,7,780,2,'#d78955')}
   for(let k=0;k<5;k++)box(801,138+k*147,222,39,9,'#354064',ink,7);
   line([[101,33],[312,316,802,247,1035,120]],ink,17);
   line([[81,63],[395,258,729,337,1041,118]],ink,10)
  });
  // Inspection window.
  at(960,459,1,0,()=>{
   for(let [r,k] of [[476,'#67384b'],[455,'#c2784d'],[427,'#374565'],[394,'#0c2543'],[377,'#32868d'],[360,'#80e4df']])dot(0,0,r,r,k,ink,8);
   dot(0,0,437,437,null,'#ffb963',6);
   for(let i=0;i<56;i++){
    at(0,0,1,i*turn/56,()=>{
     box(-11,399,22,22,6,i%4===0?'#84fef3':'#192e50',ink,3);dot(0,446,6,6,'#edac68',ink,3);
     if(i%7===0){box(-24,347,48,57,9,'#7b514f',ink,6);box(-16,353,32,14,4,gold)}
    })
   }
   c.save();dot(0,0,348,348,ink);c.clip();c.translate(-960,-459);
   current();fern(740,779,.86,-.16,true);fern(1103,799,.71,.3);coral(764,783,.8,-.52,true);
   path([[649,443],[702,383,745,258,858,158],[906,158],[699,551],[638,524]],'#bfffff20');
   path([[736,554],[947,137],[974,136],[769,556]],'#d2fffc16');
   c.restore();
   for(let s of [-1,1]){
    let x=226*s;
    line([[x,-257],[x*.75,0,x,257]],'#133351',14);line([[x,-257],[x*.75,0,x,257]],'#417082',4)
   }
   line([[-302,169],[0,121,302,169]],'#143253',13);line([[-302,169],[0,121,302,169]],'#57939f',3)
  });
  // Postal pigeonholes with removable brass labels.
  for(let side of [-1,1])at(960,0,1,0,()=>{
   if(side<0)c.scale(-1,1);
   box(490,184,461,670,52,'#572e41',ink,10);
   box(504,202,432,641,41,'#99523f',ink,7);
   box(521,224,398,614,23,'#302239',ink,7);
   for(let j=0;j<5;j++)for(let i=0;i<3;i++){
    const x=542+i*122,y=247+j*106;
    box(x-6,y-7,122,104,11,'#664056',ink,5);box(x+2,y,105,73,11,'#1e213d',ink,5);
    for(let k=0;k<3;k++)box(x+11,y+39+k*8,83,4,0,'#64526a');
    if(pick()>.23){
     const n=1+Math.floor(pick()*2.2);
     for(let q=0;q<n;q++)envelope(x+48+pick()*13,y+23+q*7,.74,(pick()-.5)*.24)
    }
    box(x-2,y+55,114,36,7,'#ad6245',ink,5);
    box(x+24,y+61,59,20,4,gold,ink,3);box(x+33,y+68,40,5,1,'#6e4648')
   }
   for(let x of [477,927]){
    box(x,197,36,623,10,'#b67349',ink,6);box(x+4,205,7,596,4,'#eeaa5f');
    for(let i=0;i<4;i++)box(x-6,226+i*166,48,30,7,'#258194',ink,4)
   }
   box(463,174,507,55,18,'#943f34',ink,8);box(475,181,483,12,4,'#ffb16e');
   box(643,169,152,52,15,'#174165',ink,6);for(let i=0;i<7;i++)box(659+18*i,182,11,25,4,i%3?jade:gold);
   box(461,766,508,76,15,'#1a3055',ink,8);box(469,751,492,32,9,'#cb7648',ink,6);
   line([[486,757],[945,757]],gold,4);
   glow(724,226,257,'#ff9249',.23)
  });
  // Cart transfer dais and decorative tile inlays.
  box(-112,836,2160,255,0,wash(836,1080,'#655065','#344263','#18223d'),ink,6);
  for(let j=-12;j<=12;j++)line([[960+j*93,836],[960+j*192,1081]],ink,4);
  for(let y of [866,915,991,1073]){
   box(-110,y,2160,5,0,ink);box(-110,y+5,2160,2,0,'#887389')
  }
  dot(960,929,730,106,'#122543',ink,7);dot(960,925,681,87,'#293b5b','#cc8350',7);
  dot(960,922,595,71,null,'#6f98a6',5);
  for(let i=0;i<44;i++)dot(960+635*cos(i*turn/44),923+77*sin(i*turn/44),11,3,i%4===0?gold:'#5b7088');
  for(let side of [-1,1])at(960,0,1,0,()=>{
   c.scale(side,1);box(413,793,594,66,8,'#182845',ink,7);
   for(let j=0;j<17;j++)box(436+j*35,811,18,23,4,j%3===0?gold:'#326387');
   box(782,890,327,208,20,'#784450',ink,8);box(794,905,267,159,9,'#24425c',ink,7);
   for(let j=0;j<5;j++)box(821,925+j*26,220,10,5,ink);
   box(760,869,286,45,11,'#c37345',ink,8);box(764,875,273,9,3,gold);
   for(let i=0;i<5;i++)envelope(864+i*4,850-i*9,1.22,-.025*i)
  });
  // Transparent overhead pneumatic courier rail.
  for(let [y,h,r,f] of [[-36,162,28,'#192e4a'],[-17,139,25,'#b06a47'],[5,98,17,'#195476']])box(-117,y,2150,h,r,f,ink,7);
  for(let i=0;i<42;i++)box(-60+i*51,81,39,7,3,'#388d98');
  for(let i=0;i<11;i++){let x=-40+i*200;box(x-15,-16,30,156,9,'#b7704a',ink,6);box(x-9,8,7,81,2,'#ffc578')}
  box(-124,14,2170,7,1,'#91d7ce85');
  dot(960,95,96,96,'#a55b3e',ink,8);dot(960,95,83,83,'#463454',gold,7);
  insignia(960,95,1.22)
 }
 function fish(x,y,s,phase,direction,warm){
  at(x,y,s,.095*sin(phase*.5),()=>{
   if(direction<0)c.scale(-1,1);
   const upper=warm?'#fd9960':'#44d6cd',under=warm?'#df5571':'#21879d',shine=warm?'#ffe89f':'#9afcef';
   const tail=-69+13*sin(phase);
   path([[-28,-5],[tail,-22],[tail+8,1],[tail,22],[-27,7]],under,ink,4);
   path([[-21,-13],[-14,-35],[18,-18]],under,ink,3);
   path([[-42,0],[-13,-31,22,-26,40,-2],[23,31,-16,26,-42,0]],upper,ink,4);
   path([[-36,2],[5,11,32,-1],[10,23,-12,22,-36,2]],shine);
   line([[-8,-17],[-1,-3,-9,16]],under,7);
   dot(20,-5,6.2,6.2,ink);dot(22,-7,2.1,2.1,cream)
  })
 }
 function school(t,d,inside){
  const n=inside?6:11;
  for(let i=0;i<n;i++){
   let f=i%3,dir=i%4===0?-1:1,span=inside?923:2310,offset=inside?500:-200;
   let x=offset+loop(t*(.2+dir*(47+f*10))+i*133.6,span);
   let y=(inside?278:140)+(i%6)*(inside?45:101)+31*sin(t*.71+i*1.78)+7*sin(t*1.57+i);
   fish(x+d,y,(inside?.41:.52)+f*.16,t*6+i,dir,i%3===1)
  }
 }
 function medusa(x,y,s,t){
  at(x,y,s,.083*sin(t),()=>{
   const r=1+.09*sin(t*2.7),v=38/r;
   for(let i=0;i<5;i++){
    const x=(i-2)*19,a=21*sin(t*2.23+i),z=131+34*cos(i*2.5);
    const pts=[[x,-7],[x+a,z*.31,x-a,z*.57,x+a*.64,z]];
    line(pts,'#8061ca',7);line(pts,'#ffb5f0',2.4)
   }
   c.scale(r,1/r);
   path([[-77,0],[-76,-103,70,-107,77,0],[51,19,29,6],[0,24,-33,6],[-63,17,-77,0]],'#8467ddec','#efa6ff',4);
   path([[-60,-24],[-31,-76,17,-80,60,-26],[14,-51,-25,-57,-60,-24]],'#ffd4fc');
   for(let i=0;i<6;i++)dot(i*23-59,-6+4*cos(i),7,5,'#ffbedf');
   glow(0,-v*.76,116,'#e28aff',.42)
  })
 }
 function foam(t,d,n,interior){
  for(let i=0;i<n;i++){
   const k=i%6,span=interior?930:1170,y=span-21-loop(t*(26+k*8)+i*116.31,span);
   const x=(interior?571:0)+loop(i*181.04,interior?778:1911)+13*sin(t*1.3+i)+17*cos(t*.62+i*2)+d;
   const r=2.1+1.3*k;dot(x,y,r,r,'#a1faff0f','#94fcff85',1.45);
   if(k>=2)dot(x-r*.32,y-r*.39,r*.27,r*.23,'#edffffbc')
  }
 }
 function marine(t,d,power){
  const z=loop(t*21,2640);
  medusa(z-204,308+63*cos(t*.82),.92,t);
  medusa(z-318,413+49*cos(t*.82+2),.54,t+.6);
  medusa(1868-loop(t*17+452,2260),664+42*sin(t*.87),.59,t*.92);
  school(t,d,false);foam(t,d*1.46,28,false);
  for(let i=0;i<12;i++){
   let k=Math.max(0,sin(t*1.1+i*3.1))**4;
   if(k>.025)star((i*423+80)%1930,98+(i*91)%632,2+k*8,cream)
  }
  if(power>.01){
   const x=1503+d,y=150;
   glow(x,y,81,'#ffc165',power*(.52+.47*sin(t*3)));
   star(x,y,20+6*sin(t*3),cream)
  }
 }
 function exchange(t,d,power){
  c.save();
  c.beginPath();c.arc(960+d,459,344,0,turn);c.clip();
  school(t,d,true);foam(t,d*1.14,19,true);
  // Fish move behind the two vertical mullions and the curved sill.
  at(960+d,459,1,0,()=>{
   for(let s of [-1,1]){
    let x=226*s;
    line([[x,-257],[x*.75,0,x,257]],'#133351',14);line([[x,-257],[x*.75,0,x,257]],'#417082',4)
   }
   line([[-302,169],[0,121,302,169]],'#143253',13);line([[-302,169],[0,121,302,169]],'#57939f',3)
  });
  c.restore();
  // Clip moving parcels to the glass panes, even as they span two panes.
  c.save();c.beginPath();
  for(let i=0;i<11;i++){
   let x=i*200-21+d,w=162;
   if(i===4)w=82;
   if(i===5){x+=81;w=81}
   c.rect(x,8,w,88)
  }
  c.clip();
  for(let i=0;i<5;i++){
   let x=loop(225*t+477*i+29*sin(i*2),2385)-234+d;
   envelope(x,52,.9,.025*sin(t*8+i))
  }
  c.restore();
  for(let side of [-1,1]){
   const x=960+d+713*side;
   for(let i=0;i<7;i++){
    let a=power*clamp(.15+.85*sin(5*t-i*.85));
    if(a>.16){const before=c.globalAlpha;c.globalAlpha=before*a;box(x-54+18*i,182,11,25,4,cream);c.globalAlpha=before}
   }
  }
  if(power>.05){glow(960+d,95,114,'#ffc678',.22*power);star(994+d,73,6+6*sin(t*3),cream)}
 }
 function painting(id){
  if(layers.has(id))return layers.get(id);
  const surface=createCanvas(2048,1080),old=c;seed=id==='post'?5193:8609;
  try{
   c=surface.getContext('2d');c.translate(64,0);c.lineJoin='round';c.lineCap='round';
   if(id==='post')chamber();else divePaint();
   layers.set(id,surface)
  }finally{c=old}
  return surface
 }
 function bind(ctx,fn){
  const before=c;c=ctx;c.save();c.lineJoin='round';c.lineCap='round';
  try{fn()}finally{c.restore();c=before}
 }
 function frame(ctx,id,t,opt={}){
  if(id!=='post'&&id!=='dive')throw Error('Unknown ocean set '+id);
  const power=clamp(opt.power??1),panic=clamp(opt.panic||0),drift=Math.max(-1,Math.min(1,opt.drift||0)),d=Math.round(58*drift);
  bind(ctx,()=>{
   c.drawImage(painting(id),d-64,0);
   if(id==='post')exchange(t,d,power);else marine(t,d,power);
   if(panic>.01){
    c.globalAlpha*=panic*(.56+.37*sin(t*4.86));
    box(0,0,1920,363,0,wash(0,363,'#ff314c98','#ff345900'));
    for(let x of [247,1673]){glow(x+d,193,239,'#ff424e');box(x+d-55,185,118,16,6,'#ffe7ba')}
   }
  })
 }
 // Pip's keepsake is a blue envelope with a hand-turned crescent on the stamp.
 function hero(ctx,x,y,s=1,r=0){
  bind(ctx,()=>at(x,y,s,r,()=>{
   box(-140,-89,280,178,14,'#2189c8',ink,9);
   path([[-135,-74],[-3,24],[135,-74],[135,-83],[-135,-83]],'#61ceea');
   path([[-135,78],[0,-9],[135,78],[133,82],[-132,82]],'#4394db',ink,4);
   path([[-133,-80],[132,-80],[11,28],[-1,39,-14,28]],'#73dded',ink,6);
   line([[-119,-72],[100,-72]],'#c5fbff',6);
   for(let i=0;i<13;i++)line([[-118+i*19,67],[-109+i*19,67]],i%2?cream:'#1b4a81',6);
   dot(0,21,24,24,'#c64342',ink,5);dot(-2,17,17,17,red,'#e79561',2);
   star(-1,17,12,cream);
   at(92,-39,1,-.18,()=>{
    box(-29,-35,58,70,2,cream,ink,4);
    for(let i=0;i<6;i++)for(let a of [-1,1])dot(a*27,-27+i*10.8,2,2,'#ac6b50');
    box(-21,-29,42,58,3,'#fffada','#d8a66a',2);
    at(-1,-1,1,.42,()=>{
     path([[10,-20],[-22,-16,-23,18,8,21],[-5,12,-4,-11,10,-20]],'#204b92');
     star(9,1,7,'#307bc9')
    })
   })
  }))
 }
 function cart(ctx,x,y,s=1,t=0){
  bind(ctx,()=>at(x,y,s,0,()=>{
   dot(0,118,203,21,'#000c293d');
   for(let side of [-1,1])at(119*side,82,1,t*3.1,()=>{
    dot(0,0,42,42,ink,abyss,6);dot(0,0,31,31,'#397596','#71daf7',5);
    for(let i=0;i<6;i++)dot(cos(i*PI/3)*21,sin(i*PI/3)*21,4,4,ink);
    dot(0,0,12,12,gold,ink,4)
   });
   line([[-130,-21],[-202,-107],[-250,-107]],ink,19);line([[-130,-21],[-202,-107],[-250,-107]],'#23689a',9);
   box(-256,-119,55,22,10,'#ee9357',ink,5);
   box(-176,-52,352,118,26,'#16436c',ink,8);
   dot(0,-50,182,32,abyss,ink,7);
   for(let i=0;i<7;i++)envelope((i-3)*42,-72+9*cos(i),.9,(i-3)*.17);
   box(-177,-46,354,96,23,'#247abb',ink,7);
   box(-192,-62,384,30,11,'#57d2ef',ink,7);box(-178,-55,352,7,3,'#bbfff9');
   for(let a of [-1,1])for(let i=0;i<3;i++)box(134*a-24,-18+i*19,48,9,4,'#164269');
   box(-179,44,358,22,10,'#265b87',ink,7);
   insignia(0,0,.79);
   dot(169,22,10,10,gold,ink,4);glow(169,22,32,'#ffb356',.62)
  }))
 }
 frame.mail=hero;frame.cart=cart;
 return frame
})();
const drawMail=drawOcean.mail,drawCart=drawOcean.cart;
module.exports={drawOcean,drawMail,drawCart};
