(function(){let mods={"@napi-rs/canvas":{createCanvas(w,h){let c=document.createElement("canvas");c.width=w;c.height=h;return c}}};const require=n=>mods[n];
{let module={exports:{}};
'use strict';
// Cluster City • cast 01. Vector cels in head-local space. Coordinates grow down.
const ink='#121934', ice='#7EF9EE', snow='#FFF6E7', pearl='#C4DDDF',
      coral='#FF604F', gold='#FFBB42', sea='#19607C', plum='#2A2447';
const paths=new Map();
const cmd={M:'moveTo',L:'lineTo',Q:'quadraticCurveTo',C:'bezierCurveTo',Z:'closePath'};
function drawActor(c,id,t,opt={}){
  const {sin:S,PI,abs}=Math;
  const {mood='neutral',shape='rest',pose='idle',look=.45}=opt;
  const open=Math.min(1,Math.max(0,+opt.mouth||0));
  const rin=id==='Rin', pip=id==='Pip', ai=id==='Luma';
  if(!rin&&!pip&&!ai&&id!=='Sol') throw new Error('Uncast role '+id);
  const a=t+[0,1.51,2.95,4.27][rin?0:pip?1:ai?2:3],
        run=pose==='run',shock=mood==='shock',scared=mood==='fear'||shock,
        sad=mood==='sad',joy=mood==='joy',mad=mood==='angry',think=mood==='think',
        gait=run?S(13*a):0, beat=S(3*a), worry=scared?S(23*a)*1.3:0,
        nod=open*(3+S(9*a)*2), rise=run?-14*gait*gait:beat*2+worry,
        lean=run?-.18:sad?.12:think?-.12:shock?-.13:.03,
        bob=rise+nod+S(2*a)*1.4;
  const blinkCycle=(a+.14*S(1.7*a))%3.79;
  const lid=Math.min(1,abs(blinkCycle-.18)*12,abs(blinkCycle-(a%12<4?.456:10))*15);
  function frame(x,y,d=0,sx=1,sy=sx){c.save();c.translate(x,y);if(d)c.rotate(d);if(sx!==1||sy!==1)c.scale(sx,sy)}
  function done(){c.restore()}
  function paint(f,s,w){if(f){c.fillStyle=f;c.fill()}if(s&&w>0){c.strokeStyle=s;c.lineWidth=w;c.stroke()}}
  function p(d,f,s=ink,w=5){
    let segs=paths.get(d);
    if(!segs){segs=d.match(/[MLQCZ][^MLQCZ]*/g).map(k=>[cmd[k[0]],(k.slice(1).match(/-?[.0-9]+/g)||[]).map(Number)]);paths.set(d,segs)}
    c.beginPath();for(let i=0;i<segs.length;i++){const seg=segs[i];c[seg[0]](...seg[1])}paint(f,s,w)
  }
  function ell(x,y,rx,ry,f,s=false,w=4,d=0){c.beginPath();c.ellipse(x,y,rx,ry,d,0,PI*2);paint(f,s,w)}
  function line(s,w,x,y,...a){c.beginPath();c.moveTo(x,y);for(let i=0;i<a.length;i+=2)c.lineTo(a[i],a[i+1]);paint(false,s,w)}
  function curve(s,w,...a){c.beginPath();c.moveTo(a[0],a[1]);c.quadraticCurveTo(...a.slice(2));paint(false,s,w)}
  function mouth(x,y,k=1,bot=false){
    let wide=(shape==='round'?.52:shape==='wide'?1.14:.95)*(scared?.86:1);
    frame(x,y,0,k*wide,k);
    let hi=bot?ice:ink;
    if(open<.065&&!shock){
      if(scared) p('M-16 0 Q-8 -7 0 0 Q10 6 16 -1',false,hi,4);
      else if(think) line(hi,4,-10,3,7,-1);
      else curve(hi,4,-19,0,0,(sad||mad)?-11:joy?17:9,18,-2);
    }else{
      const h=Math.max(5,open*30,shock?11:0);
      if(bot){
        ell(0,0,13,h*.55,hi);
        if(h>12)ell(0,1,7,h*.29,ink)
      }else if(scared||shape==='round'||sad||mad||think){
        const half=shock?13:shape==='round'?15:think?16:18;
        // A dropped jaw for surprise. Compression shifts the upper lip for concern.
        frame(0,h*.10,0,half/18,Math.max(7,h)/24);
        p('M-18 2 C-18 -14 18 -20 18 2 C17 15 -18 17 -18 2Z','#481630',ink,4);
        p('M-12 6 Q-5 0 11 5 Q3 13 -12 6Z','#F07879',false);
        if(shape!=='round'&&!shock)p('M-13 -2 Q0 -15 14 -3 Q-2 0 -13 -2Z',snow,false);
        done();
      }else{
        frame(0,-h*.23,0,1,h/28);
        p('M-20 1 Q2 -4 19 0 Q18 28 1 28 Q-15 28 -20 1Z','#471831',ink,3.8);
        p('M-12 17 Q0 11 14 18 Q2 34 -12 17Z','#FF7D86',false);
        if(shape!=='round')p('M-17 2 Q0 -1 16 2 L14 7 Q0 11 -15 7Z',snow,false);
        done();
      }
    }
    done();
  }
  function eyes(x,y,k,side,bot=false){
    const l=lid*(think&&side<0?.65:mad?.81:scared?1.12:1), hue=ai?'#FFE9FE':pip?ice:rin?'#C16337':'#1C9C97';
    frame(x,y,0,k,k);
    if(l<.24||(joy&&S(a*2.7)>.927)){
      curve(bot?hue:ink,5,-18,0,0,joy?-20:7,18,0)
    }else{
      frame(0,0,0,1,l);
      if(bot){
        const off=look*4;
        ell(off,0,11,19,hue);ell(off+2,-8,6,6,'#FFFFFF');
        if(!ai)ell(off+1,12,6,4,'#47CCCE');
        if(sad)curve('#FFFFFF',3,off-10,13,off,9,off+11,13);
      }else{
        ell(0,0,22,25,'#FFFAEB',ink,3.5);
        frame(look*5.7+(S(a*2)>.93?-1:0),sad?5:think?-4:1,0,scared?.77:1);
        ell(0,0,14.4,19,hue,ink,2.6);
        ell(0,-3,11.5,15,ink);
        ell(-5,-10,5.3,6,'#FFFFFF');
        ell(6,6,2.1,2.7,'#FFF7BD');
        done();
        curve(ink,rin?5:4,-21,-11,-6,-37,17,-18);
        if(rin)line(ink,3.8,side*17,-16,side*25,-21);
      }
      done();
    }
    let tilt=(mad?-1:scared||sad?.81:think?(side===1?-.4:.75):.19)*side;
    frame(0,(bot?-29:-36)+(mad?10:scared?-5:think?-4*side:0)+S(3*a+side)*1.7-open*4,tilt*.46);
    curve(bot?hue:ink,bot?3.5:rin?6:8,-16,1,-1,-6,16,0);done();done()
  }
  c.save();c.lineJoin='round';c.lineCap='round';
  if(pip){
    const tilt=.07*S(3*a)+lean+(run?.16:0);
    // Folding brass legs and split-toe shoes.
    for(const s of [-1,1]){
      frame(s*32,71+rise,-s*gait*.75);
      line(ink,16,0,0,0,42);
      ell(5,44,19,10,sea,ink,5);line(ice,3,-7,43,3,40);done()
    }
    frame(0,bob,tilt);
    frame(-41,64,.18*S(a*5)+(run?.6:0));
    p('M10 -4 Q-23 11 -60 3 L-50 17 L-65 28 Q-16 33 8 15Z',coral);
    line(gold,5,-39,10,-44,23);done();
    for(const s of [-1,1]){
      let active=s===1&&(pose==='point'||pose==='wave'||pose==='reach');
      frame(s*58,30,0,s,1);
      const wave=active&&pose==='wave';
      if(wave){
        // Keep the glove outside the shell while signalling the ferry.
        line(ink,17,0,0,31,-12);line(sea,8,7,-4,31,-12);
        c.translate(31,-12);c.rotate(-1.39+.41*S(8*a));
      }else c.rotate(active?-.35:pose==='shrug'?-.72:run?gait*.8:.67+.16*beat);
      line(ink,17,0,0,39,0);line(sea,8,5,-1,35,-1);
      if(wave){
        ell(39,0,14,14,ice,ink);ell(39,-7,7,5,snow);
        line(ink,9,47,-8,55,-11);line(ice,5,45,-8,55,-11);
        line(ink,9,49,1,58,2);line(ice,5,47,1,58,2)
      }else{ell(40,0,13,16,ice,ink);ell(39,-7,7,5,snow)}
      done()
    }
    // Lamp on a sprung stem.
    frame(0,-74,.16*S(4*a)+gait*.35);
    line(ink,13,0,0,0,-29);line(gold,5,-2,0,-2,-29);
    ell(0,-34,19,19,coral,ink);ell(0,-36,16,14,gold);
    ell(-2,-38,11+2*beat,10+beat,'#FFF7BA');ell(-7,-41,5,4,'white');done();
    p('M-66 37 Q-83 -70 -23 -81 Q63 -95 71 -29 Q85 40 56 70 Q-4 96 -53 68Z','#2E9899');
    p('M-61 36 Q-74 -68 -19 -79 Q57 -89 67 -29 Q76 40 32 56 Q-9 69 -61 36Z','#81F1CF',false);
    p('M-59 -18 Q-54 -77 8 -73',false,'#D6FFF1',7);
    p('M-44 -9 Q-44 -41 -10 -46 Q56 -59 63 -21 Q78 32 36 42 Q-38 55 -44 -9Z',ink,'#D3FFF2',4);
    eyes(-13,-3,.82,-1,true);eyes(42,-6,.76,1,true);
    mouth(18,21,.58,true);
    ell(-25,20,9,4,coral);ell(52,15,7,4,coral);
    p('M-61 44 Q-18 68 58 45 Q74 55 60 69 Q-7 99 -62 68 Q-73 52 -61 44Z','#F67F2F');
    p('M-58 52 Q-11 71 52 51',false,gold,6);
    ell(-43,60,15,14,coral,ink);
    done()
  } else if(ai){
    frame(0,5*S(3*a)+worry,.04*S(a*2)+lean*.65);
    const top='#DFCBFF',violet='#8665EA',shade='#4D429B';
    for(const s of [-1,1]){
      frame(44*s,-3,0,s,1);c.rotate(.17*S(a*6+s*.3)+(pose==='shrug'?-.45:pose==='wave'&&s>0?-.44+.35*beat:pose==='point'&&s>0?-.28:0));
      p('M-6 10 Q22 -41 98 -39 L83 -20 L61 -2 L10 29Z',violet);
      p('M13 1 Q38 -33 90 -36 L64 -18Z',top,false);
      p('M8 16 L77 -7 Q47 48 10 54Z',shade);
      p('M22 24 L64 3 Q46 27 23 36Z',ice,false);
      ell(74,-20,6,5,ice,ink,2);done()
    }
    // Segmented tail and compass crown.
    frame(0,53,.15*S(4*a));p('M-15 1 L0 42 L20 -5Z',violet);line(ice,4,-2,10,0,24);done();
    p('M-62 -14 Q-36 -53 0 -71 Q51 -45 66 -10 Q50 36 3 68 Q-51 37 -62 -14Z',violet);
    p('M-58 -13 Q-34 -50 0 -68 L-12 -40 L-42 -14Z',top,false);
    p('M-53 4 L-13 30 L2 62Z',shade,false);
    p('M-41 -19 Q8 -52 53 -17 Q57 17 10 35 Q-35 22 -41 -19Z',ink,top,3.2);
    eyes(-11,-3,.64,-1,true);eyes(30,-3,.64,1,true);
    mouth(10,17,.47,true);
    frame(0,-74+beat*3,S(a*2)*.25);
    p('M-12 -9 L0 -23 L12 -8 L0 5Z',ice,ink,4);done();
    for(const s of [-1,1])ell(5+s*29,33,5,5,(beat>.25||open>.1)?ice:top);
    done()
  } else {
    const suit=rin?snow:gold, dark=rin?'#C75A53':'#A65636',trim=rin?coral:sea,
      hand=rin?coral:sea,skin=rin?'#8D433A':'#D4804E',light=rin?'#B55D40':'#FEB17A',shadow=rin?'#783839':'#AE5541';
    // Hips, knee hinges and feet. Ground pivot is at y=340.
    for(const s of [1,-1]){
      frame(s*28,204+rise,-s*gait*.85+s*.035);
      line(ink,46,0,0,1,55);line(sea,36,0,0,1,55);
      frame(1,55,run?Math.max(0,-gait*s)*.95:0);
      line(ink,43,0,0,0,57);line(sea,34,0,0,0,57);
      p('M-19 18 L20 18 L21 48 Q46 49 40 76 L-20 76Z',plum);
      p('M-17 24 L18 24 L19 37 L-17 37Z',trim,false);
      line(ice,4,-15,66,33,66);line(pearl,4,-14,31,-13,50);ell(6,0,17,12,suit,ink);
      done();done()
    }
    frame(run?15:0,rise,-.025+gait*.045);
    // Shoulder and elbow pivots. The far hand performs most blocking.
    function arm(s){
      let up=.23+.065*S(2*a+s),lo=.06;
      if(run){up=-gait*1.1;lo=s*.94}
      else if(pose==='wave'&&s===1){up=1.36;lo=1.45+.32*S(8*a)}
      else if(pose==='point'&&s===1){up=1.26;lo=.62}
      else if(pose==='reach'&&s===1){up=1.04;lo=.45+.16*beat}
      else if(pose==='shrug'){up=1.09;lo=1.18}
      else if(pose==='hold'||(think&&s===-1)){up=.45;lo=-2.00+.06*beat}
      frame(s*45,124,0,s,1);c.rotate(-up);
      line(ink,46,0,0,0,49);line(suit,36,0,0,0,49);line(trim,9,-14,13,15,13);
      line(ice,3,14,19,14,38);
      frame(0,48,-lo);
      line(ink,42,0,-2,0,46);line(suit,33,0,1,0,45);
      line(trim,13,-13,36,13,36);line(ice,4,-12,32,12,32);
      frame(0,60,.13*S(a*3));
      if(pose==='point'&&s===1){
        p('M-16 -9 Q-3 -23 14 -11 L16 11 Q16 19 1 16 L-1 35 Q-11 41 -13 31Z',hand,ink,4)
      }else if(pose==='shrug'||(s===1&&(pose==='wave'||pose==='reach'))){
        p('M-17 -12 Q0 -20 16 -12 L19 14 Q18 30 9 23 Q3 33 -4 25 Q-15 30 -15 13 Q-31 13 -26 2Z',hand,ink,4);
        line(ink,3,8,12,9,23);line(ink,3,-5,13,-4,25)
      }else{
        ell(0,1,19,20,hand,ink);ell(-13,-3,9,11,hand,ink,3)
      }
      line(ice,3,9,-8,12,3);
      done();done();done()
    }
    arm(1);
    p('M-55 103 Q0 76 54 105 L49 206 Q0 229 -49 206Z',dark);
    p('M-53 108 L0 85 L49 105 L37 197 L-37 197Z',suit,false);
    p('M-49 113 L14 137 L50 105 L48 126 L17 155 L-49 127Z',trim,ink,3.3);
    line(ink,4,16,150,16,200);
    p('M-48 188 Q-4 199 49 189 L48 210 Q-3 222 -48 209Z',plum);
    p('M0 191 L32 191 L32 213 L0 213Z',pearl,ink,3);
    line(sea,4,10,202,23,202);line(ice,4,-32,198,-17,200);
    ell(-18,159,15,15,sea,ink,3);
    p('M-26 162 L-18 149 L-9 162 L-18 159Z',ice,false);
    arm(-1);
    done();
    frame(run?23:0,bob,lean+.027*S(3.14*a)+open*.024);
    // Back silhouette.
    if(rin){
      for(const [x,y,r] of [[-71,-56,54],[-33,-94,50],[34,-89,46],[70,-62,32],[-78,-6,41]]){
        frame(x,y+beat*2,0,r/50);
        p('M-43 16 C-62 -5 -44 -39 -25 -37 C-13 -60 16 -53 23 -39 C50 -42 62 -8 48 8 C56 36 27 53 7 44 Q-38 60 -43 16Z',plum);
        p('M-47 -5 Q-42 -35 -26 -30 Q-14 -53 7 -44',false,'#578BA3',5);
        p('M-15 -25 Q-5 -39 7 -30 M11 -27 Q30 -30 32 -17',false,'#514670',7);done()
      }
      p('M-86 12 Q-92 -110 24 -104 Q73 -104 92 -52 L-14 -42 L-60 13Z',coral);
      p('M-78 -17 Q-65 -88 18 -96',false,gold,6);
    }else{
      p('M-71 56 Q-97 20 -90 -27 L-107 -18 L-97 -64 L-116 -80 Q-85 -84 -62 -107 Q15 -161 86 -110 L99 -120 Q124 -68 88 -21 L48 58Z',plum);
    }
    // Face and jaw.
    frame(0,open*1.3,0,1,1+open*.019);
    p('M-63 -15 Q-53 -83 16 -82 C79 -87 100 -46 99 15 Q118 59 82 81 Q62 103 29 99 Q-37 96 -63 44Z',skin);
    p('M-31 -37 Q30 -91 81 -43 Q96 -16 94 18 Q114 60 67 86 Q7 98 -25 59 Q-45 38 -31 -37Z',light,false);
    p('M-48 -2 Q-75 -25 -88 1 C-102 39 -66 54 -44 39',skin);
    p('M-77 11 Q-66 0 -57 19 L-66 24',false,shadow,6);
    p('M-87 5 Q-91 29 -71 38',false,ice,4);
    p('M-37 54 Q-21 94 34 95',false,rin?'#E88F66':'#FFD090',4);
    if(rin){
      p('M-66 5 Q-79 -39 -37 -69 Q-1 -100 58 -84 Q92 -86 100 -55 Q94 -37 76 -46 Q73 -37 54 -44 Q41 -50 46 -66 Q32 -50 12 -51 Q-4 -46 -13 -57 Q-9 -42 -26 -40 Q-18 -14 -40 -17 Q-35 11 -52 13Z',plum);
      p('M-52 -33 Q-32 -81 15 -75 M58 -72 Q80 -75 84 -61',false,'#514670',6);
      frame(-69,40,.12*beat);
      ell(0,1,8,9,gold,ink,3);ell(0,15,6,9,ice,ink,3);done()
    }else{
      p('M-60 22 L-71 -26 Q-87 -58 -52 -88 Q-16 -128 29 -117 Q76 -112 101 -127 Q115 -57 57 -50 L65 -68 Q25 -37 -29 -48 L-28 -29 L-42 -33 L-45 21Z',plum);
      p('M-99 -76 Q-72 -81 -56 -102 Q-22 -127 16 -124 Q-20 -112 -43 -85Z','#39718A',false);
      p('M-52 -65 Q-13 -105 14 -100 Q55 -90 92 -108 Q68 -86 15 -81 Q-28 -78 -52 -65Z','#4E5675',false);
      p('M-84 -23 L-91 -58 M-99 -79 Q-83 -82 -67 -99',false,ice,4);
      p('M13 88 Q40 97 60 86 L54 96 Q33 105 13 88Z',plum,ink,2);
    }
    ell(1,42,15,5,rin?'#A14837':'#F28D63');
    ell(88,39,9,4,rin?'#A14837':'#F28D63');
    if(rin){for(const [x,y] of [[-10,38],[1,36],[7,42],[87,36],[93,41]])ell(x,y,2,2,shadow)}
    if(!rin){
      line(ink,9,-63,0,-29,5);line(gold,4,-63,0,-29,5);
      line(ink,10,39,4,55,4);line(gold,4,39,4,55,4);
      for(const [x,r] of [[7,34],[77,27]]){
        ell(x,7,r,33,'#E5FFFC32',ink,8);
        ell(x,7,r,33,false,gold,4)
      }
    }
    eyes(8,9,1,-1);eyes(77,8,.81,1);
    p('M46 15 Q47 26 56 32 Q55 38 43 39',false,shadow,4);
    line('#FFCD93',3,49,26,53,31);
    mouth(43,60,1.04);
    if(scared&&!shock){
      frame(-39,-6+4*beat,.15);
      p('M0 -7 Q-11 9 0 9 Q10 9 0 -7Z','#ADEDE8',shadow,1.7);done()
    }
    if(rin){
      ell(-86,8,21,24,sea,ink,5);ell(-86,7,13,16,ice,ink,3);ell(-86,8,5,7,sea);
      curve(ink,6,-82,28,-71,62,-8,62);
      ell(-7,62,11,7,sea,ink,3);line(ice,3,-10,60,-4,60)
    }
    done();done();
  }
  c.restore();
}
module.exports={drawActor};

mods["./cast.cjs"]=module.exports;}
{let module={exports:{}};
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

mods["./sets.cjs"]=module.exports;}
{let module={exports:{}};
'use strict';
const {sin,cos,PI}=Math,ink='#10172e',snow='#fff8e4',gold='#ffd374',aqua='#7cfff0',red='#ff725e';
const sat=x=>Math.min(1,Math.max(0,x)),ease=x=>sat(x)**2*(3-2*sat(x));
function pulse(t){return Math.max(0,...[0,.43,.86].map(x=>1-Math.abs(t-x-.17)/.17))}
function kit(c){
 const at=(x,y,s,a,f)=>{c.save();c.translate(x,y);c.rotate(a);c.scale(s,s);f();c.restore()};
 function box(x,y,w,h,r,col,stroke,lw=5){c.beginPath();c.roundRect(x,y,w,h,r);end(col,stroke,lw)}
 function end(f,s,w){if(f){c.fillStyle=f;c.fill()}if(s){c.strokeStyle=s;c.lineWidth=w;c.stroke()}}
 function dot(x,y,r,f,s,w=5,h=r){c.beginPath();c.ellipse(x,y,r,h,0,0,2*PI);end(f,s,w)}
 function path(p,f,s=ink,w=5){c.beginPath();c.moveTo(...p[0]);for(let a of p.slice(1))a.length===2?c.lineTo(...a):a.length===4?c.quadraticCurveTo(...a):c.bezierCurveTo(...a);end(f,s,w)}
 function glow(x,y,r,hue,alpha=1){c.save();c.globalAlpha*=sat(alpha);let g=c.createRadialGradient(x,y,0,x,y,r);g.addColorStop(0,hue);g.addColorStop(1,hue+'00');dot(x,y,r,g);c.restore()}
 function text(s,x,y,size,color=snow,stroke=0,mono=false){
  c.font='900 '+size+'px '+(mono?'"Consolas", "DejaVu Sans Mono", monospace':'"Arial", "Liberation Sans", "DejaVu Sans", sans-serif');c.textAlign='center';c.textBaseline='middle';
  if(stroke){c.lineWidth=stroke;c.strokeStyle=ink;c.strokeText(s,x,y)}
  c.fillStyle=color;c.fillText(s,x,y)
 }
 function ship(t,bank=0){
  // Kestrel. Split bow, jointed copper blades and three pulse turbines.
  const teal='#17627b',bronze='#cf6033',sun='#ff9f4b';
  function fin(k){at(-50,0,1.0,bank*.1,()=>{
   c.scale(1,k*(.94+.28*bank));
   path([[-80,-14],[-148,-110,-231,-186],[-188,-180],[55,-103,124,-4],[-80,-14]],bronze,ink,8);
   path([[-198,-170],[-46,-104,74,-58],[-96,-83],[-198,-170]],sun,null);
   path([[-143,-122],[-87,-88],[-41,-50]],null,snow,6);
   box(-233,-148,123,42,18,teal,ink,7);box(-224,-145,83,12,5,aqua);
  })}
  for(let k of [-1,0,1]){
   let x=k?-286:-258,y=k*(116+34*bank);
   path([[x,y-15],[x-110-49*sin(t*24+k),y],[x,y+15]],'#62ecff94',null);
   path([[x+29,y-8],[x-57-32*cos(19*t+k),y],[x+29,y+8]],snow,null);glow(x,y,58,'#47eeff',.8)
  }
  fin(1);
  path([[-205,27],[-145,-136,78,-108,135,-11],[246,-4,262,35],[143,94,-62,91,-205,27]],teal,ink,8);
  path([[-119,-36],[-48,-143,99,-88,143,-8],[13,16,-119,-36]],'#153154',ink,6);
  path([[-87,-51],[-27,-109,65,-84,103,-43],[-10,-61,-87,-51]],aqua,null);
  path([[13,-82],[22,-38,3,-17]],null,snow,9);
  path([[-200,-21],[-33,0,101,-47,210,-28],[248,-16,274,11],[231,57,-72,88,-200,-21]],snow,ink,7);
  path([[-166,0],[44,56,213,-16],[254,9],[122,37,-68,64,-166,0]],'#ff7140',null);
  path([[154,2],[235,-15],[245,3],[174,17]],'#1787a0',ink,4);
  dot(204,0,7,snow);box(-240,-42,110,79,25,teal,ink,7);
  for(let i=0;i<3;i++)box(-225+19*i,-26,9,38,4,aqua);
  fin(-1);dot(-72,11,32,'#22355d',ink,6);dot(-72,11,21,aqua);path([[-85,18],[-71,-4],[-58,18],[-71,12]],ink,null);
  for(let k of [-1,0,1]){let y=k*(119+34*bank),x=k?-270:-242;dot(x,y,12,aqua,ink,4,22);dot(x,y,5,snow,null,0,15)}
 }
 function ferry(t,flash=0){
  path([[-282,14],[243,9],[190,89,29,100,-152,82],[-282,14]],'#0f344d',ink,7);
  path([[-286,4],[242,-13],[231,20],[-259,39],[-286,4]],'#ea6945',ink,6);
  box(-197,-75,378,74,25,snow,ink,6);box(-146,-128,157,56,14,'#f8ae43',ink,6);
  box(-187,-59,357,39,13,'#143653');box(-131,-114,117,30,8,'#30567c');
  for(let i=0;i<8;i++){box(-176+i*42,-53,31,26,6,i===4?aqua:gold);if(i%3)dot(-161+i*42,-32,7,'#713640')}
  for(let i=0;i<3;i++){let x=-153+130*i;dot(x,73,28,'#39506b',ink,5);dot(x,73,17,aqua);glow(x,85,58,'#6fedff',.57+.15*sin(t*4))}
  path([[-43,-122],[-43,-163]],null,ink,7);dot(-43,-163,9,red);
  dot(203,9,14,'#ffecb9',ink);glow(203,9,60+105*flash,'#ffe9a4',.4+.6*flash);dot(203,9,8+14*flash,snow);
  if(flash)for(let f of [0,1])dot(203,9,39+flash*65+f*22,null,'#fff5b9',3)
 }
 function rocks(t){
  for(let i=0;i<4;i++){let x=96+i*132,y=775+74*sin(i*9+t*.22);path([[x-125,y+194],[x-73,y-58],[x+1,y-130],[x+27,y-58],[x+119,y+175],[x-125,y+194]],'#1b233c',ink,8);path([[x,y-122],[x+26,y-52],[x+102,y+158],[x+15,y+64]],'#4d4666',null);path([[x-56,y-51],[x+5,y-84],[x+34,y-39]],null,red,9);dot(x+4,y-133,8,red);glow(x,y-131,44,'#ff685a',.6)}
 }
 function toast(t,p,noBox){
  if(!noBox){
   for(let i=0;i<9;i++){
    let u=(t*.55+i/9)%1;c.save();c.globalAlpha=.35*(1-u);dot(32*cos(5*u+i)-20,-89-341*u,28+64*u,'#b1afb9');c.restore()
   }
   box(-195,-42,390,207,37,'#ce5745',ink,10);box(-178,-32,338,169,28,'#ff9460');box(-146,-20,290,43,20,ink);
   box(187,3,23,117,11,'#394d72',ink);box(182,6+79*(1-p),62,24,8,snow,ink);
   dot(-93,86,33,snow,ink);path([[-93,86],[-76,70]],null,ink,7);for(let i=0;i<4;i++)dot(9+i*31,86,9,i<3?red:ink);
  }
  at(noBox?0:15*sin(t*5),noBox?0:-35-163*p-99*sin(PI*p),1,noBox?.3*sin(t):.12*p+.24*sin(PI*p),()=>{
   path([[-97,57],[-101,-28],[-166,-79,-102,-127,-42,-108],[14,-129,119,-117,124,-67],[129,-37,89,-28],[89,60],[-97,57]],'#753f2e',ink,9);
   box(-81,-84,157,123,21,'#281e27');for(let j=0;j<12;j++)dot(57*cos(5*j),-21+48*sin(6.7*j),3+j%5,'#8a4c39');
   for(let k of [-1,1]){let x=k*35;path([[x-13,-51],[x+12,-26]],null,snow,7);path([[x+12,-51],[x-13,-26]],null,snow,7)}
   path([[-27,11],[7,-3,27,19]],null,red,5)
  })
 }
 return {at,box,dot,path,glow,text,ship,ferry,rocks,toast}
}
module.exports={kit,pulse,sat,ease,ink,snow,gold,aqua,red}

mods["./props.cjs"]=module.exports;}
{let module={exports:{}};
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

mods["./ocean.cjs"]=module.exports;}
{let module={exports:{}};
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
  c.font='900 '+size+'px Arial, "DejaVu Sans", sans-serif';
  let w=c.measureText(s).width;text(s,x,y,size*Math.min(1,limit/Math.max(1,w*1.04)),col,stroke,mono)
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
   box(0,490,1920,437,0,'#071931dd');text('THE KUBERNETES ADVENTURES    /    MODULE  03',960,570,38,aqua);
   fit('The Queue Beneath the Waves',960,695,102,1710,snow,11);
   text('LOCAL MODELS     •     OLLAMA    +    vLLM',960,823,45,gold,4)
  }else if(t>=1795){
   shade('#061029cb');stamp(957,332,.95+.14*sin(t*2),.12*sin(t));text('LETTER  31',960,526,51,gold,7);text('Who asked for access?',960,648,82,snow,8);text('Created by Mohamed Ali Ghouma',960,833,41,aqua);
   shade('rgba(2,7,21,'+ease((t-1799.24)/.76)+')')
  }else{
   shade('#07122ab5');at(960,515+47*(1-ease(d/.72)),.965+.035*ease(d/2),0,()=>{
    text('CHAPTER   0'+num+'    /    08',0,-159,45,gold,7);fit(sec.title,0,-13,102,1650,snow,13);fit(sec.topic,0,129,54,1510,aqua,7)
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
   if(n===0){if(k>=19)cells(['The','lamp','glows','.']);else cells(['prompt','runtime','model']);fit(k>=19?'Predict the next token':'A model needs software to run',0,146,34,740,gold)}
   if(n===1){
    fit(k===7||k===10?'qwen2.5:0.5b':k===12?'Model requests a tool':'ollama run qwen2.5:0.5b',0,-45,53,775,snow,0,true);
    fit(k===12?'No tool connected':k===10?'Apache 2.0':'Local model • practice data',0,83,42,745,gold)
   }
   if(n===2){
    if(k<12){fit(k<9?'2,048 tokens':'2,000 + 64 = 2,064',0,-67,57,721);bar(7,k<9?.77:k===11?.56:.978,aqua);if(k>=9&&k<11)box(296,5,37,39,7,red);
    fit(k<9?'Allow room for the reply':k===11?'Shorten the input':'16 tokens over the limit',0,139,39,720,gold)}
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
      fit(k<14?'C waits for space':'C takes the first free slot',0,175,38,714,gold)
    }else{cells(['07','02','11'],-38);for(let z=0;z<12;z++)box(-298+50*z,49,42,32,5,z<9?aqua:'#40516a');
      fit('9 tokens   /   4 per block',0,166,35,719,gold)}
   }
   if(n===5){
    if(k<12){for(let j=0;j<2;j++){let y=-111+125*j;
     fit(j?'vLLM    12 replies / 8 s':'Ollama   12 replies / 12 s',0,y+14,35,721);bar(y+48,Math.min(1,(phase+.1)*(j?1.5:1)),j?aqua:gold)}
     fit('Practice race   /   4 clients',0,174,33,714,aqua)}
    else if(k<16){fit('First token',-183,0,39,297);fit('Last token',186,0,39,313);bar(73,phase,aqua);fit('Include queue time',0,162,34,731,gold)}
    else {cells(['11 right','1 wrong']);fit('Check every priority',0,157,39,727,gold)}
   }
   if(n===6){
    let top=k<=8?'€24 + €0.01 × jobs':k<=12?'€0.01 + €0.03':k<=14?'€24 / €0.03':k===17?'€25  vs  €4':k===18?'€34  vs  €40':'€32  =  €32';
    fit(top,0,-40,64,759,snow);
    fit(k<=8?'Local monthly cost':k<=12?'Remote cost per job':k===17?'100 jobs':k===18?'1,000 jobs':'800 jobs per month',0,83,40,744,gold);
    fit('Illustrative prices',0,177,28,721,aqua)
   }
  })
 }
 if(caption&&!demo&&!isQuiz){let x=close?960:prop?stageX:960,y=prop?804:807;box(x-368,y-45,736,90,35,'#081833ed',wire,4);fit(caption,x,y,40,687,snow)}
 if(isQuiz){
  shade('#081630c7');let a=sec.flip?sec.other:sec.correct,b=sec.flip?sec.correct:sec.other;
  box(202,180,1516,688,66,'#0c203af7',aqua,6);text('YOUR CALL     /     0'+num,960,284,46,gold);
  fit(sec.question,960,405,54,1404);
  for(let [i,ans] of [a,b].entries()){let x=603+i*714;box(x-330,506,660,150,29,'#153e56',i?gold:aqua,5);fit((i?'B    ':'A    ')+ans,x,580,43,614)}
  let nextTime=rows[idx+1]?.t??219;box(369,746,1182,20,10,'#233c55');box(369,746,1182*sat((nextTime-d)/(nextTime-q.end)),20,10,aqua)
 }
 if(!isQuiz){
  box(43,40,110,57,19,'#091830df');text('03 / '+num,98,70,25,aqua);
  if(n===3||n===5||n===6){box(1504,41,375,52,19,'#091830e8');text('ILLUSTRATIVE EXAMPLE',1692,69,23,gold)}
 }
 tick();c.restore()
}
module.exports={draw};

mods["./action.cjs"]=module.exports;}
const chapters=[{"title":"The Mailbox Below Midnight","topic":"Models and runtimes","question":"What runs the trained model?","correct":"The runtime","other":"The prompt","why":"The runtime loads the model and carries out its calculations.","lines":[{"id":"Pip","mood":"fear","text":"Three little flashes underneath the ferry. There they go again. Sol, can you follow them down?","clue":"Below Cluster City","t":5,"end":11.264},{"id":"Sol","mood":"joy","text":"Kestrel can dive like a kingfisher. Coming back up is where I could use a little practice.","clue":"","t":13.068,"end":19.288},{"id":"Rin","mood":"shock","text":"Fold those wings! There's a clock tower coming straight for us, and it's nearly midnight.","clue":"","t":21.092,"end":28.251},{"id":"Sol","mood":"fear","text":"That minute hand just took the paint off my nose. Everybody still inside the boat?","clue":"","t":30.055,"end":35.315},{"id":"Luma","mood":"shock","text":"Look at the clock face. Node Zero was a postal code! We've found the sunken sorting hall.","clue":"Node Zero","t":38.308,"end":45.176},{"id":"Pip","mood":"joy","text":"I know that blue envelope. I drew that crooked moon before I was brave enough to mail it.","clue":"","t":46.98,"end":52.887},{"id":"Rin","mood":"fear","text":"The water's climbing the stairs. When it reaches that red stripe, the dispatch tunnel seals until morning.","clue":"Incoming tide","t":54.691,"end":63.422},{"id":"Luma","mood":"think","text":"Thirty urgent letters waiting for delivery. The machine that checks deadlines and destinations has lost its reader.","clue":"30 urgent letters","t":65.226,"end":72.948},{"id":"Sol","mood":"think","text":"My sister could help from the ferry. I'll send her pictures of the labels and she can start sorting.","clue":"","t":74.752,"end":80.528},{"id":"Pip","mood":"angry","text":"Those labels are private too! Nobody gave us permission to send copies outside this room.","clue":"","t":83.521,"end":90.087},{"id":"Rin","mood":"neutral","text":"Pip's right. We'll keep the letters sealed and do the work here on the postal computer.","clue":"Keep all data local","t":91.891,"end":97.368},{"id":"Luma","mood":"joy","text":"There's a small language model on its drive. It learned patterns in text during training.","clue":"","t":99.172,"end":105.838},{"id":"Pip","mood":"think","text":"I can see the file. Why is it sitting there while our letters float past?","clue":"","t":107.642,"end":112.916},{"id":"Luma","mood":"neutral","text":"It needs a runtime. That's software that loads the model and carries out the calculations.","clue":"Model and runtime","t":114.72,"end":121.256},{"id":"Sol","mood":"joy","text":"Like my waffle recipe and the cook who follows it. One of them definitely needs a haircut.","clue":"","t":123.06,"end":129.559},{"id":"Rin","mood":"think","text":"A request is one job we send to that software. The prompt tells the model what we want.","clue":"","t":132.552,"end":139.343},{"id":"Pip","mood":"think","text":"Crew, which part actually runs the trained model, the prompt or the runtime?","clue":"QUIZ","t":141.146,"end":147.019},{"id":"Sol","mood":"joy","text":"The runtime does the work. The prompt might ask whether a delivery can wait until tomorrow.","clue":"","t":155.823,"end":161.478},{"id":"Luma","mood":"neutral","text":"First the text gets split into tokens. A token can be a word, part of one, or punctuation.","clue":"Text becomes tokens","t":163.282,"end":171.108},{"id":"Rin","mood":"think","text":"The model estimates which token could come next. One gets chosen, then the process repeats with that token included.","clue":"","t":172.912,"end":181.934},{"id":"Pip","mood":"fear","text":"So a convincing answer could still be wrong. Who checks before a letter goes down the chute?","clue":"","t":184.927,"end":190.95},{"id":"Rin","mood":"neutral","text":"We do. The sorter can suggest a priority. The brass dispatch lever stays in my hand.","clue":"Human dispatch","t":192.754,"end":199.942},{"id":"Sol","mood":"shock","text":"Then whose hand is that on the lever beside yours? It appears to have eight fingers.","clue":"","t":201.746,"end":207.112},{"id":"Pip","mood":"joy","text":"That's an octopus, Sol. Give him your watch. He's been trying to tell us the time.","clue":"","t":208.916,"end":214.805}],"speed":0.93,"talk":132.293,"sha":"dfa158f42ad6f2691ce1415beb752e3e9ea0450b48b632bf74db77b654c674b4","lips":"aaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaGGGqsACDFEyvuAzHAFBrGGGApVVVTxJIswvtKwiNvuxxutyvtGGqGtvqGGGAVVPRyvtrqqqqqzFFVVpAFFFtEFFFFEwrGEFpSMsrrqqqINPQFppEzbGABAAzCyHGzVVUADDxCDywtBFVSQOMeutrqqqqqGaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaGqGHFFCKHHtFFBqGuCFFwCFUUUpEEBtrqqqsyCFFAqGtzuHHwEEBtqvzuIJuutrqqqqqGHsDFCFFEFxCVTTQwqGBFExqqqqqquCBwstzEFFVAsGyEyxAFFFEuxECCFFFFCrqGyTTSuqqsvsGHJHGGGGGGaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaGGHFFFFEArqCFFEfOHquyFFCCAzzzyyxuLLKHGGGGGqxFFFxzvHHGaAFFDAxrHGqIJHICFFDAuJHHwFFFFEBKNNLGIxFFFFzqHHHsCCBAzxwHJKJGGqGqGGGGGGGGGGqwBFCFsIKKqDFFFFFFFFFFFFFFFFFxsxBCCBAzysIHGqqqqGaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaqquFFuyFFFEFxHHsBFEBAtCFyIGIyFFrqzDsqHCFDBvsvCFvqqxFFEEFFFCzvsrHJIGGGGGqvCFzuEFEtvFDCvCEyIJGGwFFFCByutvzByJJzECutuAvxFCzuqqGGGqGGGaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaGqrxFFsHDFFrsvqrHrzFTsqHGGtuusHIJJIIHGGqqqqqswAFFFFFFFxILLzFFDCDCxutAFFvKvxyyrqsJwFFFCKKHsyztqqIHrtusrrrqqrqqqqqyFFwIyFFFztvzLMMFFFAHDFFFyNONBFFFFwMFFDBwvDDAvssrqqqqqqGaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaGGTVVCzBFVEExpVVwrGGvzFFDBtwzzxwwFzzUUOtrGqqIVVVCtIuvyDFFFCAzvsBVAHGHGsFArGADsrwzFFEByxyGGtFFFpTUAyvLHGryDFECCtwAxzPNrGGGKHwwxAAzywwuttrqqHHGGqGGaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaGGrFFAyFFFFBxDANTPGGKHGGBFFFFFFECCBADMSSNHBFEBBBBAAzyvOQLHGGGGGqtCEDFAHJHsuBFFwqJOvEEwMLGvFtquvyEFFAsHOPNPIHKxCDDCBzywrqqrqqqqqqqGGGGGGqEzJzzTUPGsFFFFwHOOJGLsCFCDFyPQRQKzEEFFFDwOPHrrxAAtPMvFFCCBEFFFECBzyvuutrqqqqGaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaGGHFFFFBFDvxDFFEKCEyIrqtDFEJwBDDxJJrvFFFvBAzyuGsFzrBDxuvCyrtuuvsrqqqqqqqrtzBEANNONzFEEExvvvSUyGLMFFBIKKHGqvFFFBuxyFFTRPxvwwwuuAzxyuFFxJItCzCFFFMLwCzzyzJJvDFDKuxFFFCwJGvExHKrtyAvuxNvsHaqqqGGaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaqtyECxLMxFEKGHxFzGBFFvBFFBtqGGwAEEzqsFFFFCxtqqqqqqqLUFFBJKJFFDwAFCqqAFBGHJuzBCAwJrqqrwtxBBFFFFwwFFEyIHGquBBKKysGzCzHGuDFFzrGHJuBFFFwAutrqqqqGGaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaqrtFFFFFEBONwwFFFFAwEDCwJxyyuqGHVVVUzrywqqJMIAAAFCxsrqqqsyFFFFupVVDFCurFFFEtDCMPGGGrvwxEEfKKuvurJvyQOKAAywuHHHsRSTTrsAyyxKGGMPSwGMPyTUSyrGwAvNLHswxzCDCzxusqqqqqGaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaGHwFxqMRPIGvDFFDDBAyqGLIGGaGqqwBFFyHHHCFrqrDFEFFFsCCzKKJKKJDFFFFFCtrvxyvuBDytFCwxFFFuHHHHCFFFFEDDzrbvFFFAKIIvDAHGqDFxIHyFFFtzyxvtrqqqGGaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaqqxFFByFFPNMsxDFFFFFFFyvCFpFFAxwtrvAyrJLJGqqrtxEpFzyCCFFzxxrKKIGJxCFUTQNLttsrGGGGGqqqqqrzCwwyFFFFFFDAyyqqIuyTQwsquuuvvJKzzyrJsAVwqIJIGGHBFFEEAAvGKJtyAzzvutrrqqqqqGaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaGKVFubuAByRRMxzyxrwuGGGRUTTRNMLNvsqqqfVVVVVVVDDEwJywqLMMACvrAzywAEDCwxFVUSQySVVVECxxAAusAAyJJIGGGryCCzxsGGqHHRSVVQNMdsJMMMJGGGqqGGaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaqqxDAEFFFFFFFzJvBFywFFFBzuItxiOutrrqqqqqqqqsxFVtIKLLMLCFFFDsHGHHrwFVBrATRwrsuAFFFFDuIJGvEzAFFonyuACAzAxxxuqqIsCFVFDFFFLBVVxqHyrIIJwTlrqGHwxuxzytKJstsrIJJIHGGGGGaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaGqrwDVFDxGGaGGGquyEFFBxzFFFrGvFFzzFFvItvqqrzEBBCCCzurqGGGGGsyCEDxqHsFFFtqGGGGGGGsvtqBpFDFFDvuzuqqGGqGGGqsvyFFFFzuBEzysrEFFvqCzxxACFEEFFFyJvxuuCFFwqGuwuqqGGaGqGaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaGrACzFEqILbvFFCKNPHJxwLGrsvEFFCCCCwJLFFFVFEstADBwMQPLBEByyxMKsrvFzHMNMAFVFxHGHGGyCAAyyxvurqaGGrztqIHHEFFFBzsqqMKIJxFFFELNGbzzCDEFFFFzEFFBxEEqrqxDFDwyFFFEBxwsGKIGGGGGGaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaqGIAFFFFDDBxrxCrJGGGUVVVVvGIGqqqqqqqqIVVVuIKuBAFFBytDFVEBBCyJHtHJIypECBCAywvxTVVSQsyzzzsqqqqqqqqzqHHHDVVVVxsGHGGuBEFFsDArsFVVAxIHrONNwvutusrqqqGaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaGqqyyzFFExGxEFFFFzFFFztsBDwwEFEysqqqGGGGqtBwqqvEVVxqHGqvCVExtvwwzCxIHGqsvDFDtDFDysqsyvwDBCFFFuvFBwGGxEFFFFEyqqqrxzrHvDCBtHHuzDFFBzyxurqqqqGaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaGGHFFFFCMIrDuqILAVEtGKLLIIqqqApFuHLMMHGGwBFFEIIqsCDxyFAqLtABuqIussrqHIIIHGGqqqqqxFzLyFFFxtECECsIyCAywsxAAEDBzvrrAFEDBAxsIGqqGqqqqqqqqqqqGwFFFyJAzrtEFFFByvzCBsqbwFFCvIKLMLAvyCFEMNMKussrrqqqqqGGaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaGGqCFFFFFFzFFBqyEFzKMHIBFECyHKKGEFsIMGIKuFFFvIBFDCBwIFuqJIFFFFFFFFFCBztqIJKKLHIGqqqqGqwzDFFFEEDwzFFBqHMNGGLIzFFFFFANJyywvvusqqqqqqGGGGqqrAFCAzzzAqrIHFFFFNPdFFANNIvAsGsHGABuILGyFxGBFDuqqGLHsCFFxGtABDAAzsIGGEFFFuBBytrqqqqGaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaGJPRNFFFFrIAFFFyFFEANRLFDzxsOSTTwuOIxAysGGzsLROJJFFFxsCDzrrDFVVVRwsssrqqqAFFrLyFVLGHKGGuDtGGBFFFEDAvyCwrtvrGrAzzAywyuJGsEVRRwvtuIKKLKCEBAtrqqHGGGqGGaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaqqwEFFFwqKyFFFFFFBysqqqqqrzMRRMCFFFFIBzGHvyzMPJzCtqILEFCvQIIsrqGGrACEDDDCCBAtLMGwzxwvtrqqqqsAtsxFFFFCuPNGKKOPOHGwEFExGLKItAAyEFysBCNRQQPGvCECBCCAKKxyyxxzAzxvyAAzyxwvvvusHGqqqGGaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaGqqyCCABAECuHtCDCDCDBBvsqqwAtHvEAtyzBDDCEFBuxFusDzJJtEVUEzxxFFDAzxtrraJIHGGGGGqsBFFCrrAFFFFFyMHGGqqHuEFFFxrxCFCsqaFFDFtvzxvrHIHGGGGGGaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaGqVVBHMLyBxwrKPQNHGvArrCAxJKLHGGqHKMPOLDVVVVVVTOtrGqqGxFFFtbHxFFDyvvwwussxQQMJGGGGIKLJIGGGGCFFFNsFEBKLHVVVVCCyIurLICpVFDFEMQMGvwJNHBSQPQNusqqqqqGaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaa","stretch":0.845,"n":1,"spoken":156.6,"flip":true},{"title":"Minnow One","topic":"A local Ollama trial","question":"What should our first input be?","correct":"A made up label","other":"A private letter","why":"Practice data lets us test the route without exposing personal mail.","lines":[{"id":"Sol","mood":"sad","text":"The octopus accepted my watch. Apparently that was a sale, because he gave me a clam.","clue":"","t":5,"end":11.538},{"id":"Luma","mood":"joy","text":"Keep the change. I found Ollama on the postal computer. It can serve a model right here.","clue":"Ollama","t":13.106,"end":19.903},{"id":"Rin","mood":"think","text":"Check the destination before sending anything. Some software can also reach models hosted on other computers.","clue":"","t":21.471,"end":29.554},{"id":"Luma","mood":"neutral","text":"This request goes to the same machine. The model is already stored here and outside connections are blocked.","clue":"Local host only","t":31.122,"end":38.705},{"id":"Pip","mood":"think","text":"What about the computer keeping its own copies? There's a little printer under that desk.","clue":"","t":41.306,"end":47.419},{"id":"Sol","mood":"neutral","text":"Printer's unplugged. We checked the logging settings too. Only timings and anonymous counts go into our report.","clue":"No private text in logs","t":48.987,"end":56.515},{"id":"Luma","mood":"joy","text":"Our model is called Qwen two point five, the half billion parameter version. Someone nicknamed it Minnow One.","clue":"qwen2.5:0.5b","t":58.083,"end":66.606},{"id":"Pip","mood":"shock","text":"Half a billion what? I thought you said this was going to be the little one.","clue":"","t":68.174,"end":72.573},{"id":"Rin","mood":"joy","text":"Parameters are numbers learned during training. Some models have billions more. This one fits our little computer.","clue":"","t":74.141,"end":82.828},{"id":"Sol","mood":"think","text":"I found the license, the terms for using this particular model. Apache version two.","clue":"Apache License 2.0","t":85.429,"end":91.027},{"id":"Rin","mood":"neutral","text":"Good. We checked those terms for this use. Another model in the same family could have different terms.","clue":"","t":92.595,"end":99.861},{"id":"Luma","mood":"think","text":"This listing also advertises tools. That means the model can request actions through a compatible application.","clue":"Tool support","t":101.429,"end":109.798},{"id":"Pip","mood":"fear","text":"Could it ask the machine to open a chute and send my letter off before we're ready?","clue":"","t":111.366,"end":116.902},{"id":"Rin","mood":"neutral","text":"It could write a request. We've connected no tools, so nothing it writes can move that lever.","clue":"","t":118.47,"end":125.222},{"id":"Sol","mood":"joy","text":"I wish someone would explain that distinction to the octopus. He's just ordered himself another watch.","clue":"","t":126.79,"end":132.83},{"id":"Luma","mood":"think","text":"The program needs a model name and a prompt. I have the name. Who has a test label?","clue":"","t":135.431,"end":142.25},{"id":"Pip","mood":"think","text":"Crew, for our first trial, should I use a private letter or make up a pretend label?","clue":"QUIZ","t":143.818,"end":149.732},{"id":"Rin","mood":"joy","text":"Make one up. We can check the answer ourselves without revealing a single person's address.","clue":"Practice label","t":158.3,"end":164.477},{"id":"Pip","mood":"neutral","text":"Here's my prompt. Reply route now or hold. The tunnel closes at midnight. Deliver before midnight tonight.","clue":"Deliver before midnight","t":166.045,"end":174.557},{"id":"Sol","mood":"think","text":"The clock says eleven forty. I'd route it now. Let's see whether Minnow agrees.","clue":"","t":176.125,"end":181.708},{"id":"Luma","mood":"joy","text":"Ollama sent back two words. Route now. The practice card goes into the silver tray.","clue":"Route now","t":184.309,"end":191.716},{"id":"Rin","mood":"think","text":"One correct answer. Try another label that says hold until tomorrow afternoon. Keep the clock the same.","clue":"","t":193.284,"end":200.665},{"id":"Pip","mood":"joy","text":"It said hold! Sol, look at that little fish swimming around the edge of the screen.","clue":"","t":202.233,"end":208.325},{"id":"Sol","mood":"fear","text":"That's a real fish. The bottom drawer is full of water. We need to move this desk.","clue":"","t":209.894,"end":215.196}],"speed":0.93,"talk":138.665,"sha":"0ae14f6606cabdcf043d6aca58f54f67d80d5a9b795a74f8439588d9bd90c036","lips":"aaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaGqqFFFzvRVVvqaHyzqtFFCKJGGqsuGIJyExqqrFFwuvBFVpFEBxBFEUvqqGHJIGGGGGGqsrqqtEFFByCFFCzFABFFAuyEKKJEFFECCyxwusqqqGGGqqrswGBFFFuIwDAvuDFFDCxxCFFFCrsrDFEBzwusrqqqqqGGaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaGqHFFzHsFyHMNOFFFFFEByvutsIJJIHGqqqqrLTSsHyEVFDyAFFFFDwzFFFFECyzCCzBByyzyqqsBFFEzKJGvDBrtBAyrHHrwyrIuxwtsqqqqqqqqxwqHFFFFLLLBFFFyuFEyxFFFyuyCBwstCTlwsGIHtvwvutsGqqqqGGaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaGGKxFFsqqHzsMEFFANQNIwDyACDDBLKKwxxxvzzsHHCFFzPQQOJFFDABAzvquEFDBCAwGGwAzxvtstsrqqqGHJLKFFFFEOONNvFFFDvGHqqyFDDCuIHvDFFFwKLKFFCwyFFDHKsFFFFFBzCzKMJHHHFFFzMLGLAxEDCDFxFFrIGwFFtKIzFFFwEBywuLMMJGGGqGGaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaGqtCFFONJEDrquDFFKKHIqHDFFFFFyJHIKAtBFNLLCEAyyyxuJJuBAzyvttssrrqqqqqqqwBzvyFpVFACAEAKEFFFFyBEBwAyxKKHGAFFFFFFBrGHHwDFEFFFECAwuuuuxRCFAHLLKwDTSlAuHGtzxwBwqHLKwyAzKyFFEuqvyBvrqqqGGqrGqqqGGaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaqyFVVVxHKxsrVUTUwHGGvAqHHxwsHHzCBxHACAtqGGvFFBqsByuvzCuHKIGGHQCCBzxvsHcUVVQHuFFAsGKJHHGGGzFFFFzLFCzFFxAFuqGHzFFFvJzFFFDDAxFFyEVUxqGxFFUPuHKNQOGGGGGqqGaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaGqGIeFFzwDFEzJHrIuBFFFrqyFFFCuqGGGGGqqqqxzsMLFFAqqbAACFFVCwxEBzKLMFFFyCBzBAuLIGGHKFFFFCwqqqGGGqAFFFEtHHvBTywyyxyzvHHGqqruwzzAEVTCByyByJHGHHxDzzuIHquFFFFzusuyvuytMkTnABCuqqwFFzvqqGGGqqGaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaGqqrRVFFCBBBFFFFFAFFByyLNIGKLyFFFFzIrqtsBCBBzrKzFFDvqHxFFBBvIHHBFpVUQQywsGGGGGGGGqqrCAJvRSRysGGqqvFFFCywxDFzzytrvxxDVTyyBuJuBEwryCFDxMKttsrqqqqGGGIKBFFCBCFFAzzzBDFFtGGsvxBDCzxxxuwBsryDFFDDFFAtrsxzytsrrqqqqqqGGaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaGwVVFIuFAusFFFCAxvxyvusrBVVVPJGGGHJGGqKVFuHxVVVVQHHxwIOPJFFysrBFNOrwwKHzFFDyvuIutryBzsDCyFFuzAvstxOLtsrqqqqGGaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaGqrBFFFFDECAByMHuyyxwNOyzxxzyCCAAzvAECwPMHwzzAFFFFBAzxsIwFFFFECCAAxKLIIsCFFECzAzwvvutsqqGIMOPMBFFAABAzBDEExxAywKNItAwrqqqqwFFFFCDzABCAAzNNqxzzBBAAzyxvutqGqqqvEFCKKIGzFFDECsHFyHIDFFFDEFvDBHqrCFEBsHDFFFuCBAzxtqqqaGaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaGqNDFxGsFFBzAFBDFEzvIIxzAAtIHGGGqqqaqrzzaIItFFFFDCwHHGyFDDFFBwCEDCFwHqqyyHwFErGzywEEyBFVVFvuvqqqqqquqqrJyEBqHKyEzyFFFAKJxAxHIFFFBvrqqqqqGGaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaGqJFFFFFEBysuxtqqqqrDFFuIOuFFDrGIHGGAFAMMHIJHtFFFFFwLIGHFFwEFxLKIAFFFCztKKKJIGGqqqGGsyCBBFFxFFzzzEFVFwzDBByyyxNPPxFECBAxxwsHHtCBAAyyyyytqIszADsqqNFAIIIyAxurKMHzCBAzxvvutLLHGGGGGGaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaGqtxFFOLLwEFFMJuFFCAssEFFFENMMFFFBvsOTVTxraxAuIIwDVVCwJJCCLMIGJuCAxwvJLLMLIGqqqqqqrxFVFtuyEFFFCAxKIyDCEFpFwABuqHzFABzEFvIusFFFLJGGIQUTvqIKKwzzyyJJrqHDFEFCqGtDABwHJxURAsqwCzyddQQsqrwzqHsuyxtLMMJtusrqqqqqqGaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaGHIFFFFAHGqGQVVVTwRKGGvxxyxKMMJxyxvtIIutGCFFzrtuyvKNOQLxCDByrHGGqqHQDBzSQLAAyxwvuuxSlxvAUEtzBtKVVVVQHHGGvzsHHCyFFFwvBCFAurzFVpBxwsrqqqqGGaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaGqvAIHIJIFDvxxEFFDBFCyEwqJrrEFFFDztJKLLHHIGqqqqsCFAGIsBEEDBqGIAwsxFFFFFwqKIHrFFFCBzyxuIIHGGqGqGGGGGGGHIIFFFFFFFFAGBEEDtsBFFFEqIIqIyFFFFFFFEzqGAFEwqswCFFyrzAzxutqqqqGaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaGaJwBCBxEFBLLvFEEEEFEEAFBFwHIqqqyECBBBzwFFuqtzuGGyDAuIszCBrwAvCyrOVBsqGwwqrutrHIIGGqGGquAysIJFFFxJGHqvFFFFFxtDFFKKwFFFEsqxzAFFFxFFFyAEDkvrqHKMIGGaqGGaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaqqsyEsqIwFFFFvsBFFVURAxxxwxCFEFzIuDyyxCCTAsvvusqqGqGqqqsvCFFEDDBzzAAzxurqszBABxqqHtAAOuqqrqHHGqqqquAFFFFFvsyDzyCBzyxwutsrqrqqqqqwFFFFNFFuqKKyFFCMKGIyBCFFFvqtvsrbqqqqGGaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaGGIHzFFCBzxrGDFFEUVVoAHGGzFFzKKHGIHxpVVVTjyQAxrqqqqqqqqqqHJxFFVVVUBxttwBDCzwJwwqGGTVVVCAFvrvwxSVyHyDECCCvxDCvwVvHFAaGwsGKtFVCywtxCFFFDsABBAwsqqqGGaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaGqzFFBJquxFFFFFFECCxqqrqqqqqyFyIzFFFILJsFFCqHqGADEFEEEEzKJuCEFBJKJIDFFEDCytJHvDvBFFxqyEEyvsvEFFEFFDCCzJKKJAFDFCCFCqrqxFFEJIsABBvvEvqHBFECBzwrHIJIHGGGqGaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaqCFFFFFEEANKzDVTSuGGHGCVVVTuqGGGIGGGtAxqIHDFVVVTCBvtsvyBAxqqquwADmPNNhxwxDFFtHHVVpFFDvtsrGGqqqvsqKIvVVyCArGGGAFFFFCDyLuyxKCDvqquwFFsrvBPNvsrqqqHHGGqGwFFyAFFtAFFErvCuHHGFFFFDyzBFBuxDTBwqGJIyyACPOyvsqqqIIGGqqGaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaGqqxxqswFVUuqHIIIAFFDvIHvEAzDFzuxxwqGuAFFCuusqqqqqqqqdzCxuwFFEwqtxtyFFFFAurrqqqqqqryFFErHIGGaGrIKKtDFEzxFFyBFEFFFFFFFFyuxFFBAwssrHIIGGGqGGaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaGquFFFFFBBFpVEzzCCBwMMLCBvtGGqquVTSuGGIGKxEzssBDSzywtrqqGHJJIHGGqqqqtyFFFFLJqqtxBFpUTRyywttrqqqqqqrwrqHIxUUTvqHqGxBwJJGHIvBmSSkwrrGxFFFFDxJvCCAIJxtvCwLKxEDzrtzBsHKJuzRMusrrrrqqqqqqGaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaGqsvzFFFFAJHHzEDxqqHyEBBAzyIJHyzyyxwtqqqqGIIrEFFEEEFFFDtFFFEDEFFFFFxFCwuDyqIKIHDFDLKHHGvEFEDCAtvuxBwJHwDArHqzFFFFFFFEDDBBArGJxFFFFFFCBAAywtqqGGFFvGzEHHGyFFAsGqAwKKIxDAAAzzxxwvtqqqGGaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaGzFsISRQFVpFJIHFpFFFEvrqHGqGJOSOFVVVVURRwraaqqqqqqqqquwFFsrHGqOSwGzTRttvyFuvysGGGsFFzKKMNNJtAFAxAxwyxrwDSQOxvvrxBBuqxzyuHxyqqGuJMONHGGswyAAzusrrrqqqGGaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaGqqFFuJIGsBAzFFFFFvqqDEDztKKHGGGGGqqwyutAVTyABAzvzDEFFECzsquywHGqzFBAEwttswBDxtvsqGGqqqqszzyBFFDvHtFFFFFFFyuFFEJIGBFFFxsJIGGGGGqqGGaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaa","stretch":0.8507055214723925,"n":2,"spoken":163,"flip":false},{"title":"The Drawer Full of Sea","topic":"Context and memory","question":"What can we drop from the prompt?","correct":"Unrelated history","other":"The delivery deadline","why":"Keep the information needed for a decision and reserve room for an answer.","lines":[{"id":"Sol","mood":"fear","text":"Lift on three. One, two, I have seriously underestimated the weight of the postal service.","clue":"","t":5,"end":11.405},{"id":"Rin","mood":"neutral","text":"Slide it onto the dry platform. Pip, get the fish out of the stationery drawer.","clue":"","t":12.973,"end":18.099},{"id":"Pip","mood":"joy","text":"He's back with his family. Why is Minnow taking so long with this practice card?","clue":"","t":19.667,"end":24.894},{"id":"Luma","mood":"sad","text":"I included a whole chapter of harbor history. I wanted to explain why the tunnel closes.","clue":"A very long prompt","t":26.462,"end":32.725},{"id":"Sol","mood":"shock","text":"You sent it fourteen pages about the invention of waterproof socks? That mystery was solved years ago.","clue":"","t":35.327,"end":41.35},{"id":"Rin","mood":"think","text":"The context window is how many tokens the model can consider together. Our setting allows two thousand forty eight.","clue":"Context window 2048","t":42.918,"end":50.542},{"id":"Pip","mood":"think","text":"Does that include the question, the instructions, and the answer Minnow is about to give us?","clue":"","t":52.11,"end":58.752},{"id":"Luma","mood":"neutral","text":"Yes. Everything that goes into that window takes up space, even the formatting around our question.","clue":"Input plus output","t":60.32,"end":67.076},{"id":"Rin","mood":"think","text":"Suppose the input takes two thousand tokens and we want room for sixty four more. We're sixteen over.","clue":"2000 plus 64","t":68.644,"end":75.719},{"id":"Sol","mood":"fear","text":"Something gets left behind, or the request fails. Please tell me the deadline didn't get chopped off.","clue":"","t":78.32,"end":85.267},{"id":"Luma","mood":"sad","text":"The deadline is missing from this copy. I won't trust that answer. I'll prepare a shorter example.","clue":"","t":86.835,"end":93.998},{"id":"Pip","mood":"think","text":"Why does the memory gauge climb when you add words? The model file hasn't grown at all.","clue":"Working memory","t":95.566,"end":101.173},{"id":"Rin","mood":"neutral","text":"The file sits on storage. While the model runs, it needs working memory for its parameters and calculations.","clue":"","t":102.741,"end":110.54},{"id":"Luma","mood":"neutral","text":"Our processor uses system memory, called RAM. A graphics processor can use its own memory too.","clue":"RAM and graphics memory","t":112.108,"end":119.966},{"id":"Sol","mood":"think","text":"So a regular processor, the C P U, can handle this little model all by itself?","clue":"","t":121.534,"end":126.91},{"id":"Rin","mood":"joy","text":"It can. A graphics processor, or G P U, can speed things up if the software and hardware work together.","clue":"CPU or GPU","t":129.511,"end":138.623},{"id":"Luma","mood":"think","text":"There's also a key and value cache. It keeps parts of earlier calculations for reuse while generating tokens.","clue":"KV cache","t":140.191,"end":148.444},{"id":"Pip","mood":"think","text":"Crew, what should we remove to save space, the delivery deadline or that long history of socks?","clue":"QUIZ","t":150.012,"end":156.799},{"id":"Sol","mood":"joy","text":"Farewell, waterproof socks. Keep the deadline, the current time, and the instructions for choosing a tray.","clue":"","t":165.367,"end":172.887},{"id":"Luma","mood":"neutral","text":"Longer sequences generally need more cache space. Several requests running together can each need space of their own.","clue":"More tokens need space","t":174.455,"end":183.097},{"id":"Rin","mood":"think","text":"Long inputs can also increase latency. That's the time we wait for a response after asking.","clue":"","t":185.699,"end":192.38},{"id":"Pip","mood":"joy","text":"The short version gave the right answer. The fish even managed to stay awake this time.","clue":"","t":193.948,"end":199.499},{"id":"Sol","mood":"fear","text":"The water just passed the second stair. Can anyone tell me how fast this machine really is?","clue":"","t":201.067,"end":206.444},{"id":"Rin","mood":"neutral","text":"Get ten identical practice cards and a clock. Sol, you might have to negotiate with that octopus.","clue":"","t":208.012,"end":215.196}],"speed":0.93,"talk":147.975,"sha":"c83100ea892f5707a771ce7f8c8d3bb8e08b5e894eb9ea585b16a5bab95d262e","lips":"aaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaGquAFFyGGurtxzuGHtxCFFAvrqqqqGGqvyFFFFDCzsqqqHJvFFFECzvsqqGGGGGGQSzywDFEsMLJFFFDEFCJIuACBzwzEFzFDFFCuGHvAFFFEDBwAFwzFFExrrrvwwyqrEFEwIGxzBwIJEFFvtvtHJJHGGGGGGaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaGGHJPRLxFFFFFEsCtyCCAvNGrFtJzFFFDvqrqzFFFxGHHHwCCAAzyxwusqqqqFFrqqICCryyrGHFFCLMJDFDFwtAzMMJGAFFFzNLuAABCBCAtIICEDDCBAzxwsqqqGaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaGGDFFFPJGVVVTTRvGGuzwqtzxMSKGGjQQQAwwwwusqqqqBVVFFCOvCFFCABwqIIwBzsGxzxxtNPwFEyuCVVVVBxvyvqqBFBQMGGuUTTMHGsuKKGGHGTVVVUSzxsrGGqqGaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaGsCFFFFFCrJwFFFFyFyCFFCwwFFFBrHLuCFFDrqtyyAArGHzFFpBrzCBvuzxLJGsvuvtrqqqqqqqruTDzsCFFFBxJAEvqJvvywqKMHGrEFFEDDxyxAEUwtDvqIuCFAEFAqqIrzFFAwJIstsJLKKIGqqqGaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaGqtyBtIBFztwxqGvFFyqHHAFFEssDFAvuBytstFFyqvyusxCyzFDyvJyCAywwyvvwzFDCrGHDFCtGIJtBUTytqGHHIGGGqqqqqvEyADFBKHvCFFDBDNNMFVFFExsuBFFFFFyvCEtyEDAwusqqqGGaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaGGGBxJIzFFFDuLysIOPGJqBFFCCACECDBAttwPOIvFFEDFFCEzLJHAFFvIsCAAwNHyBDCFFFFxDECuHHzByIGxCyQPLFFvFyNvvtDDCvyzxwurqqGGvCDvMLuFFxEEFFEFFFECyLJGLICFyGrFFFFFCLLyzyHHHHDFFxsyBzuswyyyxwsqHJHGqqqGGaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaGqJFVVVFPKFFVVAIGqqqvzyyuIGAEztsBuHGUVVvMKIAAywxwqqqqqqqqqqqqqqtFFFFCxNMHIVVVIJIvxwvxywLKGGGGGGGGGGqHQDzBEEDVVVzvORwDDzzyRlzACCAFCNAsuVVUHIyxtwFFvyVTPvrMNMJHGGqqGGaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaGqrtDVlvJKLLKKJIGqqqqqxFFszDyHxCAzvFFsHtFFFFFFFwwDAuCAFAstyFFCvBBBwqIuBFFsKKHqGTpwILKGqCEECxKKKJHGGGGGGGqqqqqqqqqtFFAFECECIIFFFFDCxEyAyATSnCzyFVSqquDFDLJHJtssrqqqqqGGaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaGGGHIAuqqbDFFFFExIGxFFFEDArvyqqIHDEyIJHJJHFFxGHFFEFFFwKBExJGBFFAHvBCBzszDEFFBAFFFDsHsDFDCABzsGHvJKKIFBqIJIHxCyqGGCFFDBABCCCAAzywtqqqqqyFEKLKsFDIIJJHIFFFFEvqqCFFFwsCCAzvrqqqGaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaGqGJLyFEsyFEywFDHJHsyFFFvGGGqquFFztxFFECzvuvwtqGGGGGGtFFCEEBEtqqqFFFwIGGGzFFEAwvutsHIHGGGGGqGtFFDAKKHIFFFDBAxtqGGGqqqtCFFwDzzFFBxEFEDEEwxFAvyqHFEuGJLDVVxGGuCFFzusGGGGGGqGaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaGqqsAAtAFFFDyuACFFFFVnmzywxzzvJwCEFxLvyxxyzvHBzywzCLJIGKIxTTgqqtvvsrGqqqqqqrrPVDxuFFFAIGqqqGKvFFALHGzFDuyTSzwuILKvxusrqqqqqqqqtFFFBqIEDqtxCFFDDFyLKKxEFFFsKBBBFxJzFFFyqrurqqqqGGaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaGvVVVVwHFFVFyICxyBUlxxyzAwrGyzywxAtIGGGGzTURPhwuuxxuuxBzxQnEssruBFEzxwwtrGJJJHGGGyzACVVVAEDtGGTVVTRPPivHvVVAKAyurGvzDQyvvyjgGLVVVVUvsqGqqGaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaGGqxsHHBFFFFFFFDxMOLAAGLAEBAwNPKLEEFFDAyxvqqIKIHGGqqBFFxCFEEFFFDBFFztCFFBzxwvuutJMJGGGGGGGGGGGGztyFFFFzKKuwFFCqJAAABAEFDAABCBzyuHIHyECtKGGuzFFFEECBDqMHzAvOvyysvDFAHvFCDFFFAKLJwxuuutsILKGGGGGGaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaGqvVVFsGIAFVDyLyEELMCFFFBvFFFBMMBEDxMMLyxLGIEBAzyuqqsxCECAzytuuscHqqqqqquBFFFzssvFpVTPLsssrrrqqqqqqzFCrwFFVpzrHCDrIJHGqHvEpALLCFzLKDFBrICzzyEFxLyBbKtswFFFDAxwvvusqqqrxCDAABCSAuqKJvxvutssrqqqGGaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaGqGHIyEFFByFFxsBAEzqGtDVUuJxDCuIwAytqqGGGGGGGqqtvKJFCzrHAFDyyCFFEDDysqGGGGHCFDEFFDBDDyzFBIrvFFFEECBCTVBuyxusBFFCttFDzrHJyFFzvqGGGGGGGaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaGqCFHMqLJLFFFFFDFFEDAyrqqqqsDyrxEFFVVzGHBwHNQJGHHxFFFyQNwAzLQOvwwuutqqqqqqqGGGGGsFFDsINyFFDqsHHyBBAzBDBAyvsqqqqGGGGGGIIzCBQSSNGazCACtqGrEFzzzzPNFDqtArGvzOSSKDVVVAHGHGADDCDCAsswyyuIIItDVpFFtvtFFFBttFFFxqqKurHEFFwvCzxvsqqqqGaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaGqstBFFyKGGqAFFFxMLxBzzxuqHJKAFFFFDAzxrqszzxxustBTVnAvvuqqIIxROsHIJIJHHaqqqqqxFBIGKDFFuJLHGqwFFFCsJKzwsBEFBzDEFFEqqJIwEVBqGtCAxFFFxLKvzBDwJGuCyxABBFFFFAJryFVVFysGMEpDAByAFCyIxCBzsJuCFFxHuxwvsIKJJHGqqqGGaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaGIIyFFFFDzqqqqqqqqBFuMMFFxuwBAxDzzyCFECvHIwzNPOxDFCBxKRSOGCFDzwwcOOPKGGGGqqqqqqqqGAFtCFDyFFytBFCztrFFVAtzFVSQAxyCDDzFFCtxzDUTBxstyKNNHHvBCzuxwIONMpVUUSLHGGGINNMJGGGGGaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaGqGzFFFzFFFCCAzxurqqqqqqqqqrvyFFFFwqHvFFFDHqqqqKLwFVVyrqGHIJHGGqqqqGGywGxCxFFDuyEFDBzxxvrqGGGGGqqsqHJBFFAuHHwFFFUEDzzvrGGGGGGqGqrxFFFFFDEIHGCFDsGJuyywvHGGvzuHKDFFzCFBBzrIJHFFEwtsqqqGGGaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaGqrvFFFFBAvFFFwLLLwDxqdvDCyILuwxvJKHGqJEFFCFEFFEFDCyxBDCDBuvtvCFFFFvqJvETzuJIqGLLMKGquxxvrIIIIJIHGGqqqqHJKMCFCsAFFEvAEuqIsCFFyLLJrsFFFDFDxwuHvztqtFVyrFFvHACxxADwKKHxDFEDxILLKHGvFVCAtKLKKIrxtszFCzxzzAyutssrrqqqGGaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaGqrwzDFFFFFEDwqBCDAqrvDqHNJGJAEDxqzFFFEwMJDFDsrzBCBuHItCDyJMMHxAFFDutwwtNMsyyxwtsqqqGqCFFrKHHDtLHtEFFEFEFFBFFFDrGGHDFEEALJGrEFDCCCwIqwBEuGIuEEACDBuMLHIvDBzyyxuqqqqGaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaGtFORPMFFFFHGttvFFBJKuyxyxsFFFDzrqFFtBVVCsIqIACDyLQMwxtrGqqFEHHFFFONBDCvuFDAAFUUUAyzxrKKGIJGGJJANTQvFFFDAAvBFzqqGACLQOGJKrARRRQNtrrqqqqGGaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaGqqzyvvAFFzDzqGLFFuHGqruADDDyJGGxzJKDFyqyCAIIGEFFEAvrqGqGGGqGGAyxBFFFDFDzGIBFFEDFFCxBVDqGFFFFELHqyBtGrxwJLJEFFFFCBFFByzzwutsrGHGGaGGGaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaGIyFFAqKJHzFFEEEvuFFFFyJEsIDFxqIIvFFFuqHwBLJqIIIwFFFFFFxJJqwEFzIGasFFFECxrqGIGqqqGINPLDFFFFCAxvsqqqqGGGGGGGGavFFEFFFtzFvGPvABzGyFFFFyNMJDFFCxHIGyvHFDDFFBrGLEzqszyyvsJMMLIGGGGGGaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaa","stretch":0.9078220858895705,"n":3,"spoken":163,"flip":true},{"title":"A Clock With Eight Hands","topic":"Ten identical prompts","question":"What is the mean wait?","correct":"Three seconds","other":"Two seconds","why":"Thirty seconds divided by ten requests gives a mean of three seconds.","lines":[{"id":"Sol","mood":"joy","text":"I've got my watch back. It cost me a clam and exclusive rights to the waffle recipe.","clue":"","t":5,"end":11.36},{"id":"Pip","mood":"think","text":"Ten copies of one made up label, exactly the same prompt. Why keep asking the same question?","clue":"Ten identical prompts","t":12.928,"end":19.384},{"id":"Rin","mood":"neutral","text":"We're measuring speed under repeatable conditions. Different questions could take different amounts of work to answer.","clue":"","t":20.952,"end":28.049},{"id":"Luma","mood":"think","text":"I recorded the exact model version, this computer, the context setting and the response limit.","clue":"Context 2048 tokens","t":29.617,"end":36.45},{"id":"Sol","mood":"neutral","text":"One request at a time. I'll start the clock when each goes out and stop when the answer finishes.","clue":"","t":39.052,"end":45.528},{"id":"Rin","mood":"think","text":"Also mark when the first token appears. Seeing the answer begin can feel much faster than waiting for it all.","clue":"Time to first token","t":47.096,"end":54.277},{"id":"Pip","mood":"neutral","text":"Then the whole wait from sending the request until the last piece arrives is our end to end time.","clue":"End to end time","t":55.845,"end":62.68},{"id":"Luma","mood":"joy","text":"Correct. These are example timings from our postal hall. A different machine could give very different numbers.","clue":"","t":64.248,"end":71.684},{"id":"Sol","mood":"shock","text":"First card, twelve seconds! I had time to regret selling that recipe and write a formal apology.","clue":"Cold run 12 seconds","t":73.252,"end":80.918},{"id":"Rin","mood":"think","text":"We started with the model unloaded. That first request paid the extra cost of loading it into memory.","clue":"","t":83.52,"end":90.307},{"id":"Luma","mood":"neutral","text":"That's a cold start. Now the model is still loaded, so our next run is warm.","clue":"Warm model loaded","t":91.875,"end":98.847},{"id":"Pip","mood":"joy","text":"Second card, two seconds. Third card, two again. Keep going, Sol. I'll catch them as they come.","clue":"","t":100.415,"end":107.928},{"id":"Sol","mood":"joy","text":"Ten cards finished. Nine warm runs took two seconds each. That's eighteen seconds for those nine.","clue":"9 times 2 equals 18","t":109.496,"end":116.028},{"id":"Rin","mood":"think","text":"Add the twelve second cold run and we have thirty seconds of waiting across ten requests.","clue":"30 seconds total","t":117.596,"end":123.439},{"id":"Pip","mood":"think","text":"Crew, divide that total by ten. Is our mean wait two seconds or three seconds?","clue":"QUIZ","t":125.007,"end":131.571},{"id":"Sol","mood":"joy","text":"Three seconds. Funny thing is, I never once saw the clock stop at three.","clue":"","t":141.172,"end":146.049},{"id":"Luma","mood":"neutral","text":"The median is the middle of the ordered results. Both middle times are two seconds, so that's our median.","clue":"Mean 3 and median 2","t":147.617,"end":154.391},{"id":"Rin","mood":"think","text":"Keep the cold time visible. Someone waiting for the first letter experiences every one of those twelve seconds.","clue":"","t":155.959,"end":163.597},{"id":"Pip","mood":"neutral","text":"I recorded memory before starting and the highest reading during the runs. Both go beside the timings.","clue":"Baseline and peak memory","t":165.165,"end":171.988},{"id":"Sol","mood":"think","text":"Repeated prompts can benefit from cached work. We should try different labels before promising anything to the ferry.","clue":"","t":173.556,"end":180.398},{"id":"Luma","mood":"joy","text":"Ten correct decisions from one sender on our practice prompt. A perfect run under these very narrow conditions.","clue":"10 correct on one prompt","t":182.999,"end":190.772},{"id":"Pip","mood":"shock","text":"Four brass slots just opened at once. Each one wants an answer before the tide reaches that stripe.","clue":"","t":192.34,"end":198.893},{"id":"Sol","mood":"fear","text":"Thirty urgent letters are feeding into the slots! The second one is asking while the first is still waiting.","clue":"","t":200.461,"end":206.654},{"id":"Rin","mood":"fear","text":"Hold dispatch. Our quiet little test just turned into a race, and the clock is already running.","clue":"Four simultaneous senders","t":208.222,"end":215.199}],"speed":0.93,"talk":149.044,"sha":"1a413f93fa0d9ded9fc3545961f84ea490b2ca3cafd6602cb8803bf131c43793","lips":"aaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaGqvBFFAtrrqxFpCsswBVVFFFAyzFpAwGIqqFpVTQtqGHGqqGqGqqqxuqGstEFFFwIGGGqszFFFvqqryDBzzzAzxuqGGqzEFuIJGGwFFyJIDEvtxFpBwqHGGGHABDBzAFFFrGAFFyEFFxJIrqqxBxtrqqqqqGGaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaGNwFVCCuJHVVVTIwAyzvPwBuqtyUECCDFEDyFvHHAFFFEBtAAwsqqqqqqBCuKTSpVVUHHGvBAwrwNTTwCCBxwtHGyVUTQtqqqqHGGqpVVFyGHwFFswVTUVOQNGGABxwvvPSOzCBBxvqGDVVzLKHuAyxusqqqqGaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaGGqFFFFFFFFMJHBEEEBztJKIGqBFFytvyDFCFBDFtqHGzFzFDxFzqIwFFCEFCMKHAyxxwwtIIGGqqqGGKFFIIxFyrGGIHEFwPHHMBAxxxuNHICFsLMHAEHHqKFyHsFEAxLACBEFFDzNMAusDFFxrGGNyAtvBCCywNNwAyywusqqqqGaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaGqdQVByFFrKBFFFFFDtwFFFEuKFVVvqIsuuwFVUwuACzurryFFFLKJwwusqqGGGGaqsBFELLHHuAzuGIxFFAKzAurqqqqqqqGGqGqqrByIuBpVpwsHvBBrJKKJLDFFwEAAzBzwBxCFyMIGFFFFBuJIrtEEvvftqqGHGGqqGGaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaqqtzFFFFCFtGGHFFFKIGryFADrHyFFEByusrrqqqqHREyJGvFFArvAqrrCVVSxtqGGGqqqqqruvBDyssDDvGJIGGGEFFCxxFFFAsvztJGHFVVUzrqGGGGGGqqqqqzEFCyyFFvKBFyqrEFDCxJIwvsHIJHGGqqGGaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaGHBFFFwPMDFCCBDEEDCvqaasCBzyzsHIDFFBPPKJMuFFzIxCzBuqHGGzDFFECCBAzuMOMIGGGGGGGKQQMEFFDABBBCBCAyuOJEDswCrHFFBBKIxCAuHIBFFECCFFsKNIGHFppFyMOHMzxuFyAADFFEAByyxHIBFFvEDDCAyxwtsqqqGGaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaqwpVVUAxxwwtqqqqqqqqqCpBIDFFFBxuFFFAuGHHvuNPOADBwwuyvuxvwAqHHuVVTyLQMHGGqINCxIyFDwFFAFVVVSvPLGGGGBAxLNyCBtAVVUTRyuHNHGrzFCfFVVVoxIwwvssHGGGJHvsuxzwutGGIHHSVTPNKsrqqqqGaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaGqJxFFBFVAcqJIqJHqqqqtAExLCFFVCsMCVUAvvFFAqLJzVTAxxzAxwIJHyCyFVzqsuFFCJJGtAytIICFFEAytrrqqqqqqqvEzsyFzIBFCtHqtvzFyMNNLBFFFAzxxuHIzFFywsCFEwtFFFFDFFDtquFAIxFDJrqsvwCzwvquvrIJKJIHGqqqGaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaGGtEFCtHGGGcrAFFFFFEBurrqqqqqGGGGqGqaqqqGqqqHJIxFFFFAHJIDFBqvCzwrHJIGGqqGaqIRlzvzFBrIIKFVVFDzvACBwtFFEvGIKKCFDAEBBDztrsvFurBFAJtqqtFFFFEzwrqqaqxCFFDzurqtFFCCzqqAFBBEDEwqryVFECEwrHIusrqqqGGaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaGqxFzOQPQGLFFFFFFCwFxstsxuGtDCCCFFFFFvCBztqsyEDCCCFFFFBsBzxvqqqqqqzBHIIIxFFzNMHHxrIHHzFFzLMGIqqsxCDyrqyECuzBvIOPHIzAqIHwFFDLQHJyuswBFFFEuDyyzuwyxJwwzADCzAAAzyxwtqqqqGaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaGqqCFFtLLAzsqLJuFFFFEDxtusqGIKLLHGAFFpkwtqqKJGqqqqqrsySSSTEFBuAzADFVpFAyCCyuvwLLMJGAFFFFzFFFFAuwtqIGqqaGqaqqGGGJLOFFFCeQVVFzvwyTwqIJHGrrsDFFCvuusqsxxJJrssuDFFDRNsrrrqGqqqGaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaGGMSRFVVvHBCyuqHHjVTSkyxuqGqqqqGKJDFEyPQNFVyqGuusrqqJMMHGGqGFpVpFFsGHHDUVTRzyuqGqqqJMAFFCEFssFFDAytssrqqHwFFyrGHCFFFEAxvuJOPQwFVppoSQurGqGNVVwHHvVVRvHJKHtyOwvxyxLJsCCuqHHtTVQPutrqqqqqGaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaGqGHzFFErsHvFFFEAvIIGGGGGuFFDBvHIGGGGGqqqqvBFFFDBBEEEFCAvyFECyIGGJJFExqqqGIvFFwKJFFCqtEFCJdBCvsqGJLGGGGGqqCFtIrGtFFyHtFFFFxKKFFxGzDFxIrDzwFFDBtrCFFFCAwtrrrqqqqGGaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaGqyFAsFsNHazFFFFCuNRRMDFzHwzxrqJHIEFFFBsuutFFFDByxtrwzyyFFAHHGHFFFzBExQSLEFzGIBAyvxwrqsDFFADCABAqJHvFFFFBuNQILHIAFAACCuJJbBEByvIMNIGGGHMLIGGGGGGaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaqJJJDFFFFBywqzFysFVVVVVTBzrqqqqqqqqrCkqGLHFpFBDDsPVUBtIKuDEBzwtsqqqquADzQFVVVVVBvwBDEBzwurruzyyurGJGGGJJsABxKMMJEVQHvzyxwKKsCFFFCrGGryFByvLOMpVwHvAxuvtHMMMHGGGGGaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaqqqGsuxFFzsKKFFzqtBxttGKLIGGqGGGGrFFAECzqAFEAzBzwIIHGGGGGGGGGGKRoDFFFwFFDyCFDwIJAFFwBrqwFVBqGIJGEVVVtqDFtqHuBFFDAuqqqqGGaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaGqruFCDFEBwAzCFEzxvyLIwBzAAFFvFFCxyFEusBFEFttFFFFFwFFwuwFBKJyBzwsqqGJKLKIGGqqqyFFFsrwEFEFFzIvAORQhwuuJJwAvqKyFwKKDFxGwuutKLLIGGGGGqqqIzFzBFEuIKKBpFzzDFArzywttsrqqqqqGaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaGGHFFrGuqKIHHFFFFsIHIEFFFFFvyFFMKFwxFECBzyuqqqGJONEFCBDFDBBBzBFFFFuAwvvtGHysuvIHIAFDwPMGGuzDFCACAtHNRQNGGAFFDBAzzyxwLPKwzwKMGGqzFFtHxEFFysuFFEBFxryFFAQQGKHGzFFFEyIOQNzFEvHvzvwvusLNLHGGGqGaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaGaLVVVDBErIIwFFFzDxtxAzvvzABzsuvGGGAFFyMPPKJFVUCttwuttsqqqGGGGGqqMDxpVJuQSSRAAuNIGqvCByCzyxswDDCAwvztwpVVRxtsqqIJJJHGGrpVpFtHrsrEFFFxyASVMUTCsrBsIIVVUBzyytrrqHKKJGGqqGGaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaGquAFwqHBFFFFrHrwCFFAsIHGGqqqGzFFzFFBEuqFExqqEFFyGHzFFDwIGGqtCFFyqGGGGqGGqwCwMEBuIJyFFvtFArCFxvyFFBvwAyuHGGqqqtwwqGwFFFtqGtFVDCCyJuFCzwrtADFFwqFFBBvHwyFxqFFFFBytrqqGGGGaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaGqHDFFDtBCyFFErIHasuKKfEFLKzAzzyuHsDCCBFFFEAzyxytJJJuFEBAyFFyxFFAFpFuqGHAVVvqGqswKHGqHxBRysqGqaHGqqqvFFtqqyFFtICFsqIuuwFFFFDDyrAFECwADxsFFFFxLvtCFFFDEDBAAEpVCACFBsHxxxtsxzLMKttrrJKKIGGGGGGGGGaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaGGsFFFFFysvDFVVUzNRUNxDTSQNqKKHBFVKLHuyEEsGAyvFFurqwBnRNtrqGINOLKHGGxFFzJJGvBFVVCzyvCESxuJMyywsGNQPOvsNJuzxqxsGxFFFvBAIIyVVVpBtvABuJuxutIHzlArGMQKHxFVVVNrGGGaqGaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaqqqGGFFAuCAuqBFztuAxsvAFFFFEFDuJHqtAxqGsBExyBzzBBttvyCwIIsxPgtqGGIHGGqqqqqvBMMyFFxHzDBBFFFFFDwvFFFFEuKGqADDDCwvxEFEAsqyFFDvJGGxzJIGuFFFDyFFAwqttrqqqqqGGaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaGGGEFFFFxtFFQQMqsFFFFEAvqIONLJGGqGGsDEtKIrHAFFFEAqtBCyDsKLHtEFAvLPIJMDAPRGPIHBFFEBAfxxyKHyFFDwuDFDBAxtILMOLHGGGGGGGGGGGGGqxBBCzGHtFFFAuqHszNAFEEyvFFEzDCxtBDCBzzxwutsrqqqGGaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaa","stretch":0.9143803680981596,"n":4,"spoken":163,"flip":false},{"title":"The Chairs That Never Empty","topic":"Continuous batching","question":"When one short request finishes, what can happen next?","correct":"Admit a waiting request","other":"Wait for every reply","why":"Continuous batching can admit another request between steps if memory and scheduling limits allow.","lines":[{"id":"Pip","mood":"shock","text":"Duck! Every chute in the ceiling just opened, and I just swallowed a birthday card.","clue":"","t":5,"end":11.228},{"id":"Sol","mood":"fear","text":"Catch that sack before it hits the glass! There is an entire ocean on the other side.","clue":"","t":12.796,"end":18.053},{"id":"Luma","mood":"shock","text":"Thirty urgent letters arrived together. We previously timed one request at a time.","clue":"30 urgent letters","t":19.621,"end":25.345},{"id":"Rin","mood":"think","text":"Keep the envelopes sealed. Read only the routing labels. Sol, find the old sorting engine.","clue":"","t":26.913,"end":33.91},{"id":"Sol","mood":"joy","text":"Found it. Four brass slots, four chairs, one wheel and a little sign inviting me to sit down.","clue":"","t":36.511,"end":44.357},{"id":"Pip","mood":"fear","text":"Those chairs are for letters! Get up before it stamps your trousers and sends you to the lighthouse.","clue":"","t":45.925,"end":52.491},{"id":"Luma","mood":"think","text":"Look underneath. A local server running V L L M. It serves several requests together.","clue":"vLLM / Local server","t":54.059,"end":60.939},{"id":"Rin","mood":"think","text":"Let us try a miniature version with two chairs and three practice labels. Pip, turn the wheel.","clue":"","t":62.507,"end":70.182},{"id":"Pip","mood":"joy","text":"A little postcard takes the first chair. A very long shipping label takes the second one.","clue":"2 active / 1 waiting","t":71.75,"end":77.303},{"id":"Sol","mood":"think","text":"The model builds each answer in pieces called tokens. In this game each turn gives both another piece.","clue":"","t":79.905,"end":86.601},{"id":"Luma","mood":"neutral","text":"Our postcard needs two pieces. The shipping label needs six. The third request waits in line.","clue":"A needs 2 / B needs 6","t":88.169,"end":95.45},{"id":"Pip","mood":"shock","text":"Two turns already! The postcard is finished, but the shipping label has four pieces left to go.","clue":"","t":97.018,"end":103.59},{"id":"Rin","mood":"think","text":"Crew, can we seat another letter now, or must we wait for the long answer to finish?","clue":"QUIZ","t":105.158,"end":111.387},{"id":"Pip","mood":"joy","text":"Seat another letter! That third one only needs three turns. It could finish before the shipping label.","clue":"C joins after turn 2","t":119.955,"end":126.856},{"id":"Luma","mood":"joy","text":"Exactly. With continuous batching, the server can change the group between steps when it has room.","clue":"Continuous batching","t":128.425,"end":135.365},{"id":"Sol","mood":"think","text":"Six turns total. Waiting for both original answers would take nine. Real servers also spend time reading prompts.","clue":"6 turns instead of 9","t":137.966,"end":145.268},{"id":"Pip","mood":"shock","text":"Why are the drawers behind me opening in such a funny order? Seven, then two, then eleven.","clue":"","t":146.836,"end":153.426},{"id":"Luma","mood":"think","text":"The model keeps earlier token calculations handy in what we call the key value cache.","clue":"Key and value cache","t":154.994,"end":161.147},{"id":"Rin","mood":"neutral","text":"Imagine each drawer holds calculations for four tokens. A request with nine tokens needs how many drawers?","clue":"","t":162.715,"end":170.311},{"id":"Pip","mood":"think","text":"Four twice makes eight. Then one more token, so three drawers with three spaces still empty.","clue":"9 tokens / 3 blocks","t":171.879,"end":178.411},{"id":"Luma","mood":"joy","text":"Paged attention lets those blocks live apart. A map keeps their order straight while the answer grows.","clue":"PagedAttention","t":181.012,"end":188.007},{"id":"Sol","mood":"joy","text":"Just like my socks. Different drawers, excellent system, only occasionally responsible for a missing left foot.","clue":"","t":189.575,"end":197.898},{"id":"Rin","mood":"think","text":"We still have a memory limit. Before trusting thirty urgent labels, let us race both setups fairly.","clue":"","t":199.466,"end":206.825},{"id":"Pip","mood":"fear","text":"Make it quick. The tide just reached the window below the red stripe. Our finish line is getting closer.","clue":"","t":208.393,"end":215.196}],"speed":0.93,"talk":146.436,"sha":"519ab292c606b04d738b0004a5604951c3fc27b3eccb65d15b8e3c3a7bea76ed","lips":"aaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaGqzFVVUtHGGqGGGKVVvtzDCJLLMKzBCxqHGqGDDzzuMOPLAACFACBxxtxFFuMIsGvFFFsqvBzvvvIHGGqqqqqqqaxAFVFvHzFFwNMGLOTOGtCVVVFADAyDsqrFFFxHGqGyEzwrGHGyVVSSOvurqHGqqqGaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaqGtASOtGIGzEysGJLKEVTROtqqGGGGqrGxFFFzrzFDrIGAFvuzFCAyvsHKLKHGGGGGqqtEECxvBDBwHHuBVUUzrwFFyKKAFFEAwqtxABDEFFxFFBLJvFVVUkutsqaqqqGaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaGGGCFFDwDAtwzAByIyAwrvBFFuzzzvJwxtszFFUSztGcAuHvBxtwwusqqqqqruFFAqJAFFFxFFFyKJJwBCwqIIuBFVTSRywwusuFFFAAywEFtatyFpvJGuBAswBwIJIwCBPgssrrqqqGGaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaGHHCyGGuDDFEEDDAAxrzDACCvGMPQNNvAzBAzyyxwtqGGqqGqxEFFyFFFFDDFFvvFzsBFFFDvuAxzAAACFFFzqyDBAywJNNKIGGGGGGGILMCFFFFFuGGGHFFDCCCBCBuEFEFECDwrINNMyFFFCuzyxrsyAAAzvKyyuttsrqqqqGGaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaqqBpoCDCvwwsqqGGGqqqGGwFFFFxvwFFFFFBtJIGGGGGJJGuAUTRvsqGHJIGGGGGGGGGGGGqqaGqAFFAqIKyFFFFEBBzvIIGGGGGGGGGGGGqryAFFDCDEEEFEBAvsuzABEDDFFDEzJJJBpVCCCBvqquzCxtAFFyBDDFBDFuvyxKKFFArGEFVmzwusqqqGqGGaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaquFFFBCCvNLGJzFFFFCBxwwxKxVTVVuHuAyvzVVDtyyvsrHJLKJGGGGzFFFVVsHvAuHGyCCDAsqNRQHFUSTSxsHLsvwwrHHAVVVVVyKvyzyAvJxyvutMSSNDRBwwtIuwwuqIvrxAyCVVBtHyPNdraHKLLJIGGGGGGaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaqqswFFswFFFCBzzxuvvtrHHHGqqqqqsCAzDFFuqtDFEwMMKCFFFvtACzvuDFFFFFEDxrrvAAAAtHNmECztcPBBzvsqtOPwtttsrqqqqqqqxAGLMJFFFFFFCJKJqHLLLLzFFyHHAFFEwAFwqsyFDLKGwFvqHARxruxwsqqqqGGaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaGqxFEEFORHJJIICFFFFFEBBBFFEFBHMCEvsyFFFDxNLxzwwvtquEzHHqLNIHEFFsHOMxFFFFFFAOLyzztHHIIFFFEzqHIHBEpFyqGKLzONtyCFFEBqADCAxvKMLIGGGGGGGHtDFDuqqqqqqaGGGGGGGGGGGNJIvFFFFDDCFFvxFFFEFFEAyxvsqqqqGaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaGqVFFDFzFFurItFFFALNHGHuVpCyraJFFFuJPLGzsGGFFBKNIGJKBFFEDRyvsqGqLVDutFFVFTzxyxDTURwtJKuxqrwvvvwAzxsuvqGIwBzrJKGGtLOMKzQtGuutsruMKsrqqqqGGaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaGqqADCEFVVCEEzwAFFFCzvIHqqtzAxrHGruzDCyIKACCBtHwDAJuBDBvHGrwEFFFwqHvFFurwusrqGHHGGGGGGqyBCFFBLHGyFFFFxxrrAEtIJGGHJwFFFFFEBuqqqGsEFxtrtFFArzDEEFFxFxqHrzyvsrHIJHGqqGGaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaqqxVFwqsBFFBMLGCFFFFFDvruxBFEwKLGJEFFrHACAMLKtssIKLKJGGqqqqqtvFFLMOCFFsFFDCBACFFFwEFFDyABCCDDBtJLKLKxwrqqHKLLLJGGqqqrrAECuIHyFFFFFFtstxxqHsEFBKHHrtzzxrJKJGqquwvuvzzyyxusrsrqqqqGGaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaGKMFFFCNuFVEzALBFFDAsFVVFAxsqqqGurqIVVFCKMHGHwSRysACNNGGGBxvxusHJJIGGHGGaqqqaqqqsFrvALNMAFuqDBvwxxFFDyBFysBpNOIGuDDFFAGHHCFFMPuyxuMMGqvCVAHHGIHGIwtqzEVVRvtrGqqqGaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaGGGIIFFFFFCzxurqqqqqqGGqGGGGHJCDDDFFLNLyFxKIxACFvDFDCFFFtFEABFEDBBBAxvtrqqqqGGGGGGGqvBABBFFzMJIGyFFExFFxJHGHvAyFCCFFFFDABCCzuMvCxIvwHHHEFEABByJJJJHHGaGGGaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaGGOVUBEDxIFFCFVVSFFEzwFVpuIxusqqGoVVjHHGGGGBFDEFFuuswAAPxusGxDEBzxxzwuuvwuuusqGIIGGGGGtwBBxvrHIszkByvsrrqqIJJIGGGDFvrLFFxtHvFFCFFwMJGuBIIyFFFwxNSQNFwrCFCBDEFFFFuyzurqqqGGaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaqquyvrKLyRTRIqHtuvtsGqqqqqqvCFKGtFFFtHLAFFEEFEFALJqrDFVVwJLwxutsrqqGGGGGqwFFNMNAFFFuFFuqzFDDtKOFFFEEDvJrBvIEFFDqtFtKICFFFyNNJGEFFBqHMLJtDFEFuuxCFEyKtstxAzyvtsstssrrGqqqGGaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaqGHKKyFFuGJJGHHDFEAyHHHIrFFAtttrqqqqqszFFDBzyqGCzvFFEsGqtzDEFzutvzBAyzCDzqHyEEyIrrtwxHHEFsquBFFCBwtsrqqqqqqqvzFFFFALLFFDACDDCwJrqqyFFBttEFtGrEFEFzIuCVEEFDDFzADzqHwFEEztqHJIHGGqqGaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaqpVVVUTsAtHHBFVVVxLGGxyvHuRRyxvvuqrvxwusJUVVyrGxwyzwuwvuNPTHtBrGGgVUzAxurqvDCDywAyvrGqJOUSOFVVUxCzvwxwsqqqqqqqqqqqyFFpCzywtqLLyDDCAzzvwFFFBxwqKVByyFVVVtAxsrqqqqGaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaGquDzxCpVFCEFFyqqIJADArIKLIqsxDDEDEDBCBCAqIHyFFutFFFDxqIHxDVzqHyyvEFFBMMwBzAuJIvBUDCzwyzACCAAzFFyIrsBCtJvCFFFFAtByqIuDFFCyFVSCwwvtqHIHwDBPNHIJJJIHGqqqGGaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaGqzCCCCFEFFEtKMzxwwtqvyxqKNKJuBFFFBtHAFECyHNGIHzEDrHBABCFEDwLKJxwwuMIHtsHHHFFFvHOHAFFBqsBzwvvtsMOLGGqqaqAFDFFqJIvFFBMTKHGzzrwCFDEEDCJMyFFzIAAAwNrBDEEyJMIyFFyFFFFFyIKyFFFFFEDBzwOQMIGGGGGaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaGHFFFFFuHJGrVVVBvKSOGwBAzsGMKGGxFFysqqqIHGqqrtFpFVCzxxACyxyCDCsIJtEEAsHuurrqqqqqqqqqHNSDFFyHGGrwzzzuIwFFVUCzKIsxqGGGGrwAAzxQTHGFEAxLLuKMSVOJCFBBwHxxuqGIusrqqqGGaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaGqrAFFxKGtEyIJyFEzILuByywDFFuKLLIGFFFFFKJGGuCFFEuHJLKHtzFFFAwCsqrsDFQvrqGIGqqqqqxEzAFEpCqGGqHIJBCyqIKKGwDFAqtEFFFCBFFALLJGvCCAvIrrAFpDxFFDuxzAysJJwzvqHuBFCywusHIJJIIGGqqGGaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaGqGKFFuHGGqsyEFFEwqqbrqqqqqqvzzFVTCxJJBFVVStqGIIHGGqqaqqrstFFyrDFAttBDzyxxvtIIHGGGGGGGGGGGGsyFzGJJxFFCtIIAFzIGrBByywsqGGGGGGqqGqCFFFFFFErHxFFEwrzCFFFFzJGsFVFCrIqsFFtGGAFFDFFALwFDBDCFBsGqHGqGGFFFCuqGGGqqGGaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaGqxFFLPPNGLFFFFFCxBFuxCBBBFFFEBBBAAzzABBzyxwtqGJGGGGGGqDDIIzFFFqKJwFFwPJKxyyxuGHuFFuvBDtsBEFBsLvzwwrrBEFFFFBrwyxvKMLHGqxFFzFOQKHGvFFFDxKPNGGuFFAGLNPPJFEwFAqJOLHGHAFFFEDAyAywurqqqGGaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaqwFFDrEFvHqJIFFpyrGqHHGGGurJKVVVVFEwHEpAQJHruwywqIKGHGGyFxtBEAxyCAzzrqFBBFFFCEuxEAvsJPOJHHCURNtrqqaGSVSVUFFBHGtDEzBxKJHvyEVVVRxwvutsqqxCMMGtFFyIwuusqHsEpCyJMKxusqqqqGGaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaa","stretch":0.8983803680981596,"n":5,"spoken":163,"flip":false},{"title":"The Crooked Finish Line","topic":"Latency and throughput","question":"Which measurement tells us how many replies finish each second?","correct":"Throughput","other":"First token latency","why":"Throughput measures completed work per unit of time. First token latency measures the wait until output begins.","lines":[{"id":"Sol","mood":"joy","text":"Welcome to the underwater sorting championship, judged by Pip and a suspicious octopus.","clue":"","t":5,"end":10.671},{"id":"Pip","mood":"think","text":"Disqualified already. Your first machine has one letter and the other one has an entire bucket.","clue":"","t":12.239,"end":18.31},{"id":"Rin","mood":"joy","text":"Excellent judge. Concurrency means how many requests are in progress together. Start both trials with four clients.","clue":"Concurrency limit   4","t":19.878,"end":28.864},{"id":"Luma","mood":"neutral","text":"Ollama can also handle parallel requests with enough memory. Allow four and record the settings.","clue":"Ollama / Parallel enabled","t":30.432,"end":37.109},{"id":"Sol","mood":"think","text":"Same machine, one server at a time. Same model revision, matching precision and exactly the same practice labels.","clue":"Same model and hardware","t":39.711,"end":47.651},{"id":"Rin","mood":"neutral","text":"Match the prompt format, context limit and answer length cap. Warm both servers before their timed trials.","clue":"","t":49.219,"end":56.859},{"id":"Pip","mood":"joy","text":"Twelve labels per trial. Each time a client gets an answer, it takes the next waiting label.","clue":"12 labels / 4 clients","t":58.427,"end":65.022},{"id":"Luma","mood":"think","text":"In our imaginary race, Ollama finishes twelve requests in twelve seconds. No failures.","clue":"Ollama   12 in 12 s","t":66.59,"end":73.44},{"id":"Sol","mood":"shock","text":"V L L M takes eight seconds for twelve answers. No failures either. Even the octopus looks impressed.","clue":"vLLM   12 in 8 s","t":75.008,"end":82.419},{"id":"Rin","mood":"think","text":"Crew, which measure tells us how many replies finish each second, throughput or time until the first token?","clue":"QUIZ","t":85.021,"end":92.96},{"id":"Pip","mood":"joy","text":"Throughput. Twelve divided by twelve gives one reply each second. Twelve divided by eight gives one and a half.","clue":"1 versus 1.5 replies/s","t":101.528,"end":109.688},{"id":"Sol","mood":"think","text":"Why did the slower machine start answering while my screen was still blank?","clue":"","t":111.256,"end":115.605},{"id":"Luma","mood":"neutral","text":"Your first token arrived after one second on Ollama and two on the other server. That was one request.","clue":"First token   1 s vs 2 s","t":117.173,"end":124.426},{"id":"Rin","mood":"think","text":"Measure full latency too, from sending each request through receiving its final token. Count time spent waiting in line.","clue":"","t":125.994,"end":134.021},{"id":"Pip","mood":"fear","text":"Six seconds for one reply! That feels long with water climbing past your nose.","clue":"Slowest vLLM reply   6 s","t":135.589,"end":140.96},{"id":"Sol","mood":"think","text":"Check our priority answers. Somebody could win by putting every letter in the wrong tray.","clue":"","t":143.561,"end":149.805},{"id":"Luma","mood":"sad","text":"Both got eleven right. Both held an urgent ferry letter because it mentioned the old museum ferry.","clue":"Both correct   11 of 12","t":151.373,"end":157.508},{"id":"Pip","mood":"angry","text":"My friend is working tonight! That museum ferry has a flowerpot growing out of its chimney.","clue":"","t":159.076,"end":164.441},{"id":"Rin","mood":"neutral","text":"A human checks every destination against the current directory. Hold ambiguous labels aside. Nobody gets dispatched automatically.","clue":"Human route check","t":166.009,"end":174.98},{"id":"Sol","mood":"think","text":"Our little race favors V L L M for this rush. I would keep Ollama for quiet experiments.","clue":"","t":176.548,"end":183.33},{"id":"Luma","mood":"neutral","text":"Repeat on your own hardware. Record peak memory, errors and slow replies. Twelve labels make a small sample.","clue":"","t":185.932,"end":194.479},{"id":"Pip","mood":"fear","text":"What is that shiny red lever marked express? It just lit up beside the emergency door.","clue":"","t":196.047,"end":201.387},{"id":"Sol","mood":"shock","text":"It offers to send everything outside. Somebody even painted the word free.","clue":"","t":202.955,"end":207.351},{"id":"Rin","mood":"angry","text":"Hands off. These letters stay inside the hall. Let us find out what that lever really costs.","clue":"","t":208.919,"end":215.204}],"speed":0.93,"talk":157.92,"sha":"c5c53ebcf685260e050e55f6ac2f660e365c31b60fd1f4d554c9c0ef5f71e72d","lips":"aaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaGqrwFFFBruCFDzHxzDFCzCFFFEDFFFFwKIDFEBzzsMKEFBsrBzvJLxFBqqqGGGGGGGGqqGHEFFFxuKGGGqqDDzrqHCFFBqqqqqGqrwBxKvEuqGFFwMCFxKrqNVVDsqsurvvrIJIGGqqGaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaGHBQVOGHxVVVVFyHdVVSTBtvDFEtDVFyvtqqqqvCFzHHCVCLMGuwvLMKyyxvwswCCQKxFTyvvBVUvrzzxrGqqqqqqqqGSFCEDFRVxDEAttBSRxwtsDOBFyCBytLHVVVTFFvrqVVvGGvrqqHHGGqqGaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaGuFFrJLLFFFFFCtHLyFFFFFvrHJJGqqqHyFFAIHIEFFFDzxuMSNADCDEEDDBAwMKHAFEEFFEDDByCCqIHGzFFzsMOKHGGMKGGuBCAyxwrHHIDFFFvsCFCwJNNGNvrIFECvvyxwusqqqGGHLPLGyFFFxHGqsFFEzrHqILHHzEEDEEDCAyuOIuzHIIIIzFFFFrIKHsDFDBBzzyvusHLNNKJGGGGGGaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaGqAFFFEuFFFFFBvxjAytqsyxCFFFLKzDByKvAmDBAtAAAsHJwTDBEBxAEDAvBwqtsCUuKKLIqtxIAzxCBvHGrtyPwvwuvutrqqqqqqqAFEFFVVFDtHtEFFEEBzuqquAzzwsDFxquFFFFwuAKKMEFutussrIJJHGqqqGGaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaqGqJLLDFFCBENOMDFEFFFFBuqGGGGGGGGGGqvFFFzKLFFFzFFFzErJEFpFBvrqqqGqqIJKKyFFFEFAEFpVVyzyxvsqqquyCxwFEyIuvuwusqGqqqxEUBtJBDAsyxJJBFEwIxzyxtqsyByvsJDEURvqrAEDyuxJJBFCExqqyUTwqqzxJHvFFFzvuurGIIGGGGGGaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaGqxEFFFuMNGFDqIHyFFFBGJHGGGsFFFFFFBAyuqHHGqqqGGGIIAFFFwJyrILKGHCFFFEBzvGHqszCEDDDBLMzFEEEEDDArGqqIHIBEFDBwqGqqqqrvxDFFFBysFFFzHKPOKDFFCszDzLNGsBxHHFFEuFFzKLHzDDBBAJMIHxFEEDCCAyyuKMKGGGGGGaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaqIHDFVFFEtrtyAyzwrwvsKLGGHBFzHIHCVVUCQMusrqqqDFFuLPIKJRVUQwDtGIGDVVVECzyuGJGqHFFSvGLRwCywsfmUUBJRLxutrqqqqqqqqGFFwrqLAFFvIQKGvFBAEVBrHMMHGxFDvHzwuvvDFFFxBDwrqqqGGaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaqqyEzDVVVAyyAAAUVEyJwvvyPxyxtrPOyuKKLKHGGGGGqqqtEFFFAxxFFFFwwzRysGtFDBFMNLFDLHIrAFVEFCsrvBzrqJszVVAKKJJBzxsIGzEFFusJLLAFyqtssHJIGGqqqqqswFFFFFwIHtFVVDwtuxwsJLNONJGGqqGGaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaGqsttzFFFFAwyEFFDAtqsxAFFCvrsuBCFuGGBEvGJIHGvAztqGIJBFyqzDDuHGAyrHsEFFFBsrqGvADAuHIvwwvrHHGGqqqqqswFFBrBFFFFFFFCJHrvBFBwBAtqGGGqxFFFCFFDFFwqTVFxqHxvrCFuJGGqqzDFvIICFxrBFFxsIGGGGGqGGaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaGGIIAFFFFBzvtrqqqGGGGGGGuCEHMHBDDFFyLzDtJLHwFFBMCCSRIJEFEEEFFFFDEBAAqqqGwFFFFFEyQOIHHtFDCFCNNNMHxBuIRQNxFEsJAAvvtrJGGGGqGGGGGGGHIAFFuqCFKxzysGPIIJyDDEFDAAEFDyRMtDCuyHIIIFFFxQLGOxFFDqIAAwuurqqqqGaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaGGIFFFFFCrHGGqHKHGGIIvFVVFFurxEtAVUUDwBvqqVVDAHIGFFVFDurrGxFFFsJRKGqqqrvFFACCCrGGAUSPyvrqqxAAvHNNQRNFTwqsvusrrGIGqGIHFFVVDuttCswVUSlzyCtsVVCwqqzBxwsqIHGqGCFtIMHuwBCQwvttsqqqqqqqGNSBvEuHHyQPNKHGGGGqqGGaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaqquCFBwFFCsrqsyxJIqAFFFFBzDyJJEFEEBJIHFFFwqqvCFAuJJrCCAxzytqqGGGqqwEFDBDFUAtIIGGxFFFDBvJHHFFCuuCFCywqGGGGGGGaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaqqwEFCICFFFNMKGJCFFtHAyAAwEVVVUSzvruOSzIHHyDBuvFFFAzzuKKKJFErtCzutszCEDBAuqCFFFyvzFFDCzzBCwtzDDxHLxFFFEAxvzzyyzEzrKDBtEFBJLLzAzsswurqqqqqruzQuHruByJIqwFFEywuvzyqssARfIIJIGGGqqqGaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaGGsAEFFOOFFyHHHHBFFAFFFzrwyMQMzArNPJAFFEAxtrqqqqqGGGGGHBBBwQRLFFEDyEAAuqwBCsOKABqKrFFFxNQPKGHIIDFEyEBQSQLDFFtDAAzqNJHHAFFFFCFAMJtFFFrIxBxwvusqqGGJxEDuLJKzCDCBOTQGuFCyIqtEFCHAzzzyyyzzzxxxxxwvusqqqGGaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaGJOUDFCqLVJGOVTPFVVrzDANPHGzEwvEVBxyDArGrFVVVVQusrqqTVVIHGsxwBywLKwAUTSzxvuxqGtBUVtuxrGHwVUSjxyuuqHuRRPOuNJGIuzxvvwCTByvsrqGJJIGGGGGaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaGqGKCFVyqqGqqqqNFFEDCAvsqqqqqqqqqaGGxFFDDFFFFwGHBDCzsqqqqszDDBxIIvwtrGHHGGqqqqGHJJFFEyFFyExGFCwxFFFCBxsqCFvqqFFEBvryFxDFFCFFFCECAAzEByFFCAzsIHDFDwsqqqqqGaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaGqqzFFzHGqwDUSssvwCDuyutvRwrqqqHGqqquFFFuIIxFFFFFFBsrwCBAstzDFFBJuxvsHHGrCFFDDFCzBFDxCAsFyqtFFwEttzEFEDtLJwvvtBDCFFFFFxsqxEFFwKCDEAvusGGtwvusssssrqqqqGaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaGsEVVDIHHHDFVECBwEwLsuFFAHHCABxHIAzxSSzwrqHIGqGVFcIzCFAMMzxxutGGGFVVDAzsvzMRCsHGBVVVVFFxGHTVVvHGHyBUAywurKRRRvvyswwqLKGKLzEzzwsqqqqGGaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaGqAxIJwFFEDFzxLNyFBvqINMGqxFvIvFFyqqAFFyOQHyBBDBByLOPxzBAsAFAyKNGsrJHIDFFCzrKIDFFEuqHKHzBCAywusqqGGwFFFFtFFFCsAFFttFFFBLKHBEFFFAyFAJvDyKLKvFFECDCBBxtuqqqqtyBFFtyCCrIFEBqKQLGNBwRQQIGwEFCvGMMJKuCCxDCBDCBFvzsGHvyAywurqqqGGaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaHPVFFFFEACFFECDwFFBAuJGAFFDzFFEwJrqqquwvEFDzvAEFFDxrsDFFDysquACCtvFwFFxJHvFFpzsIJJHGGGGGGqPnEADwsGHuBvqqqqGaDFAzCDEDCCBAzusqqqqqqqGwrqqqAFVAqGqssGIHGBFFEvusqqGHGqaGGaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaGqwEFsKFFBJGqzFEFFFFstFFFFFEEyuBFFFFtstwCSvtGqqqqqqswVzqtCEECtGqqIwBvGHqruxOvvxxuxvsqqqqqqqGqqqqqGqqqhCDAwzyyuKvwvtKKKJtBFFFFBvrvFDrqHwTTRPMwusKKJHGGGGGqHqzFFFFFFyrHvxFFBrzCCyKJsxzxHDDNNJtBFCAtKLwzNsrrwsqqqqGGaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaqppvBFAMEViHNPKVVUByCAysvFpCzvrsvAFFywExwCVVBHGwAqHOPIGtBERMsqJMMJHGGqtFxrIFVCLJszFFDVrHrBQSMpVVCryzrwwyDFFsJzAwSNxzuqHxAzyywtrGqqGaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaGqwFAFFFyHFFFyIHuEwKDFFFAzFDxEutFEzvDFCrGtyhtsrqGGGGGqGHJwEAwxFEBFCAvqqszAxBCtGvCDDAyuADvwDDBurGGBFEBytrqqqqGaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaGGHuFFFFDzMCFFECBysGGGGGqqqqqzCBBwNMwADFAuAzyuNPQPPHKCEEDCBzxvPRKDFFDxrwwrvzyxwwutrqqqqzFFCCLKHGHDFFFFFFFDsxCsuztyCFDtDFzvCFFFEDrqJHHCFEDAxIJJHGGGIIGGGqGGaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaa","stretch":0.9688343558282208,"n":6,"spoken":163,"flip":true},{"title":"The Price of Free","topic":"Local and remote costs","question":"At eight hundred jobs, which option costs less in our example?","correct":"They cost the same","other":"The outside service","why":"Both cost thirty two euros at eight hundred jobs. Privacy requirements still exclude external processing.","lines":[{"id":"Pip","mood":"shock","text":"The paint is peeling. Underneath the word free it says free brass spoon with every annual contract.","clue":"","t":5,"end":13.629},{"id":"Sol","mood":"joy","text":"I can see how that happened. Several major life decisions involved a free spoon.","clue":"","t":15.197,"end":20.455},{"id":"Rin","mood":"neutral","text":"Lock the lever. We can compare prices on paper while the local engine suggests routes for review.","clue":"External service locked","t":22.023,"end":28.709},{"id":"Luma","mood":"think","text":"Imagine a different job using public practice material. Compare equal accuracy and capacity at the same deadline.","clue":"","t":30.277,"end":40.121},{"id":"Sol","mood":"think","text":"Here is our pretend monthly ledger. Equipment costs two hundred forty euros and lasts twenty four months.","clue":"240 euros / 24 months","t":42.723,"end":49.933},{"id":"Pip","mood":"think","text":"Ten euros each month for equipment. Even during winter when the harbor barely sends any letters.","clue":"","t":51.501,"end":57.164},{"id":"Rin","mood":"neutral","text":"Add ten euros for maintenance work and four for idle electricity and cooling. That makes twenty four fixed.","clue":"Fixed   24 euros monthly","t":58.732,"end":65.614},{"id":"Luma","mood":"think","text":"Running each job adds another cent for extra electricity and cooling. Watch that meter turn.","clue":"Local   1 cent per job","t":67.182,"end":73.281},{"id":"Sol","mood":"think","text":"Through an outside interface called an A P I, we pay separately for input and output.","clue":"","t":74.849,"end":81.053},{"id":"Pip","mood":"neutral","text":"A thousand input tokens at one cent per thousand cost one cent. Even I can do that.","clue":"Input   1000 for 1 cent","t":83.655,"end":89.997},{"id":"Luma","mood":"think","text":"Five hundred output tokens at six cents per thousand cost three cents. Together that makes four cents.","clue":"Output   500 for 3 cents","t":91.565,"end":98.567},{"id":"Rin","mood":"neutral","text":"Assume no extra provider fees or setup charges. Both options need the same review work, so it cancels.","clue":"","t":100.135,"end":107.572},{"id":"Sol","mood":"think","text":"Each local job saves three cents toward twenty four hundred cents of fixed costs. How many jobs cover that?","clue":"2400 cents / 3 cents","t":109.14,"end":116.944},{"id":"Pip","mood":"joy","text":"Eight hundred jobs! I divided by three and only had to borrow one tentacle from our judge.","clue":"","t":118.512,"end":124.711},{"id":"Rin","mood":"think","text":"Crew, at eight hundred jobs per month does either option cost less, or are they equal?","clue":"QUIZ","t":126.279,"end":132.328},{"id":"Luma","mood":"joy","text":"Equal. Twenty four euros plus eight locally. Four cents times eight hundred remotely. Both cost thirty two euros.","clue":"800 jobs / 32 euros each","t":141.929,"end":150.018},{"id":"Sol","mood":"think","text":"At a hundred jobs, local costs twenty five euros. The outside bill would be just four euros.","clue":"100 jobs / 25 vs 4","t":151.586,"end":157.913},{"id":"Rin","mood":"neutral","text":"At a thousand, local costs thirty four against forty, provided our machine still meets the deadline.","clue":"1000 jobs / 34 vs 40","t":159.481,"end":166.611},{"id":"Pip","mood":"fear","text":"Nobody gets to peek at these letters. Even for two free spoons.","clue":"","t":168.179,"end":172.795},{"id":"Luma","mood":"neutral","text":"Agreed. Access limited to our crew, outgoing connections blocked, no private labels saved in the logs.","clue":"No private logs","t":174.363,"end":183.702},{"id":"Sol","mood":"think","text":"We checked the model license for this use. The sorter can suggest destinations but cannot operate the gates.","clue":"","t":186.304,"end":192.639},{"id":"Rin","mood":"think","text":"Keep that boundary. Put each approved letter through by hand. How many labels still need a decision?","clue":"","t":194.207,"end":200.487},{"id":"Luma","mood":"shock","text":"Twenty nine cleared. The last label is wet and Minnow wants to hold it again.","clue":"","t":202.055,"end":207.193},{"id":"Pip","mood":"fear","text":"That crooked moon stamp is mine. Please, Sol. My letter has somewhere very important to be.","clue":"","t":208.761,"end":215.198}],"speed":0.93,"talk":152.223,"sha":"b2a13e2b2b1ae820691d16b578214f0557c29be430c3793d959cb84e10772418","lips":"aaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaGrAqwJFFFFsKFEVNGIIEFFFFFEvsqqqRVVBxwFFyyCByutqGGGGqqqqqqqqqqqGGqAFzswFFFEFDzrqqqqqGGGGvFFBAzyttAxqLONDDAysMIGGGvCCCExtquFpVVVUwOQJGGLPNHrDFFCyxvuutqqqqqqqqqqqwExyrVVVtxDBytrGMSUVywyACAsHHPVTztHuUTNNKGGGGGIGGGGGaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaGqKECrFFBKJxCAvsyoDvDFvymUAqqvtsqGGqqqGHJKJFFAsFFFBEFFEuzFDEVEDAsGGqqqGxBzJJAFFyuzCDDCtIHGqwAwtDFFEFCsrvxsGqFFFEvJGGAFFFDytrqqqqGGaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaGqrxCFFwIGHFFFBFFECtrzAzxvqqqqqwFzHFFBsvFFxrrzFFFzqGGsDFFDtJHyxKzEFEsHuDFDtrzCBAywsqyFFvEFEFFFCHvFFExyEFFCMwDFDKLIFvsJKFFEyIJGGGHJJryDDAsGIIHGGyFFEFyrtBBCBzywurqqqGaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaGquFCDFpFCMCCABCDDAtqFFsJBFxqJhFVVVFuyEFFCLDFFFFCrtJyFysCFBqIHGqqqIIIyFVVDuqqGHGqzBNNMHuyAsqqNNFFAzwwwvsrqqqqqqHDDzrAFFFzqtzFxqIwFFDJSVzrqGHABzBMMLxDDxMBCDyrtFwGIyVVUCMLvBqtuwtrqqqqqaGqqqqaqqqqqQVyqBFNLLgFFFFEBDAsqCFFBqItwERONvtsssrrqqqqqGGaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaGqGuFFFFFBByvFFFFFFxqGxsHGCFDEDwvrsyEFFCrvFFCAFFFwHwwrGGGGGGqqaaHBwqAFBsGrtEEDzvIIHGGGHHGGGGGGGGqqqGHDFBBFAuzAuqGuFFCEAyFFFFEAIHrrtyBFFBFExKIGGHIGGqqHIayFFAqsAFFCCFzvrGHIHGGqqGaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaGGJzFFDAyBFFFDDBLLqzEFArLsADDzyrGGtFFDrIwFyqswvsrqqJHGqCFFFvDFEvADFFAyxBFyJuDBtBDyEuQVVpwFFstFFEFFAyywJOPDEQxttsJHGMDBBAuwBAusvsrqHKJIHGGGGGaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaGqxFFuILIzFFFFDFFFFFECCxMJHHBFFFFFExKtBBAzwJJGqAFFBvIwCBtGGHrFFFDHsEwJzCDFDyFFFEECtHJJICFLLutJIzCBzsJHBFFEBzzywvusqqqqtFxrwCBqIKIHHGzFFDtIzCtGHFFFExGGGBCyuqGIIJIGHGqqqGGaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaGqrvFFFFFCzrvEvKLHGIMDpVVFvxFVpzJyCCDFxzFFxKLABztIHzJLRxqKMLGuxCECFwqHqqKLFyNzDIwDDFAyuIqJvFFCzwusrqqqqqqqrBFFDNNHsFFAIJHqqqqtzFFfFEILxFFFExuusrqqqqGGaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaqqHxFECBUpECrHKyFVFEvssyEFAqxFFFzJIGItFFFFyqruwyEFuqIIFFEBAsIOVFFFCxutrqqGGGGGGGqqquCFvqAFFFxKJFFqqyztvxzyuqGGGGGqqGtyvwCDsqvFDtGGqqyCDVFEuqrszwrqGGGqGGaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaGHVBHGqFVVVpBNxCzusqyAxsHxvqJJGDFFxqHyywssIKGGQCvHqtzFEAxNSPxAxsqHsxrGtpVTBCyMvvtHGHGwVVUvMKHqzEQwuuOURMBhtrqqGKIGGxFFFxFFFVVFAHAEBxsFFFFyDFVVVOvrGqqHHGGqGGaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaGGGDVVVVVCruEFBtxFuFVVyqqyuqqKwFFFvGAFDDztwDFxJLKKFxILMKFFFAvLKGwFFFBHvCVUBvvCBAtqKyFVpyKLGHrGGHxyCFFLLLwAOtrqHKKKIGqGGGaHyCvIDFFCyFEAVVlqHsuyAsHKJHtBFDwJLKxAwsqHKKKIGGqqGGaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaGqwyMPQMwBCAxxxyACyqtBCtHLMGIxDvqHtBxrAFFCAtAzrGGHzzyxKLwwLNNxEAzxqGGKJwCEDAvqJvxwtIKKIGGGGGqFFFqraBFFFsHLKICEEAKIzFFFuwALMJzFFFFFFFFFwAFFFzAFFFAtGIKdFFFwGIvFFFFFBKJzDCAAzyJJJIGqqqGGaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaGqEFBILawFFFssBFAvrrttKFFpFytrLIFFFEBtHHGGGqqHrtAFFFCwtqqGHLLvFFEzGIGGqqGIwAFDrIGzFFFuqwEFFvxFFytDxrJKwFFCwIIvsqzFFrILGHutDDzurHIHGGGGHHGGqqqqGHuEFFFFFCExJDpVUABysqIHGGqqqHIEFAyFFwADzrqqqqqGGaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaqFFFFJItFpFDxFBsrqIBFVVVVUSOtqaGNONKGGGITVDuFvyVVVSxxyrvSSxrGGGsxAxyxxuqdDDxsJBCByzztrAVDrIDtsDVVSyABBCvvBzxytKvFFyIyqtAAuGHCzxQPzBwrHyCkMurqGIIIIGGqqqGaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaGGIIIFFFFFCzwusqqqqqGGGGGqqADBFFuHwFFAABurIEFFpFwtKHGrvFFFFFFBrqIFCxtGFFFvFExTFAGJJHxyxrJHCFFwJIGGxCEFCzwsHJJIHGGGGGGGGGGGqrFFFFDFsuCFsqHqAECAxtqqqGGaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaqqCFFrsAFExrqqqqIHCFExyFCsHCFFFDuyFFFFEJHqGrwFBJJryBxIrqsvAFFCqvAxtwurqqqqqqGsFFFFxKKBpByvJIHvySRRyvvvIylyHIItCUBwIwAwsuABzyDFCtGGrtutsHqqqqqqqDFFFuHqIJwFFFAvKJGGqGHzFDwIuyxvqJyFFFDAAzAxvHJJJIGqaGGaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaqIvwwuvFFxBDwtuEFpnnzuqrIHGGqGGGGqqqtCFFuyCtGJuFFFEvIGGGHGGqqqIHxFFFxqAVVFBuvyBFFAusrHIHGGqqqqqvCByQFBtIJEFVCyxyFFFEvFFBDDuzFFxIGGGrCFFByBFEAtssrqHJJGGaqGGaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaGGtDyGHFFFFFFzKJByyxvIGqqqGGGGGqquwFFHxCsIHtFFCKMHGHJGGHDFFyFBGGAFFFFBtyFDBwMLIHHHBFFFyJtBAxwtqqqqGGGGGqqGIBFzuzFFFFAzAyFCEEzMOLDFFDCNNNGyFFFFEEEuHLJGyusFFDryDDDCCBBAywusqqqGGaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaqypFFAtVVBuwtqGFFVRtGLNKHIAtHHABvsEyqGBzxKPtCVVFsxwtsrIKKJHGGGAFFFwFFCysHBBrqOKFFEtHHHBFCByMRQGGCEBxwutsHOPNKGGGGGaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaGqsFFDBFFFFFDCtIIHGqqqqqLVVnsqJKLKyFDvKJsxyFFFFAJwAuqqJtzyFFFFzqJIItxxxwuttsrqqqqqqqqqGGGqqqrSVDuIsqGAFFFFFFEDCAsHwAxwBVxqIKLvxxxwtJHGqswFoxqqGGGIGGqqGGqqqqqqruwFFFBqGtDVVEwFxuyCFFDtBEwKLKKMFFFEECACztGsBAABBwzAiwusqqIJIJJIGGqGGGaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaGqAwILDFvqGzACFVVFCEzApVCALKvACCuKGGqqqGCxFFFJKIBACFzsHJKJGGGGqqxDvLFFFFFEuGvDExLFFyuBFFAIqvFFwIGszCFECKJzAAzyIHrGqrsFFqHxDFVuGGeRVErqBFCtGEwuDCxrGHJIGqGqGaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaGGGHyFFqGGxFBqquFFEEFFECJHAABAzywuqqqarFFFFCqMvCrHJHFFzqqHADFFzDFBGHHFFtDFDAxtwAAAzywvvvuHGqqGGtDFEDDFECEEzBCFEArvFyQRSQGMEFDCCFFuCyJvQQLBFCLMxywvutsrqqGGGaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaGGJFFFOFFBFpVBAwqJtzByywtrqGqqqqqAxAVVUUwJIHsuuwCEzrxCzyyvJIstFVFtJIGqqIyCBAxyBCzADEBtwFFFBzKJHuzzxyFFFEyvwHwuHxPOMttsrrqqqqqGGaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaGFVIHGHIAFzHyFutvwAzyzvMPPIwCAOzvqGtByMtvwSURPOMvtsrrqqqGxFFFDFFFBRNIOPTPFFFpVVusGGqBVVFyyCCvuzzsGtwxKSSMCzxwFEEFvsrFFFFCxtqvwuqqGAFFFArtvsIHGKIwrqzCAytqqqqGGaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaa","stretch":0.9338834355828222,"n":7,"spoken":163,"flip":true},{"title":"One More Place at the Table","topic":"The rescue","question":"What should a first local test measure?","correct":"Time, memory and quality","other":"Only the fastest reply","why":"Start with a small model and a fixed prompt. Check the answer as well as the resources used.","lines":[{"id":"Sol","mood":"think","text":"Careful with the corner. There is a second line under the salt. Can you remember what you wrote?","clue":"","t":5,"end":10.348},{"id":"Pip","mood":"sad","text":"To the last ferry, the one that waits until every little light along the harbor has answered.","clue":"","t":11.916,"end":18.5},{"id":"Rin","mood":"think","text":"The directory has two ferries. One retired years ago. Sol, check the route and deadline.","clue":"","t":20.068,"end":27.189},{"id":"Sol","mood":"joy","text":"My sister leaves from pier seven at midnight. Route now. Rin, pull that brass lever!","clue":"Pier 7 / Active route","t":28.757,"end":36.46},{"id":"Luma","mood":"fear","text":"The tide shutter is closing. There is room underneath for one small envelope and absolutely no pilots.","clue":"","t":39.061,"end":47.379},{"id":"Pip","mood":"angry","text":"Then give it here. I have spent my whole life being the right height for something.","clue":"","t":48.947,"end":54.298},{"id":"Sol","mood":"fear","text":"I have your scarf. Reach a little farther. Now let go before the rollers take your fingers!","clue":"","t":55.866,"end":62.27},{"id":"Pip","mood":"shock","text":"It went through! Wait, are those three lights coming toward us or am I seeing stars?","clue":"","t":63.838,"end":69.86},{"id":"Luma","mood":"joy","text":"All thirty urgent deliveries confirmed. That last signal came from the night ferry. Your letter arrived.","clue":"30 of 30 confirmed","t":71.428,"end":79.028},{"id":"Rin","mood":"joy","text":"Somebody on deck is unfolding a chair. Pip, what exactly was inside that envelope?","clue":"","t":81.63,"end":87.957},{"id":"Pip","mood":"sad","text":"I invited her crew for breakfast after work. Nobody ever comes up to my lighthouse for waffles.","clue":"","t":89.525,"end":96.028},{"id":"Pip","mood":"sad","text":"I thought if I asked and she said no, the empty chair would feel twice as empty.","clue":"","t":97.596,"end":103.591},{"id":"Sol","mood":"joy","text":"Look again. She brought four chairs and a basket. Even the octopus brought his new waffle recipe.","clue":"","t":105.159,"end":111.727},{"id":"Luma","mood":"joy","text":"I have counted four chairs for five guests. Fortunately I have spent my entire life hovering.","clue":"","t":113.295,"end":120.004},{"id":"Rin","mood":"think","text":"Before breakfast, one last favor. The next keeper needs a way to test this sorter safely.","clue":"","t":121.572,"end":128.244},{"id":"Pip","mood":"think","text":"Crew, should they record only the fastest reply, or measure time, memory and answer quality together?","clue":"QUIZ","t":130.845,"end":137.581},{"id":"Sol","mood":"neutral","text":"All three. Start in an isolated lab with a small licensed model and a made up label.","clue":"Viewer mission / Lab only","t":146.149,"end":152.49},{"id":"Luma","mood":"think","text":"Run the same prompt ten times. Record model name, context length, peak memory and each response time.","clue":"10 runs / One prompt","t":154.058,"end":162.018},{"id":"Rin","mood":"neutral","text":"Mark the cold start separately. Check every answer against the right route before adding more simultaneous requests.","clue":"Cold and warm / Accuracy","t":163.586,"end":172.207},{"id":"Pip","mood":"joy","text":"Ollama helped us try one label. V L L M kept the chairs moving when everybody arrived together.","clue":"Test first / Then scale","t":173.775,"end":181.945},{"id":"Sol","mood":"joy","text":"A lamp keeper saved the last delivery. Wait, an extra sealed envelope in that basket?","clue":"","t":184.547,"end":190.866},{"id":"Pip","mood":"shock","text":"That is no breakfast invitation. There is a little metal tool pressed against the paper.","clue":"","t":192.434,"end":197.778},{"id":"Luma","mood":"fear","text":"The seal reads Model Context Protocol. Something inside is asking permission to connect to the harbor tools.","clue":"MCP / Access requested","t":199.346,"end":207.371},{"id":"Rin","mood":"think","text":"Nobody open it yet. If all thirty letters arrived, who slipped us number thirty one?","clue":"","t":208.939,"end":215.199}],"speed":0.93,"talk":144.854,"sha":"745cb65956d96a1d751fa62fb83f06d5f0cfb71a5e46df42348fcebb344aea3a","lips":"aaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaGqGHsCFDvqCFDvCFyqzxGrwFFFCwwusrqqqqqqzECBxIvAxJKyFCqyCzxvAFVFECytvBFEyFwFyJIDFEAxsqqGGGGGGGqGCFEEEFFEEFEBxFFzwFBttyBzzFFFAtqqaGqqGGaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaGGLFFvFFDzFVVVVSwPOHIGGGFVVVVEzutsqqqqqqqqqqqquFFusBVVBxywCRRuGqtCFCyvrqNKGGyxvKKzFDAsHRUntuFEywCFrAEAxEVVCvGAAuyEVVAxwDAHPVVVBvDEDvHyREOLIxyOOOyvJMKtuttrqHHGqqGGaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaGGvFtLFFzCFFxqqIKHyACBwyuuAwOGGPJuFEuHHvFFFFEDCAzywtLMKIGGGGGGGrvxFFFEDEFyGLIICpFFDFEwrrsvEFFAOyAHzCAzywurqqqGGILOLFFFFFCBzwrGNMFFHHGzFBwBFFFzqOsuvzAvwFFzHvyCEDBBAzzyxwtrqqqGGaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaqqwFFvLJFFzJGHEFADFFFEKHGxFDtHwFFFALJIFFEtxDDDyrsyFFFtADxtqqqGqGGqqsxFEAuqGqqqqqqqqqqqqqqqqqqGqqqqvACDCBzACBAyyxwxzFFVVVyutrqqqqqqqstAFFFFEDBxsqGGGGGGGGGGqrEFFAFAqqEFVVAvLKvFFFxxDEytrqqGqGaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaGqsFvMDFFFFFyJLOMMLyFpxJzAxyvKJGIsAEDxIJttsrqqqqqqqqtFFFDzFFLtvtwBFFFFFDBBBAxwtqqGqGFECByCFBAAABvIHrGGrDFzvEFFEABzMNKrzEFFFFFAvasABBBxvFFAFFFFvqtvqwzzwsGKSSBsqJLLwFCyFFyqruAEABEFBvqHtxTSxsuurGIJKLKHGGGGGaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaGqryFFFFwwwusAFEuFyHHGwzCCzvtrGqGVVVVEuxAAsMSRNGyFBzvHIGvzVTAwIsFFFFxwBVUSysGGqqvAzyAzwvtBwqxVVVExHHHgTVVBvGGGxwKLMwAyutqGvvsqqqqqqGaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaGqRVVDCCytqqaGGGGGGGaHsBFFFxuBEDCytKIGHvCFFAvtrGGGGqqqqruFFzGJuxyCEFFCDCvqtFFFFDvADxrGGGaGqqtxBCnFDCFFsquFFFxwAsGGxEFFBBwBFFDFFDBJGHyFxqGAEtrDCzwtxAzwIHGGGGGaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaGEuJGEFVpBHHGHGtBFFFFFvrqqtCFCysqHIHGGqqqqqqGSVVFwFFFEByKKGGGtABBwvwoVVDuIQGHtCkwxutsIGvyvAEAFpMQOxACBxBTRzxIMQNxAxvtvwwutsLPMICoTUSQNMsrGKJLHGGGqGGaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaGqCFFFFuGvFFFzKwFFzBFFFFJwCzvJvrHvyxvCFCsvBAAzxLLHGwCywtrGszCBzvsrsrHGqqqqsBUusuySTQtJIJJxFEtsvwAvqqIvAByxxwvurHwxuvyzyyBBAyqHGGGGGuyQOtsssrqqqqqqqzFFFFFFDFFFyFFFFBvxFVVSROutHHHHGHGqqqGGaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaGMPMFFBBwFFyBBzwrvyzzyrqGzFFDvqHGGrAyQKqsBEBBwHIIuFFFvADABrKMLyFDBAyzzwtqqqqHrwFFDqqHqqqqqquDFCFuvJIFFFFyqtEFEADwuCFDBKLIAFFEFEwsEFsqqAEEFBvDEEEDBwqqrqqqqGaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaGNVVDFFCAsVVVzHuHGGvxvGHHHvBCAsGuAvsrEVQHGGACNOGBTSPHGGwAttzFEwtGGqGGqqxCVVVFwVVVBFEAsQVVxzzrHGwjvuJMBtGaIuxyTUlxxAVVDwHsPOONvIMKGGtzyusxDVVSHGrxusqGIJKJIGGGqGGaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaGTVBsHFVVVFAtqQVUSRitHRUSRPPhJONIGwyvKLyFAQRPFFzrrxyFpFVVmzwrqqqqqqqqqqqqvAABvrRVCwrIzyuqJLLCFFFFFFFzszwGGGwyCCAuqJGGwVVVAuIKIyyOLGGLSRywqIvtrqqqGGaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaGqqsxEFyqrAvtuBAyvsrqrqqqqGGKLBBvuFFFCsqGGGtEFFwqHJHBFFFFDKJuyCCuAFFEzuKHGuvrqqGGqqqqAFFFFBDFFwKVVBrqHuvrzEvJGqrsFFFEuGszCztAFFFxyEFFuGuCEDvsvFFDvJIqqHsDAwtqqqqGaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaqrLSSmEBrHGKJxFVFzHvzrHHvEFFuGKMBUTTRytKJHHvCvHHynVVUEvrqqtCVUuKLLKJJIGGqGGHCFFDIMuBEDusxFFFuqJVFFFEMMMIGCFFDCwJrvwTDCCBDtGKJzpVFFEDDEBAFFEBtHHGHsFFBIvwxvtrrrqqqqaGaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaGqvFCIIHFFFFsqyFFFArHHHDEwMQKGHGGqqwEFFEEDEFFFFzLRNIIHHDFFFBsvAyxvsqqqqqqEEEFFFuJOOKJJHIwFyqACABABFEDDurMIwCxvFFDBxqKJqJIwFFvNKGHyyNQQNBFFCIBzPQLvDEBuGGGxAzxurqqqGGaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaGHHAFFFBAzwLMCvsFFFxCsHIHFFFFwUFFDABDAtzqGvVTAAzKNIHyvJJHGtxwqGGFVVVUSAAvFFAyyAAyJCCqJHvTUUSRzxxxCBzyzABzywsGHyAyvrJSSRAytMJBDxqHGmVVUBDzHIvyxwtIJzsGzFUUnvyzxtGqqqGGaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaGqFFFCwrqqqGGGvAEFFBwtsrqqqqqGHIHGCFFFEtGqqzFFFCyQSkzuJHswDFDFEvvyCDBAAyvsqGGGGGqqqxwwFzJHqwFFFFFCzFEBuJHwCExHGGqqqwBEVVVyDEAtqtyCDEFFFxFBuqqtwDDCzsusqqqqGGaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaGqtDFFEFELLLwzyxuutqqHuEVCurIJGIyDzxrJIwhOLssrHIIIHGGGqqqqrzFFsKEFFFFvyuyBFFFFtwyzxsruzBBzwwwwrJuDFFAAtJAFFtKLIGGtEFEAxqIJIHGGqGqaqGAFwGduvyADFFDBFFFFFEwqryAEDrKJvCzLIGDFFFFALKGJCETOMLrrrqqqqqqGaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaqqvzFFFDqHqrtGHGsCEECBAvqKLMHJCCABxrGKNMJvDCqGryAysqsvwwvutqqqqGHIzFFBqIGqqGBFBtrBFFDqqvDFFFCKLIFFFFsAFDAxJHGAFzuCFEDuHGrwFFFvqqsDCrGGHFFFFsqAEFByFEEEFFFFFBLMLzFFFFDrHIHHyFFFFFFFBLLHrFzqKqvFEzwtIKJHGGGIJIGGGGGGaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaGJVFFFzwCVVVVzyBAusDVVFHGGEpALLHIICVVVVCuvCSyvuvzCAyswzysrrtAyyAxrHNTUVFCyrGsySUUTBBxrqGxzPNuurHwVRHGGwtILJCDBBCBAzKKvxzEDExtBAxwvrqqGqqqqqqqvCEAVVVtzFCstVVUzzzwsqIBBtuEpTTTTvGGHIGJvsqHCpVVBywusGGqqGGaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaquADDFFFFCzrGHyExqzDtKIFFFEDBvvytrtuFCFFFFFBKHGGvAEFFFvvzyyvrqqqqqqqsuwFFEyvqqqqqqqqqvDDACzrKHGHADtIIxDEFFFCstvzFDwACAFFFwqqqGwCEFFEuqxFFCEBKIGGyFArGGqqqGGaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaGApVBCDzKJwBDAysqzlStGGswwJMJGrvvvsvuGHuwwwsJKttrqqqqBFFFFBOFFAFFDEyzEVDtFCwqqJuFFFEuqHuFVRyJPRHIGGGtAwsFFDzuSUHGswqIDFFCrqxztraaaGGaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaqqtAOMNyFFFFFAsyBCDDuJLswzFpVFzEFDvqIKwEFFzyrIuySuHJIGHGquFFFuFxHIAFEFBwtrqqqqqHKFFFuHEFFFEDCBwLKJBETSSSkztwvIrIQVUyJJIGGwxwwrqxEAADFxKKwwvvvrHtyvIyDyzCzsqHGqIuBCszAsHtFFFuwEFvqJuyxwvttsIJJHGqGqGGaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaGquACFFFtDCxBDFErrDxyzsIJHtxDAzvsqqGKHGGqqGqzzHHGqFFFFArGHFFDAFFEFFwFCONCvtCFFVVFAzzyurqGHGqqqGGGGGGGGGGBFyRLxBFsJDFNOHBBFFFEyFBGGGwFFFyFDyxAAyxvutsrqqqGGaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaa","stretch":0.8886748466257669,"n":8,"spoken":163,"flip":false}];window.M03={chapters,draw:(ctx,t)=>mods["./action.cjs"].draw(ctx,t,chapters)};})();