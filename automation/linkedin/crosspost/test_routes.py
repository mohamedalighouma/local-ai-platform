import service as s
from unittest.mock import Mock
c=s.open_db(':memory:')
s.open_db().backup(c)
s.os.environ['INSTAGRAM_ID']='123'
for platform in s.targets:
 rows=c.execute('select * from slots where platform=? order by due',(platform,)).fetchall()
 assert len(rows)==len(set(r['sha'] for r in rows))==365
 for row in rows:
  f=Mock(return_value='mock-'+row['slot'])
  assert s.send_once(c,row,f)=='receipt recorded'
  assert s.send_once(c,row,f)=='blocked' and f.call_count==1
 c.execute("update slots set state='staged',remote=null where platform=?",(platform,))
 try:s.send_once(c,rows[0],Mock(side_effect=TimeoutError))
 except TimeoutError:pass
 assert s.send_once(c,rows[0],None)=='blocked' and s.send_once(c,rows[1],None)=='blocked'
 row=rows[0]
 if platform=='tiktok':
  b=Mock(channel='mock')
  b.query.return_value={'createPost':{'__typename':'PostActionSuccess','post':{'status':'scheduled','id':'ok','dueAt':row['due']}}}
  assert s.tt_send(b,row,None)=='ok'
 else:
  api=Mock(side_effect=[{'upload_url':'mock','video_id':'ok'},{'success':True},{'success':True}] if platform=='facebook' else [{'id':'container','uri':'mock'},{'success':True},{'status_code':'FINISHED'},{'id':'ok'}])
  assert s.meta_send(api,row,None)=='ok'
 print(platform,'365 repeated deliveries blocked, timeout held, mock adapter passed')
assert not set(s.targets)&{'youtube','linkedin'}
