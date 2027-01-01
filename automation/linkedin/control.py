import growth
import app as a, psycopg, json, sqlite3, os, shutil, html, threading, traceback
from http.server import BaseHTTPRequestHandler,HTTPServer
from pathlib import Path
from datetime import date,timedelta,datetime
def require(test):
 if not test: raise ValueError('integrity check failed')
def ledger():
 return sqlite3.connect('file:/state/motion-2027.sqlite3?mode=ro',uri=True)
def sync(c,deep=False):
 posts=a.inventory()
 seen=set()
 for p,s in zip(posts,a.agenda(posts),strict=True):
  k=p['id']
  proof=json.loads(((Path("/extras/state") if k in ("k261","k262","k263") else a.STATE)/'ollama-review'/(k+'.json')).read_text())
  data={x:p[x] for x in 'id title caption alt sources lines takeaway kind section force_annual icons number date lang'.split() if x in p}
  require(proof['digest']==a.digest(json.dumps(data,sort_keys=True,ensure_ascii=False).encode()) and proof['review_version']==3 and proof['status']=='pass' and proof['support'])
  sha=proof['video_sha256']
  if deep: require(a.check_video(p)[1]==sha)
  d=s['due']
  require(d.weekday()<5 and d.strftime('%H:%M')==('12:15' if d.weekday() in (1,3) else '08:15'))
  require(sha not in seen)
  seen.add(sha)
  c.execute('insert into campaign.calendar values(%s,%s,%s,%s) on conflict(id) do nothing',(k,d,sha,a.caption(p)))
  require(c.execute('select 1 from campaign.calendar where id=%s and due=%s and sha=%s and caption=%s',(k,d,sha,a.caption(p))).fetchone())
 require(len(seen)==263)
 return len(seen)
def history(c):
 with ledger() as db:
  rows=db.execute('select slot,due,state,remote,metrics,media_hash from jobs').fetchall()
  for day,n in db.execute('select day,n from audience'):
   c.execute('insert into campaign.audience values(%s,%s) on conflict(day) do update set n=excluded.n',(day,n))
 for k,d,status,r,m,h in rows:
  c.execute('insert into campaign.receipts values(%s,%s,%s,%s,%s,%s) on conflict(id) do update set status=excluded.status,remote=excluded.remote,metrics=excluded.metrics',(k,d,status,r,m,h))
 require(not c.execute("select 1 from campaign.receipts r join campaign.calendar c using(id) where c.due<>r.due or c.sha<>r.sha").fetchone())
 return len(rows)
def verify(queue=False):
 b=a.Buffer()
 b.verify()
 with ledger() as db:
  require(db.execute("select v from config where k='channel'").fetchone()[0]==b.channel)
  if queue:
   q=b.queue()
   ids={(x['id'],datetime.fromisoformat(x['dueAt'])) for x in q}
   pending={(r,datetime.fromisoformat(d)) for r,d in db.execute("select remote,due from jobs where state='scheduled'") if datetime.fromisoformat(d)>a.NOW()}
   require(pending<=ids and len(ids)==len(q))
   return len(q)
 return 'Buffer verified. Expiry unknown. Connection review '+str(date.fromisoformat(os.environ['CONNECTED_ON'])+timedelta(days=53))
def run(task):
 with psycopg.connect() as c:
  c.execute("select pg_advisory_xact_lock(202701)")
  if task=='inventory': return sync(c,True)
  if task=='calendar': return sync(c)
  if task=='auth' or task=='token': return verify()
  if task=='duplicates': return verify(True)
  if task=='recovery':
   history(c)
   require(not c.execute("select 1 from campaign.receipts where status='uncertain'").fetchone())
   return 'No uncertain receipts'
  if task=='upload':
   return str(len(a.inventory()))+' assets. Upload delegated to atomic Buffer cycle'
  if task=='publish':
   history(c)
   if a.mode()!='live': return 'Monitor only. Legacy writer owns queue'
   require(os.environ.get('AI_REVIEW_REQUIRED')=='true')
   sync(c)
   require(not c.execute("select 1 from campaign.gaps").fetchone())
   verify(True)
   with a.database() as db: a.cycle(db,a.NOW())
   return history(c)
  if task=='analytics': return history(c)
  if task in ('weekly','monthly'):
   history(c)
   unit='week' if task=='weekly' else 'month'
   rows=c.execute("select date_trunc(%s,due at time zone 'Europe/Paris')::date,count(*),sum((metrics->>'impressions')::numeric),sum((metrics->>'reactions')::numeric),sum((metrics->>'views')::numeric) from campaign.receipts where status='sent' group by 1 order by 1",(unit,)).fetchall()
   if task=='monthly':
    monthly_growth=c.execute("with months as (select distinct on (date_trunc('month',day::timestamp)::date) date_trunc('month',day::timestamp)::date m,n from campaign.audience order by 1,day desc) select m,n,n-lag(n) over(order by m),greatest(0,50000-n) from months").fetchall()
    return dict(posts=rows,followers_net_remaining=monthly_growth or 'Waiting for authorized follower measurements')
   return growth.report(c,a.NOW().date())
  if task=='health':
   history(c)
   return {'paused':(a.STATE/'PAUSE').exists(),'mode':a.mode(),'gaps':c.execute("select * from campaign.gaps").fetchall()}
  raise KeyError()
def event(task):
 try: value=run(task); ok=True
 except Exception as e:
  traceback.print_tb(e.__traceback__)
  value=type(e).__name__; ok=False
 with psycopg.connect() as c:
  c.execute('insert into campaign.events values(%s,now(),%s,%s) on conflict(task) do update set checked=now(),ok=excluded.ok,result=excluded.result',(task,ok,json.dumps(value,default=str)))
 return ok,value
class Handler(BaseHTTPRequestHandler):
 def do_POST(self):
  if self.server.server_port!=8090: return self.send_error(403)
  if self.path=='/followers':
   try:
    size=int(self.headers.get('Content-Length',0))
    require(0<size<8192)
    with psycopg.connect() as c:
     ok,v=True,growth.ingest(c,a.NOW().date(),json.loads(self.rfile.read(size)))
   except Exception: return self.send_error(400)
  else: ok,v=event(self.path[1:])
  self.send_response(200 if ok else 503)
  self.send_header('Content-Type','application/json'); self.end_headers()
  self.wfile.write(json.dumps(dict(result=v),default=str).encode())
 def do_GET(self):
  with psycopg.connect() as c:
   body='<meta charset=utf-8><title>Motion 2027</title><style>body{font:17px system-ui;margin:5%;color:#18314b}td{padding:9px;border-bottom:1px solid #ccd}</style><h1>LinkedIn Motion 2027</h1>Europe/Paris &middot; Buffer'
   body+=growth.panel(c,a.NOW().date())
   full=self.path.split('?')[0]=='/calendar'
   counts=c.execute("""select count(*) filter(where status='scheduled' and remote is not null),count(*) filter(where status is null) from campaign.calendar left join campaign.receipts using(id,due) where due>now()""").fetchone()
   body+=f'<h2>Publication schedule</h2><p><b>{counts[0]} confirmed in Buffer</b> · {counts[1]} waiting locally · Europe/Paris</p>'
   body+='<p>The hourly publisher fills available Buffer slots. Local dates depend on Docker running and Buffer staying connected.</p>'
   body+=('<a href="/">Show next 30</a>' if full else '<a href="/calendar">View all upcoming publications</a>')
   body+='<table><tr><th>Video</th><th>Paris time</th><th>Queue</th><th>Caption preview</th></tr>'
   for k,d,status,caption in c.execute("""select id,due at time zone 'Europe/Paris',case when status='scheduled' and remote is not null then 'Buffer confirmed' when status is null then 'Local schedule' else status end,caption from campaign.calendar left join campaign.receipts using(id,due) where due>now() order by due limit %s""",(None if full else 30,)):
    body+='<tr>'+''.join('<td>'+html.escape(str(x))+'</td>' for x in [k,d.strftime('%a %Y-%m-%d %H:%M'),status,caption.splitlines()[0][:110]])+'</tr>'
   body+='</table>'
   for title,q in [('Operations · Weekly and monthly rows show period, sent, impressions, reactions, views',"select task,checked at time zone 'Europe/Paris',case when ok then 'OK' else 'ERROR' end,result from campaign.events order by task")]:
    body+='<h2>'+title+'</h2><table>'+''.join('<tr>'+''.join('<td>'+html.escape(str(x))+'</td>' for x in row)+'</tr>' for row in c.execute(q))+'</table>'
  self.send_response(200);self.send_header('Content-Type','text/html');self.end_headers();self.wfile.write(body.encode())
with psycopg.connect() as c:
 c.execute("""create schema if not exists campaign;
 create table if not exists campaign.calendar(id text primary key,due timestamptz unique,sha text unique,caption text unique);
 create table if not exists campaign.receipts(id text primary key,due timestamptz unique,status text,remote text unique,metrics jsonb,sha text unique);
 create table if not exists campaign.audience(day date primary key,n integer); create table if not exists campaign.events(task text primary key,checked timestamptz,ok boolean,result jsonb);
 create or replace view campaign.gaps as select d::date from generate_series(date '2027-01-01',date '2027-12-31',interval '1 day') d where extract(isodow from d)<6 and not exists(select 1 from campaign.calendar where (due at time zone 'Europe/Paris')::date=d::date);""")
with psycopg.connect() as c: growth.initialize(c)
threading.Thread(target=HTTPServer(('',8080),Handler).serve_forever,daemon=True).start()
HTTPServer(('',8090),Handler).serve_forever()





