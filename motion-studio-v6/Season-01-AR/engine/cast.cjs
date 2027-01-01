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
