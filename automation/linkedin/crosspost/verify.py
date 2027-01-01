import yt_common as y,collections
posts=y.catalog()
seen=set();stats=collections.Counter()
for s in y.plan():
 if s['kind']!='short':continue
 m=y.manifest(s,posts)
 if not m: stats['hold']+=1;continue
 seen.add(m['sha256'])
 stats['valid']+=1
 if m['duration']>60:stats['over60']+=1
 if m['duration']>90:stats['over90']+=1
print(stats,len(seen))
