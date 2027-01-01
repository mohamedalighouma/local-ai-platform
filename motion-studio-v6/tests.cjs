'use strict';
const fs=require('node:fs'),assert=require('node:assert/strict'),{createCanvas}=require('@napi-rs/canvas');
const {drawActor}=require('./cast.cjs'),{drawSet}=require('./sets.cjs'),{shots,frame}=require('./director.cjs');
const c=createCanvas(1920,1080),g=c.getContext('2d');
const cast=['Rin','Sol','Pip','Luma'],pose=['idle','wave','point','reach','shrug','hold','run'],mood=['neutral','joy','fear','think','sad','shock','angry'];
let n=0;
for(let id of cast)for(let po of pose)for(let m of mood)for(let shape of ['round','wide','rest']){
 g.save();g.translate(400,270);drawActor(g,id,n/24,{pose:po,mood:m,shape,mouth:.75});
 assert.equal(g.getTransform().e,400);g.restore();n++
}
for(let s of shots){
 assert(s.end>s.t);for(let r of s.actors){assert(cast.includes(r.id));assert(pose.includes(r.pose));assert(mood.includes(r.mood))}
 assert(fs.existsSync('work/boards/'+String(s.i+1).padStart(2,'0')+'.jpg'));
}
for(let key of ['city','harbor','bridge','station','tunnel']){
 drawSet(g,key,1);const p=Buffer.from(c.data());drawSet(g,key,1.3);assert(!c.data().equals(p));drawSet(g,key,1);assert(c.data().equals(p));
}
for(let t of [0,4.2,21.5,72.7,99,176.1,229,246,260,295]){frame(g,Math.round(24*t));assert.equal(g.getTransform().a,1)}
console.log('PASS',n,'rig poses and variants, 5 sets,',shots.length,'shots, 10 sample times');
console.log(require('./quality.cjs').checkTimeline())
