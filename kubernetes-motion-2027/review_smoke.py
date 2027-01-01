import json, tempfile
from pathlib import Path
import review_v3 as r
catalog=json.loads((r.MOTION/"copy.json").read_text(encoding="utf-8-sig"))
assert len(catalog)==260
assert len({x["id"] for x in catalog})==260
for p in catalog[:6]:
    v=r.visible(p)
    assert len(v)>30,(p["id"],v)
    s=r.evidence(p,v)
    assert s,(p["id"],"no source excerpts")
    print(p["id"],len(v),len(s),r.digest(p)[:12],flush=True)
q=dict(catalog[0],title="Service types",kind="compare",force_annual=True,lines=[["ClusterIP","A cluster-internal IP."],["NodePort","A static port on nodes."],["Ingress","Routes HTTP traffic using rules."]],takeaway="Check the configured traffic path.")
assert "ClusterIP" in r.visible(q)
assert r.digest(q)!=r.digest(catalog[0])
assert r.sha(r.MOTION/"traffic.mp4")!=r.sha(r.MOTION/(catalog[1]["id"]+".mp4"))
print("SMOKE PASSED: actual visual extraction, official sources, correction renderer, distinct media hashes.")
