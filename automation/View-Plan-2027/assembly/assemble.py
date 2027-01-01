"""Join chapters locally. Output always needs a separate review and intake."""
from pathlib import Path
import argparse, csv, hashlib, json, math, os, re, shutil, subprocess as sp, sys, tempfile
from fractions import Fraction


def need(test, message):
    if not test:
        raise ValueError(message)


def sha(path):
    h = hashlib.sha256()
    with path.open('rb') as f:
        for block in iter(lambda: f.read(1048576), b''):
            h.update(block)
    return h.hexdigest()


def run(*cmd):
    result = sp.run(cmd, stdin=sp.DEVNULL, capture_output=True, timeout=21600)
    need(not result.returncode and not result.stderr.strip(), cmd[0]+' check failed. '+result.stderr.decode(errors='replace')[-250:])
    return result.stdout


def probe(path):
    src = ['-protocol_whitelist','file','-f','mov','-i',str(path)]
    streams = json.loads(run('ffprobe','-v','error',*src,'-show_streams','-show_data_hash','sha256','-of','json'))['streams']
    need(len(streams)==2, 'Expected one picture and one audio stream')
    v,a = streams
    need(v['codec_name']=='h264' and a['codec_name']=='aac' and v['pix_fmt']=='yuv420p'
         and v['width']>=1280 and v['width']*9==v['height']*16 and v.get('sample_aspect_ratio')=='1:1'
         and not any(x.get('rotation',0) for x in v.get('side_data_list',[])), 'Check H.264 and image dimensions')
    need(a['channels']==2 and a['sample_rate']=='48000' and a.get('tags',{}).get('language')=='eng',
         'Use stereo English AAC tagged eng at 48000 Hz')
    need(all(abs(float(s['start_time']))<.002 for s in streams),'Chapters must start at zero')
    t = Fraction(v['duration_ts'])*Fraction(v['time_base'])
    need(t>=1 and abs(float(a['duration'])-float(t))<=.002,'Trim audio and picture to the same duration')
    need(Fraction(v['avg_frame_rate'])==Fraction(v['r_frame_rate']) and 
         int(v['nb_frames'])==t*Fraction(v['r_frame_rate']),'Use a constant frame rate')
    settings = [v[k] for k in ('width','height','r_frame_rate','time_base','extradata_hash')]
    # Decode both streams in one low-thread process. A level check still needs human review.
    peak = run('ffmpeg','-nostdin','-v','error','-xerror','-threads','1','-filter_threads','1',
               '-err_detect','explode',*src,'-map','0:v','-map','0:a','-af',
               'astats=metadata=1:reset=0:measure_perchannel=none:measure_overall=Peak_level,ametadata=mode=print:key=lavfi.astats.Overall.Peak_level:file=-',
               '-f','null','-')
    levels=re.findall(rb'Peak_level=([^\r\n]+)',peak)
    need(levels and -45<float(levels[-1])<3,'Check audio level')
    return t, settings, int(v['nb_frames'])


def assemble(sheet, out):
    need(not out.exists() and not out.is_symlink() and out.parent.is_dir(), 'Use a fresh output directory')
    with sheet.open(encoding='utf-8-sig',newline='') as f:
        rows=list(csv.reader(f))
    need(2<=len(rows)<=20, 'Use 2 to 20 rows with no header')
    total,frames = Fraction(0),0
    sources=[]; entries=[]; notes=[]; hashes=set(); titles=set()
    cmd=['ffmpeg','-nostdin','-n','-v','error','-xerror','-filter_complex_threads','1']
    opts=[]; filters=[]; base=None
    for i,(name,title) in enumerate(rows,1):
        need(re.fullmatch('[a-zA-Z0-9_-]+[.]mp4',name) and title.isprintable() and title.strip()==title
             and 1<=len(title)<=85 and title.casefold() not in titles,'Check file name or duplicate chapter title')
        titles.add(title.casefold())
        path=sheet.parent/name
        need(path.is_file() and not path.is_symlink(),'Use a local regular file')
        h=sha(path)
        need(h not in hashes,'Repeated chapter bytes')
        hashes.add(h)
        duration, settings, n=probe(path)
        if base is None:base=settings
        need(settings==base,'Encoder configuration differs')
        notes.append(f'{int(total)//3600:02}:{int(total)//60%60:02}:{int(total)%60:02} {title}')
        entries.append(f'file {name}\nduration {float(duration):.9f}\n')
        sources.append(dict(file=name,title=title,sha256=h,start=round(float(total),6),seconds=round(float(duration),6)))
        frames+=n;total+=duration
        opts.extend(['-threads','1','-protocol_whitelist','file','-f','mov','-i',str(path)])
        filters.append(f'[{i}:a]atrim=end_sample={round(duration*48000)},asetpts=PTS-STARTPTS[a{i}]')
    need(total<=43200,'Split long projects into independent lessons')
    filters.append(''.join(f'[a{i}]' for i in range(1,len(rows)+1))+f'concat=n={len(rows)}:v=0:a=1[a]')
    size=sum((sheet.parent/x['file']).stat().st_size for x in sources)
    need(shutil.disk_usage(out.parent).free > 10**10+size*2.2+float(total)*50000,'Insufficient space including 10 GB reserve')
    with tempfile.TemporaryDirectory(dir=out.parent) as tmp:
        stage=Path(tmp)/'staged'
        stage.mkdir()
        target=stage/'en.mp4'
        with tempfile.NamedTemporaryFile(mode='w',encoding='ascii',dir=sheet.parent,delete=False) as f:
            f.writelines(entries)
        try:
            run(*cmd,'-copyts','-protocol_whitelist','file','-f','concat','-safe','1','-auto_convert','0','-i',f.name,*opts,
                '-filter_complex',';'.join(filters),'-map','0:v:0','-map','[a]','-c:v','copy',
                '-c:a','aac','-b:a','192k','-metadata:s:a:0','language=eng','-map_metadata','-1',
                '-map_chapters','-1','-movflags','+faststart',str(target))
        finally:
            Path(f.name).unlink()
        t,enc,n=probe(target)
        need(t==total and n==frames and enc[:3]==base[:3],'Check duration, frame count and format')
        need(all(sha(sheet.parent/x['file'])==x['sha256'] for x in sources),'An input changed')
        report=dict(status='assembly only',seconds=round(float(t),6),frames=n,sha256=sha(target),chapters=sources)
        (stage/'assembly.json').write_text(json.dumps(report,indent=2),encoding='utf-8')
        (stage/'chapters.txt').write_text('\n'.join(notes)+'\n',encoding='utf-8')
        out.mkdir()
        for name in ['assembly.json','chapters.txt','en.mp4']:
            with (stage/name).open('rb') as src,(out/name).open('xb') as dest:
                shutil.copyfileobj(src,dest)
        need(sha(out/'en.mp4')==report['sha256'],'Output hash mismatch')
    return report


if __name__=='__main__':
    a=argparse.ArgumentParser(description=__doc__)
    a.add_argument('sheet',type=Path)
    a.add_argument('output',type=Path)
    args=a.parse_args()
    try:
        report=assemble(args.sheet,args.output)
        print(report['seconds'],'seconds. Review the joins and run intake separately.')
    except (ValueError,TypeError,KeyError,OSError,sp.SubprocessError,csv.Error,ArithmeticError) as e:
        sys.exit('HOLD '+str(e))
