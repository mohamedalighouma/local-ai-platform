"""One real, fixed Ollama practice label. Used inside the isolated Windows lab."""
import http.client,json,time,statistics
from benchmark import payload,request,PROMPT
import sys
structured='--structured' in sys.argv
def get(endpoint):
    with_conn = http.client.HTTPConnection("127.0.0.1",11434,timeout=3)
    try:
        with_conn.request("GET",endpoint)
        resp=with_conn.getresponse()
        assert resp.status==200
        return json.loads(resp.read(65536))
    finally: with_conn.close()
model="qwen3:4b"
version=get("/api/version")["version"]
item=next(f for f in get("/api/tags")["models"] if f["name"]==model)
assert not get("/api/ps")["models"],"Use a fresh dedicated test server"
body=json.loads(payload('ollama',model,2048))
body.update(think=False,keep_alive='2m')
body["options"]["num_thread"]=2
if structured:
    body["format"]={"type":"string","enum":["ROUTE NOW","HOLD"]}
body=json.dumps(body).encode()
rows=[]
for i in range(10):
    obs=request('ollama',body,structured=structured)
    rows.append(obs)
    info=get("/api/ps")["models"]
    assert len(info)==1 and info[0]["digest"]==item["digest"]
print(json.dumps(dict(structured=structured,server=version,model=model,revision=item["digest"],quantization=item["details"]["quantization_level"],context=info[0].get("context_length"),cpu_threads=2,context_requested=2048,output_cap=16,prompt=PROMPT,bytes_vram=info[0].get("size_vram"),rows=rows)))
