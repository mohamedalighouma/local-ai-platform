from motion import *
import json
out=Path('output')
p=out/'chapters/01-1798478972339362618.part.mp4'
target=p.with_name('01.mp4')
assert not target.exists() and not target.with_suffix('.json').exists()
assert [render.sha(file) for file in ['animate.py','render.py','mix/sound.json']]==["9ae885768b29ae64e52bfa92cd24c624bee14441621c6f5f2ac8e5ffa8bc9ea9","ea0a3fdb9dc95644c309b186b8701fb90527a7018d540ef550f786d5a42185bd","e220b3694defc217cf5b65486c13c5693b87eb80df926dde51517b0b441ba3ae"]
cfg='course.json';dst=Path('mix')
c,s,times,ranges,key=render.load(cfg,dst)
assert p.stat().st_size==8016512 and packets(p)['streams'][0]['nb_frames']==round(times[ranges[0][1]-1]['end']*render.FPS)==2454
subprocess.run(['ffmpeg','-nostdin','-v','error','-xerror','-threads','2','-i',p,'-f','null','-'],check=True)
shutil.copyfile(p,target)
assert render.sha(p)==render.sha(target)
with target.with_suffix('.json').open('x') as f:json.dump(dict(version=key,frames=2454,sha256=render.sha(p)),f)
print('RECOVERED after full decode',flush=True)
draw(cfg,dst,out)
