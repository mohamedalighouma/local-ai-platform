import app as a, tempfile,contextlib,io
from pathlib import Path
class Mock:
 channel='offline'
 def upload(self,path,topic,expected_digest):
  assert a.digest(path.read_bytes())==expected_digest
  return expected_digest
 def schedule(self,text,due,assets):
  return dict(status='scheduled',dueAt=a.zulu(due),id=assets)
with tempfile.TemporaryDirectory() as td, contextlib.redirect_stdout(io.StringIO()):
 a.STATE=Path(td)
 a.mode=lambda:'live'
 db=a.database()
 for s,p in zip(a.agenda(a.inventory()),a.inventory(),strict=True):
  a.NOW=lambda:s['due']-a.timedelta(days=2)
  media,sha=a.check_video(p)
  assert a.transmit(db,Mock(),s,p,media,sha)
  assert not a.transmit(db,Mock(),s,p,media,sha)
 assert db.execute('select count(*) from jobs').fetchone()[0]==260
print('260 mock receipts, 260 blocked replays')
