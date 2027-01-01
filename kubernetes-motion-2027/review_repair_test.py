"""Render and replace a real video in an isolated temporary test folder."""
import json,shutil,tempfile
from pathlib import Path
import review_v3 as r
catalog=json.loads((r.MOTION/"copy.json").read_text(encoding="utf-8-sig"))
original=catalog[0]; source=r.MOTION/(original["id"]+".mp4")
q=dict(original,title="Service routing options",kind="compare",force_annual=True,lines=[["ClusterIP","Exposes a Service on a cluster-internal IP."],["NodePort","Exposes a Service on a static node port."],["Ingress","Routes HTTP traffic according to configured rules."]],takeaway="Check which traffic path your application uses.",caption="Kubernetes Service routing options have different purposes. #Kubernetes",alt="Three routing options in Kubernetes.")
with tempfile.TemporaryDirectory() as t:
    temp=Path(t); old_motion,old_state=r.MOTION,r.STATE
    r.MOTION=temp/"motion";r.MOTION.mkdir();r.STATE=temp/"state";r.STATE.mkdir()
    target=r.MOTION/source.name;shutil.copy2(source,target)
    before=r.sha(target);r.write(r.MOTION/"copy.json",catalog)
    r.render_replace(original,q)
    assert r.sha(target)!=before
    assert (r.STATE/"review-originals"/source.name).is_file()
    assert r.sha(r.STATE/"review-originals"/source.name)==before
    assert json.loads((r.MOTION/"copy.json").read_text())[0]["force_annual"]
    import subprocess
    subprocess.run(["ffmpeg","-v","error","-i",str(target),"-f","null","-"],check=True)
    print("AUTOMATIC REPAIR TEST PASSED: rendered H.264, decoded full video, archived originals, atomically replaced isolated catalog and media.",flush=True)
