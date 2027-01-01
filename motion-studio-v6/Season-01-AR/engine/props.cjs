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
  c.direction=/[\u0600-\u06ff]/.test(s)?'rtl':'ltr';c.font='900 '+size+'px '+(mono?'"Consolas", "DejaVu Sans Mono", monospace':'"Arial", "Tahoma", "DejaVu Sans", sans-serif');c.textAlign='center';c.textBaseline='middle';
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
