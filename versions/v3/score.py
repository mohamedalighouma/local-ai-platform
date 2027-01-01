"""V3 production stages. Uses only local voices. Does not publish."""
from pathlib import Path
import json,sys,subprocess
def step(*args):subprocess.run([sys.executable,'-u','-B',*args],check=True)
if __name__=='__main__':
    config=sys.argv[1]
    lesson=json.loads(Path(config).read_text(encoding="utf-8-sig"))
    assert not Path(sys.argv[2]).exists(),'Choose a new folder'
    step('check.py',lesson['story'],*sys.argv[3:])
    step('voice.py',lesson['story'])
    step('align.py',config,sys.argv[2])
