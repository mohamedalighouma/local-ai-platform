import sys,sqlite3,collections,json
sys.path.insert(0,'/work/youtube')
import yt_direct as y
t=y.access();y.verify(t);c=sqlite3.connect('/ytstate/youtube.sqlite3');ids=[r[0] for r in c.execute("select remote from jobs where kind='tutorial' and remote!=''")];vv=[]
for i in range(0,len(ids),50):vv+=y.api(t,'videos',{'id':','.join(ids[i:i+50]),'part':'status'}).get('items',[])
print('Tutorial verification:',len(vv),collections.Counter(x['status']['privacyStatus'] for x in vv))
for x in vv:
 if x['status']['privacyStatus']=='public':c.execute("update jobs set status='published' where kind='tutorial' and remote=?",(x['id'],))
c.commit()
print('Channel counts:',y.api(t,'channels',{'part':'statistics','mine':'true'})['items'][0]['statistics'])
