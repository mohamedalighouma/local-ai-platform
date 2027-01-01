const fs=require('fs');
let src='(function(){let mods={"@napi-rs/canvas":{createCanvas(w,h){let c=document.createElement("canvas");c.width=w;c.height=h;return c}}};const require=n=>mods[n];\n';
for(let n of ['cast','sets','props','ocean','action'])src+='{let module={exports:{}};\n'+fs.readFileSync(n+'.cjs','utf8')+'\nmods["./'+n+'.cjs"]=module.exports;}\n';
const data=Array.from({length:8},(_,i)=>require('./frames/'+(i+1)+'.json'));
fs.writeFileSync('episode.js',src+'const chapters='+JSON.stringify(data)+';window.M03={chapters,draw:(ctx,t)=>mods["./action.cjs"].draw(ctx,t,chapters)};})();');
