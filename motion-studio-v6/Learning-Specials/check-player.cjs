const fs=require('fs');
let page=fs.readFileSync('player.html','utf8');
let test=`<script>
window.addEventListener('load',()=>{
const v=document.querySelector('#intro'), m=document.querySelector('#mix');
const c=document.createElement('canvas');c.width=480;c.height=270;
const x=c.getContext('2d'); x.scale(.25,.25);
const states=new Set();
for (const t of [36,41,256,477,700,918,1200,1370,1600,1780]){M03.draw(x,t);states.add(c.toDataURL());}
function tag(){document.body.dataset.qacheck=[m.duration,v.duration,document.querySelectorAll('button.chapter').length,states.size].join('_');}
m.addEventListener('loadedmetadata',tag);v.addEventListener('loadedmetadata',tag);tag();
});
</script>`;
fs.writeFileSync('qa-player.html',page.replace('</body>',test+'</body>'));