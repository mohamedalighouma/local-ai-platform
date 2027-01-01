import json,re,sys,time,os,subprocess
from datetime import datetime
from zoneinfo import ZoneInfo
from pathlib import Path
from http.server import BaseHTTPRequestHandler,HTTPServer
import psycopg
from playwright.sync_api import sync_playwright
from buffer_counts import CHANNEL,load,validate
URL='https://publish.buffer.com/insights/'+CHANNEL
NAME='Mohamed Ali Ghouma'
def parse(page,today):
 if page.url.split('?')[0].rstrip('/')!=URL:raise ValueError('channel')
 page.get_by_role('heading',name=re.compile(NAME+r'\s*:\s*Insights')).first.wait_for(timeout=25000)
 page.get_by_role('img',name=re.compile('linkedin',re.I)).first.wait_for(state='attached',timeout=8000)
 table=page.locator('table').filter(has_text='Content impact: posts and followers over time').first
 table.wait_for(state='attached',timeout=30000)
 rows=[]
 for line in table.inner_text().splitlines():
  m=re.fullmatch(r'([A-Za-z]{3} \d{1,2}, \d{4})\s+[\d,]+\s+(\d{1,3}(?:,\d{3})+|\d+)',line.strip())
  if m:rows.append([datetime.strptime(m[1],'%b %d, %Y').date().isoformat(),int(m[2].replace(',',''))])
 return validate(dict(channel=CHANNEL,profile=NAME,rows=rows),today)
def run(mode):
 test=mode=='test'
 today=datetime.now(ZoneInfo('Europe/Paris')).date()
 with sync_playwright() as pw:
  ctx=pw.firefox.launch_persistent_context('' if test else '/profile/firefox',headless=mode!='login',timezone_id='Europe/Paris',locale='en-US',viewport={'width':1270,'height':800},env={'PATH':os.environ['PATH'],'HOME':os.environ['HOME'],'DISPLAY':os.getenv('DISPLAY',''),'LANG':'C.UTF-8'})
  try:
   p=ctx.pages[0] if ctx.pages else ctx.new_page()
   if test:
    sample=json.loads(Path('sample.json').read_text())
    today=datetime.fromisoformat('2026-12-30').date()
    body='<h1>'+NAME+' : Insights</h1><img alt="linkedin"><table><caption>Content impact: posts and followers over time</caption>'+''.join('<tr><td>'+datetime.fromisoformat(k).strftime('%b %d, %Y')+'</td><td>0</td><td>'+format(n,',')+'</td></tr>' for k,n in sample['rows'])+'<tr><td>Dec 30, 2026</td><td>0</td><td>No data available</td></tr></table>'
    p.route('**/*',lambda route:route.fulfill(content_type='text/html',body=body))
   p.goto(URL,wait_until='domcontentloaded',timeout=50000)
   if mode=='login':
    print('Waiting for Buffer sign-in')
    p.wait_for_timeout(9000)
    p.wait_for_url(re.compile(r'^https://publish\.buffer\.com/(?:home|channels|insights)'),timeout=900000)
    if not p.url.startswith(URL):p.goto(URL,wait_until='domcontentloaded')
    p.get_by_role('heading',name=re.compile(NAME+r'\s*:\s*Insights')).first.wait_for(timeout=850000)
    return dict(status='Authenticated')
   if not test:
    p.wait_for_timeout(3500)
    if not p.url.startswith(URL):return dict(status='Sign-in required')
    option=p.get_by_text('30 Days',exact=True).first
    if option.is_visible():
     option.click(timeout=5000)
     p.wait_for_timeout(2000)
   rows=parse(p,today)
   if test and (len(rows)!=29 or rows[max(rows)]!=6812):raise ValueError('fixture')
  finally:ctx.close()
 if mode=='login':return dict(status='Authenticated')
 with psycopg.connect(connect_timeout=8) as c:
  with c.transaction(force_rollback=test):
   if test:
    if c.execute("select has_table_privilege(current_user,'campaign.receipts','UPDATE')").fetchone()[0]:raise PermissionError()
    c.execute("update campaign.follower_samples set n=1 where day='2026-12-29'")
   load(c,rows)
   if test and c.execute("select n from campaign.follower_samples where day='2026-12-29'").fetchone()[0]!=6812:raise ValueError('write')
 return dict(status='Test rolled back' if test else 'Updated',days=len(rows),latest=str(max(rows)),followers=rows[max(rows)])
class API(BaseHTTPRequestHandler):
 def do_POST(self):
  if self.path not in ('/collect','/test'):return self.send_error(404)
  try:
   r=run(self.path[1:])
   code=200 if 'followers' in r else 503
  except Exception as e:
   r=dict(status='No counts written',error=type(e).__name__)
   code=503
  self.send_response(code);self.send_header('Content-Type','application/json');self.end_headers();self.wfile.write(json.dumps(r).encode())
if __name__=='__main__':
 if len(sys.argv)>1:print(run(sys.argv[1]))
 else:HTTPServer(('',8070),API).serve_forever()

