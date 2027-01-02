'use strict';
// Recheck an exported file against the pinned source audio without a network call.
const fs = require('node:fs');
const path = require('node:path');
const crypto = require('node:crypto');
const {execFileSync} = require('node:child_process');
const assert = require('node:assert/strict');
const [version,file] = process.argv.slice(2);
const asset = require('./assets.json')[version];
assert(asset && version !== 'opening' && file, 'Usage: node production/validate.cjs VERSION PATH_TO_MP4');
const track = path.join(__dirname,'..','.cache','episode',asset.file);
assert.equal(crypto.createHash('sha256').update(fs.readFileSync(track)).digest('hex'),asset.sha256);
const info = JSON.parse(execFileSync('ffprobe',['-v','error','-show_streams','-of','json',file]));
const video = info.streams.filter(s=>s.codec_type==='video');
assert.equal(video.length,1);
assert.deepEqual([video[0].codec_name,video[0].width,video[0].height,Number(video[0].duration)],['h264',1920,1080,1800]);
const langs = version==='v6.0' ? ['eng'] : version==='v6.0-ar' ? ['ara'] : ['eng','fra'];
for(const type of ['audio','subtitle']) {
  const streams = info.streams.filter(s=>s.codec_type===type);
  assert.deepEqual(streams.map(s=>s.tags.language),langs);
  for(const s of streams) {
    assert.equal(s.codec_name,type==='audio'?'aac':'mov_text');
    if(type==='audio') assert(Math.abs(Number(s.duration)-1800)<0.05);
    else assert(Number(s.nb_frames)>10 && Number(s.duration)>1700);
  }
}
function ff(args) {
  return execFileSync('ffmpeg',['-v','error','-xerror','-nostdin',...args],{maxBuffer:8*1024*1024});
}
for(const stream of ['0:a','0:s']) {
  const hashes = name=>ff(['-i',name,'-map',stream,'-c','copy','-f','streamhash','-hash','sha256','-'])
    .toString().split(/\r?\n/).filter(s=>/^\d+,/.test(s));
  const reference = hashes(track);
  assert.equal(reference.length,langs.length);
  assert.deepEqual(hashes(file),reference);
}
for(const t of ['0','900','1799']) {
  const sample=ff(['-ss',t,'-threads','2','-i',file,'-map','0:v:0','-frames:v','1','-vf','scale=320:180',
    '-pix_fmt','rgb24','-f','rawvideo','-']);
  assert.equal(sample.length,320*180*3);
}
ff(['-threads','2','-i',file,'-map','0:a','-f','null','-']);
console.log('PASS',version,video[0].nb_frames,'frames indexed, 3 positions decoded, complete audio decoded, matching audio and subtitle packets');
