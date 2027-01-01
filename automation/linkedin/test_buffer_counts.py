import sys
sys.path.insert(0,'/tmp')
import buffer_counts as b,datetime as dt,psycopg,growth
today=dt.date(2027,1,4)
data={'channel':b.CHANNEL,'profile':'Mohamed Ali Ghouma','rows':[['2027-01-03',6822]]}
for case in [dict(channel='wrong'),dict(rows=[['2027-01-03','6.8K']]),dict(rows=[['2026-12-29',6812]]),dict(rows=data['rows']*2)]:
 try:b.validate(data|case,today)
 except ValueError:continue
 raise AssertionError
with psycopg.connect() as c:
 with c.transaction(force_rollback=True):
  b.load(c,b.validate(data,today))
  assert growth.summary(c,today)['net_7d']==14
  assert growth.summary(c,today+dt.timedelta(days=7))['net_7d'] is None
print('Validation and Monday simulation passed')
