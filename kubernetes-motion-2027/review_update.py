"""Re-render selected episodes from the current catalog and update local index."""
from pathlib import Path
import sys, json,subprocess
from concurrent.futures import ProcessPoolExecutor
ROOT=Path(__file__).parent.resolve()
sys.path.insert(0,str(ROOT/'studio'))
from render import movie
if __name__=='__main__':
    items=json.loads((ROOT/'motion'/'copy.json').read_text(encoding='utf-8'))
    ids=sorted({int(a) for a in sys.argv[1:]})
    if not ids or not all(1<=n<=260 for n in ids):
        raise SystemExit('Pass episode numbers between 1 and 260.')
    with ProcessPoolExecutor(max_workers=4) as pool:
        for report in pool.map(movie,[(items[n-1],ROOT/'motion') for n in ids]):print(report,flush=True)
    subprocess.run([sys.executable,'build_gallery.py'],check=True,cwd=ROOT)
    subprocess.run([sys.executable,'app.py','preview'],check=True,cwd=ROOT)
