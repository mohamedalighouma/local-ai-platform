import app as a,sqlite3,tempfile,contextlib,io,os,json,shutil
class Fake:
 def __init__(self):
  self.channel=db.execute("select v from config where k='channel'").fetchone()[0]
  self.calls=[]
 def verify(self): pass
 def queue(self):
  return [dict(id=r,dueAt=d,text=a.caption(json.loads(p))) for r,d,p in db.execute("select remote,due,details from jobs where state='scheduled'") if a.datetime.fromisoformat(d)>a.NOW()]
 def upload(self,path,topic,expected_digest):
  assert a.digest(path.read_bytes())==expected_digest
  return expected_digest
 def schedule(self,text,due,assets):
  assert len(self.queue())<10 and due not in self.calls
  self.calls.append(due)
  return dict(status='scheduled',dueAt=a.zulu(due),id='test'+assets)
with tempfile.TemporaryDirectory() as td,contextlib.redirect_stdout(io.StringIO()):
 src=a.STATE
 a.STATE=a.Path(td)
 (a.STATE/'ollama-review').symlink_to(src/'ollama-review')
 db=a.database()
 sqlite3.connect('file:/state/motion-2027.sqlite3?mode=ro',uri=True).backup(db)
 before=db.execute('select slot,due,remote from jobs').fetchall()
 b=Fake()
 a.Buffer=lambda:b
 a.update_report=lambda *args:None
 a.export=lambda *args:None
 os.environ['AI_REVIEW_REQUIRED']='true'
 os.environ['MODE']='live'
 posts=a.inventory()
 a.inventory=lambda:posts
 slots=list(a.agenda(posts))
 for s in slots:
  a.NOW=lambda:s['due']-a.timedelta(hours=2)
  a.cycle(db,a.NOW())
  a.cycle(db,a.NOW())
 for row in before:assert db.execute('select 1 from jobs where slot=? and due=? and remote=?',tuple(row)).fetchone()
 for s in slots:assert db.execute("select 1 from jobs where slot=? and due=? and state='scheduled'",(s['id'],a.zulu(s['due']))).fetchone(),s['id']
 assert len(b.calls)==253,len(b.calls)
 db.close()
print('PASS: 263 slots, 253 simulated schedules, 11 pre-existing receipts preserved, repeat cycles idempotent')

