from pathlib import Path
import base64,zipfile,hashlib,sys
D=Path(sys.argv[1])
with zipfile.ZipFile(D/'mix.zip','x',zipfile.ZIP_DEFLATED) as z:
    for f in D.iterdir():
        if f.suffix in ('.json','.srt','.opus','.txt'):z.write(f,f.name)
b=(D/'mix.zip').read_bytes()
with (D/'mix.b64').open('xb') as f:f.write(base64.encodebytes(b))
print('MIX',len(b),hashlib.sha256(b).hexdigest())
