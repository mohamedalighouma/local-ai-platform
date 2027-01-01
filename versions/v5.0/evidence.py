"""Record actual command output. All fault injection runs against a disposable lab."""
import sys, tempfile, subprocess, json, shutil, hashlib, re
from pathlib import Path
src=Path(__file__).resolve().parent
def sha(f):return hashlib.sha256(Path(f).read_bytes()).hexdigest()
def collect():
    sys.path.insert(0,str(src/'lab'));import gate
    root=src/'lab'
    out={}
    def invoke(base,args,code):
        p=subprocess.run([sys.executable,'-B',*args],cwd=base,capture_output=True,encoding='utf8')
        assert p.returncode==code,(args,p.stderr)
        return p.stdout.strip(),p.stderr.strip()
    for c in gate.CASES:
        frame,tag=gate.scenario(json.loads(gate.FIXTURE.read_bytes()),c)
        why,checked=gate.evaluate(c)
        assert (why=='ok')==(c=='late')
        code=0 if c=='late' else 1
        lang={}
        for l in ['en','fr']:
            text,err=invoke(root,['gate.py',c]+([] if l=='en' else ['--lang','fr']),code)
            assert text.split(' | ')[2]==gate.MESSAGES[why][l=='fr'] and not err
            lang[l]=text
        out[c]=dict(cmd='python -B gate.py '+c,frame=frame,code=code,reason=why,**lang)
    with tempfile.TemporaryDirectory() as b:
        for f in ['gate.py','replay.json']:shutil.copyfile(root/f,Path(b)/f)
        j=json.loads((root/'replay.json').read_text())
        j['late']['canary']['response']['body']['currency']='USD'
        (Path(b)/'replay.json').write_text(json.dumps(j))
        tr={k:invoke(b,['gate.py','late','--lang',k],1)[0] for k in ('en','fr')}
        assert 'Checkout response failed' in tr['en']
        out['currency']=dict(cmd='python -B gate.py late',frame=j['late'],code=1,reason='checkout',**tr)
    _,err=invoke(root,['-m','unittest','-v'],0)
    assert 'Ran 4 tests' in err and err.endswith('OK') and err.count('... ok')==4
    out['tests']=dict(cmd='python -B -m unittest -v',code=0,groups=re.findall(r'^(test_\w+) ',err,re.M),raw=re.sub('in [0-9.]+s','in [elapsed]',err))
    assert len(out['tests']['groups'])==4
    out['hashes']={f.name:sha(f) for f in root.iterdir() if f.is_file()}
    return out
if __name__=='__main__':print(json.dumps(collect(),ensure_ascii=False,indent=2))
