import sys,sqlite3,collections,json
sys.path.insert(0,'/work/youtube')
import yt_direct as y
t=y.access();y.verify(t);c=sqlite3.connect('/ytstate/youtube.sqlite3');ids=[r[0] for r in c.execute("select remote from jobs where kind='tutorial' and remote!=''")];vv=[]
for i in range(0,len(ids),50):vv+=y.api(t,'videos',{'id':','.join(ids[i:i+50]),'part':'status,snippet'}).get('items',[])
print('Tutorial verification:',len(vv),collections.Counter((x['status']['privacyStatus'],bool(x['status'].get('publishAt'))) for x in vv))
print([(x['id'],x['status']['privacyStatus'],x['status'].get('publishAt'),x['snippet']['title']) for x in vv[:3]])
