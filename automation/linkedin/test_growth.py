import growth as g,psycopg
d=g.date(2027,1,6)
with psycopg.connect() as c:
 with c.transaction(force_rollback=True):
  for n in [6912,6800,50001]:
   g.ingest(c,d,{'elements':[{'memberFollowersCount':n}]})
   r=g.summary(c,d)
   assert r['net_7d']==n-6812 and r['remaining']==max(50000-n,0)
  assert g.summary(c,d+g.timedelta(days=1))['net_7d'] is None
  for v in [True,-1,None,'42']:
   try:g.ingest(c,d,{'elements':[{'memberFollowersCount':v}]})
   except ValueError:continue
   raise AssertionError
print('Passed growth, decline, target reached, missing data, invalid payloads. Rolled back.')
