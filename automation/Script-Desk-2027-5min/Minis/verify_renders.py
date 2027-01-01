"""Audit vertical or landscape masters after rendering. Requires Python 3 and FFprobe."""
import argparse,csv,json,shutil,subprocess
from pathlib import Path
from fractions import Fraction
def inspect(path):
    if not path.exists():return 'MISSING','','',''
    try:
        meta=json.loads(subprocess.check_output(['ffprobe','-v','error','-select_streams','v:0','-show_entries','stream=duration,nb_frames,avg_frame_rate:format=duration','-of','json',str(path)],text=True))
        first=meta['streams'][0]
        fps=Fraction(first['avg_frame_rate'])
        length=float(first['duration'])
        total=float(meta['format']['duration'])
        frames=int(first['nb_frames'])
        ok=abs(length-300)<.00051 and fps==30 and frames==9000 and abs(total-300)<1/30
        return ('PASS' if ok else 'CHECK'),total,str(fps),frames
    except (OSError,ValueError,KeyError,IndexError,ZeroDivisionError,subprocess.CalledProcessError):
        return 'CHECK','','',''
def main():
    parser=argparse.ArgumentParser(description='Read-only media check for M0001-EN.mp4 through M1000-FR.mp4 in one folder.')
    parser.add_argument('folder',type=Path)
    parser.add_argument('--lang',choices=['EN','FR','BOTH'],default='BOTH')
    parser.add_argument('--report',type=Path,default=Path('render-audit.csv'))
    cfg=parser.parse_args()
    if not cfg.folder.is_dir():parser.error('Provide the folder of exported masters.')
    if not shutil.which('ffprobe'):parser.error('FFprobe is required on PATH.')
    if cfg.report.exists():parser.error('Report already exists. Choose a new --report name.')
    counts={}
    with cfg.report.open('x',encoding='utf-8-sig',newline='') as f:
        out=csv.writer(f)
        out.writerow(['filename','result','duration_s','fps','video_frames'])
        for n in range(1,1001):
            for lang in (['EN','FR'] if cfg.lang=='BOTH' else [cfg.lang]):
                name=f'M{n:04}-{lang}.mp4'
                record=inspect(cfg.folder/name)
                out.writerow([name,*record])
                counts[record[0]]=counts.get(record[0],0)+1
    print(counts)
    raise SystemExit(0 if set(counts)=={'PASS'} else 1)
if __name__=='__main__':main()
