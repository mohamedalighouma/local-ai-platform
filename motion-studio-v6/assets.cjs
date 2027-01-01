'use strict';
const fs=require('node:fs'),{createCanvas}=require('@napi-rs/canvas'),{drawSet}=require('./sets.cjs'),{drawActor}=require('./cast.cjs'),{kit}=require('./props.cjs');
const dir='assets/';fs.mkdirSync(dir,{recursive:true});
function render(w,h,name,fn,fmt='png'){
 const cv=createCanvas(w,h),c=cv.getContext('2d');c.lineCap='round';c.lineJoin='round';fn(c,kit(c));
 fs.writeFileSync(dir+name+'.'+fmt,cv.toBuffer(fmt==='png'?'image/png':'image/jpeg',96));
}
for(let [id,pose,mood] of [['Rin','point','think'],['Sol','shrug','joy'],['Luma','idle','think'],['Pip','wave','joy']]){
 render(900,1060,id,(c,{at})=>at(412,['Rin','Sol'].includes(id)?348:530,1.94,0,()=>drawActor(c,id,2.1,{pose,mood})));
}
render(1500,900,'Kestrel',(c,{at,ship})=>at(880,454,1.94,-.11,()=>ship(1.38,.2)));
render(1280,790,'Ferry',(c,{at,ferry})=>at(657,445,2,0,()=>ferry(1.3,.28)));
for(let id of ['city','harbor','bridge','station','tunnel'])render(1920,1080,id,c=>drawSet(c,id,1.1,{power:id==='harbor'?1:.14}),'jpg');
render(1920,1080,'Company',(c,{at,ship,glow})=>{
 drawSet(c,'city',11,{drift:.37});glow(1078,785,760,'#38d3ff',.45);
 at(955,309,1.1,-.28,()=>ship(1.1,.4));
 function actor(id,x,y,scale,pose,mood,t){at(x,y,Math.abs(scale),0,()=>{if(scale<0)c.scale(-1,1);drawActor(c,id,t,{pose,mood})})}
 actor('Rin',450,497,2.28,'point','joy',1.8);
 actor('Sol',1457,594,-2.14,'hold','shock',1.1);
 actor('Luma',1519,216,-1.62,'reach','joy',.55);
 actor('Pip',956,796,-1.88,'wave','joy',2);
},'jpg');
