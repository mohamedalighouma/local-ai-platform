"""Playlist-only organizer. Uses a separate user-approved OAuth token.
Does not modify the upload pipeline, visibility, metadata or existing playlists."""
import datetime,json,re,sqlite3,sys,time
import os
from pathlib import Path
sys.path.insert(0,'/work/youtube')
import yt_direct as youtube
youtube.TOKEN=Path('/ytsecrets/playlist-organizer-token.json')
youtube.SCOPES='https://www.googleapis.com/auth/youtube'
P={
'mini_en':os.environ['PLAYLIST_MINI_EN'],'mini_fr':os.environ['PLAYLIST_MINI_FR'],
'shorts':os.environ['PLAYLIST_SHORTS'],'motion':os.environ['PLAYLIST_MOTION'],
'episode_en':os.environ['PLAYLIST_EPISODE_EN'],'episode_fr':os.environ['PLAYLIST_EPISODE_FR'],
'weekly':os.environ['PLAYLIST_WEEKLY']}
N=Path('/night')
def log(*a):print(datetime.datetime.now(datetime.timezone.utc).isoformat(),*a,flush=True)
def pages(t,path,params):
    params=dict(params)
    while True:
        r=youtube.api(t,path,params)
        yield from r.get('items',[])
        if not r.get('nextPageToken'):break
        params['pageToken']=r['nextPageToken']
def assignment(k):
    if re.fullmatch(r'M\d+-EN',k):return 'mini_en'
    if re.fullmatch(r'M\d+-FR',k):return 'mini_fr'
    if k.startswith('short-'):return 'shorts'
    if k.startswith('MOTION-'):return 'motion'
    if k=='missing-third-pod' or k.startswith(('E011','E013','V4-','V6-E01')):
        return 'episode_fr' if k.endswith('-FR') else 'episode_en'
def desired():
    r=json.loads((N/'receipt.json').read_text())
    wanted={x:set() for x in P}
    for key,entry in r['done'].items():
        cat=assignment(key)
        if cat and entry.get('id') and entry.get('privacy')=='public':wanted[cat].add(entry['id'])
    c=sqlite3.connect('file:/ytstate/youtube.sqlite3?mode=ro',uri=True)
    for kind,remote,link,status in c.execute("select kind,remote,link,status from jobs where status='published'"):
        if kind=='tutorial' and re.fullmatch(r'[A-Za-z0-9_-]{11}',remote or ''):wanted['weekly'].add(remote)
        elif kind=='short':
            m=re.search(r'(?:youtube\.com/watch\?v=|youtu\.be/|youtube\.com/shorts/)([A-Za-z0-9_-]{11})',link or '')
            if m:wanted['shorts'].add(m.group(1))
    c.close()
    return wanted
def sync():
    t=youtube.access();youtube.verify(t)
    own={x['id'] for x in pages(t,'playlists',{'part':'id','mine':'true','maxResults':50})}
    if not set(P.values())<=own:raise RuntimeError('Playlist ownership mismatch')
    new=0
    for cat,ids in desired().items():
        if not ids:continue
        pl=P[cat]
        existing={v['contentDetails']['videoId'] for v in pages(t,'playlistItems',{'part':'contentDetails','playlistId':pl,'maxResults':50})}
        missing=sorted(ids-existing)
        for i in range(0,len(missing),50):
            for v in youtube.api(t,'videos',{'id':','.join(missing[i:i+50]),'part':'snippet,status'}).get('items',[]):
                vid=v['id']
                if v['snippet']['channelId']!=youtube.CHANNEL or v['status']['privacyStatus']!='public':continue
                body={'snippet':{'playlistId':pl,'resourceId':{'kind':'youtube#video','videoId':vid}}}
                try:
                    _,_,b=youtube.safe_request(youtube.API+'playlistItems?part=snippet',json.dumps(body).encode(),{'Authorization':'Bearer '+t,'Content-Type':'application/json'},'POST')
                    out=json.loads(b);assert out['snippet']['playlistId']==pl and out['snippet']['resourceId']['videoId']==vid
                    new+=1;log('ADDED',cat,vid)
                except youtube.YouTubeHTTPError:raise
                except (OSError,ValueError,KeyError,AssertionError):
                    log('Uncertain membership receipt; stopping cycle and will recheck before retry',cat,vid);return
    log('SYNC COMPLETE',new)
if __name__=='__main__':
    if len(sys.argv)>1 and sys.argv[1]=='authorize':
        youtube.auth();sys.exit()
    if not youtube.TOKEN.is_file():raise SystemExit('Separate playlist authorization required; upload pipeline unaffected')
    pause=1800
    while True:
        try:
            sync();pause=1800;time.sleep(300)
        except youtube.YouTubeHTTPError as e:
            log('API pause',str(e))
            if e.reason in ('insufficientPermissions','authError') or e.status==401:raise SystemExit('Reauthorization required')
            if e.reason in ('quotaExceeded','dailyLimitExceeded','dailyLimitExceededUnreg'):time.sleep(86400)
            else:time.sleep(pause);pause=min(pause*2,86400)
        except KeyboardInterrupt:break
        except Exception as e:
            log('Sync paused',type(e).__name__);time.sleep(pause);pause=min(pause*2,86400)

