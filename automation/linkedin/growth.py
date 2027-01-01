import json,html,math
from datetime import date,timedelta
from pathlib import Path
GOAL=50000
def initialize(c):
 c.execute("""create table if not exists campaign.follower_samples(day date primary key,n integer not null check(n>=0),source text not null,observed timestamptz default now());
 create table if not exists campaign.weekly_growth(day date primary key,report jsonb not null);
 insert into campaign.follower_samples(day,n,source) values('2026-12-30',6812,'LinkedIn profile and audience dashboard') on conflict do nothing;
 insert into campaign.audience select day,n from campaign.follower_samples on conflict do nothing""")
def ingest(c,day,payload):
 items=payload['elements']
 if not isinstance(items,list) or len(items)!=1: raise ValueError()
 n=items[0]['memberFollowersCount']
 if type(n)!=int or not 0<=n<=999999999: raise ValueError()
 c.execute("insert into campaign.follower_samples(day,n,source) values(%s,%s,'LinkedIn API') on conflict(day) do update set n=excluded.n,source=excluded.source,observed=now()",(day,n))
 c.execute("insert into campaign.audience values(%s,%s) on conflict(day) do update set n=excluded.n",(day,n))
 return n
def summary(c,today):
 d,n,source=c.execute("select day,n,source from campaign.follower_samples where day<=%s order by day desc limit 1",(today,)).fetchone()
 past=c.execute("select n from campaign.follower_samples where day=%s",(d-timedelta(days=7),)).fetchone()
 net=n-past[0] if past and (d==today or (source=='Buffer Insights' and (today-d).days<=2)) else None
 remaining=max(0,GOAL-n)
 days=(date(2028,1,1)-max(date(2027,1,1),today)).days
 return dict(as_of=str(d),source=source,followers=n,goal=GOAL,percent=round(n/500,2),remaining=remaining,net_7d=net,growth_pct=round(100*net/past[0],2) if net is not None and past[0] else None,needed_per_week=math.ceil(remaining*7/days) if days>0 else None,status='Update overdue' if (today-d).days>8 else 'Weekly Buffer sync · last completed day' if source=='Buffer Insights' else 'Verified baseline' if source!='LinkedIn API' else 'Connected')
def report(c,today):
 r=summary(c,today)
 end=today-timedelta(days=today.weekday())
 start=end-timedelta(days=7)
 metrics=c.execute("""select count(*),sum((metrics->>'impressions')::bigint),sum((metrics->>'reactions')::bigint),sum((metrics->>'views')::bigint) from campaign.receipts where status='sent' and (due at time zone 'Europe/Paris')::date >= %s and (due at time zone 'Europe/Paris')::date < %s""",(start,end)).fetchone()
 metrics=[int(v) if v is not None else None for v in metrics]
 r.update(report_date=str(today),week_start=str(start),week_end=str(end-timedelta(days=1)),**dict(zip(['posts','impressions','reactions','views'],metrics)))
 c.execute('insert into campaign.weekly_growth values(%s,%s) on conflict(day) do update set report=excluded.report',(today,json.dumps(r)))
 folder=Path('/backup/growth')
 folder.mkdir(exist_ok=True)
 tmp=folder/(str(today)+'.tmp')
 tmp.write_text(json.dumps(r,indent=2))
 tmp.replace(tmp.with_suffix('.json'))
 return r
def panel(c,today):
 r=summary(c,today)
 def fmt(n):return 'Pending' if n is None else f'{n:,}'
 out=f"""<section style="margin-top:24px;padding:24px;background:#edf6ff;border-radius:12px"><h2>Follower goal · December 2027</h2>
 <strong style="font-size:30px">{r['followers']:,} / 50,000</strong> &nbsp; {r['percent']}% <progress max="50000" value="{r['followers']}"></progress>
 <p>{r['remaining']:,} remaining · Required weekly pace {fmt(r['needed_per_week'])} · 7-day change through {r['as_of']} {fmt(r['net_7d'])}</p>
 <small>{r['as_of']} · {html.escape(r['source'])} · {r['status']}</small></section>
 <h2>Weekly growth reports</h2><p>Mondays at 07:45 Paris time. Follower change compares exact dates seven days apart. Post metrics cover posts published the previous Monday through Sunday, measured at report time.</p>
 <table><tr><th>Report</th><th>Count date</th><th>Followers</th><th>7d net</th><th>7d %</th><th>Remaining</th><th>Posts</th><th>Impressions</th><th>Reactions</th><th>Views</th></tr>"""
 for (row,) in c.execute('select report from campaign.weekly_growth order by day desc limit 54'):
  out+='<tr><td>'+row['report_date']+'</td><td>'+row['as_of']+'</td>'+''.join('<td>'+fmt(row[k])+'</td>' for k in ['followers','net_7d','growth_pct','remaining','posts','impressions','reactions','views'])+'</tr>'
 return out+'</table>'



