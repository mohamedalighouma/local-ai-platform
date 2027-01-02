'use strict';
const fs = require('node:fs');
const path = require('node:path');
const studio = require('node:module').createRequire(path.resolve('package.json'));
const {createCanvas} = studio('@napi-rs/canvas');
// Stage only the visual engine. Never create or replace production speech data.
const stage = path.join(path.dirname(process.argv[2]),'pilot');
for (const folder of ['audio','work']) {
  fs.mkdirSync(path.join(stage,folder),{recursive:true});
  fs.writeFileSync(path.join(stage,folder,folder==='audio'?'cues.json':'lips.json'),'[]');
}
for (const file of ['director.cjs','cast.cjs','sets.cjs','props.cjs','shots.txt']) {
  fs.copyFileSync(file,path.join(stage,file));
}
process.chdir(stage);
const {frame} = require(path.join(stage,'director.cjs'));
const canvas = createCanvas(1920,1080);
const ctx = canvas.getContext('2d');
for (let i=0; i<Number(process.argv[3]); i++) {
  frame(ctx,2*i);
  fs.writeFileSync(path.join(process.argv[2],String(i).padStart(4,'0')+'.jpg'),canvas.toBuffer('image/jpeg',94));
}
