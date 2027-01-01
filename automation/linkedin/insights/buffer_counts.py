"""Read only exact dated Buffer follower totals. Never access a publishing endpoint."""
import os,sys,json,psycopg,datetime as dt
from zoneinfo import ZoneInfo
CHANNEL=os.environ["BUFFER_CHANNEL_ID"]
SOURCE='Buffer Insights'
def validate(data,today):
 if data.get('channel')!=CHANNEL or data.get('profile')!='Mohamed Ali Ghouma': raise ValueError('Wrong profile')
 rows=data['rows']
 if not isinstance(rows,list) or not 1<=len(rows)<=31: raise ValueError('Invalid range')
 result={}
 for key,n in rows:
  d=dt.date.fromisoformat(key)
  if d in result or not 0<=(today-d).days<=35: raise ValueError('Invalid date')
  if type(n)!=int or not 1<=n<=999999999: raise ValueError('Require exact positive integer')
  result[d]=n
 if (today-max(result)).days>2: raise ValueError('Buffer update is overdue')
 return result
def load(c,rows):
 c.execute('select pg_advisory_xact_lock(202701)')
 for d,n in sorted(rows.items()):
  saved=c.execute("""insert into campaign.follower_samples(day,n,source) values(%s,%s,%s)
  on conflict(day) do update set n=excluded.n,observed=now()
  where campaign.follower_samples.source=excluded.source and campaign.follower_samples.n<>excluded.n returning n""",(d,n,SOURCE)).fetchone()
  if saved:c.execute("insert into campaign.audience values(%s,%s) on conflict(day) do update set n=excluded.n",(d,n))
if __name__=='__main__':
 today=dt.datetime.now(ZoneInfo('Europe/Paris')).date()
 rows=validate(json.load(sys.stdin),today)
 with psycopg.connect() as c:
  load(c,rows)
  print('Latest Buffer sample',max(rows),rows[max(rows)])
  print('Total dated samples',c.execute('select count(*) from campaign.follower_samples').fetchone()[0])
