"""Small offline evidence checker. Each row describes a synthetic acceptance test."""
import re,json,sys,itertools
from pathlib import Path
from collections import Counter
ROOT=Path(__file__).parent
def read_rules():
 rules={}
 for l in (ROOT/'checks.txt').read_text('utf8').splitlines():
  num,*parts=l.split()
  assert len(parts)==3 and int(num) not in rules
  rule=[]
  for s in parts:
   if s[0] in '+-':name,op,good,bad=s[1:],'=',('yes' if s[0]=='+' else 'no'),('no' if s[0]=='+' else 'yes')
   else:name,op,good,bad=re.fullmatch(r'([a-z0-9_]+)(>=|<=|=)([^/]+)/(.+)',s).groups()
   rule.append([name,op,good,bad])
  assert len({q[0] for q in rule})==3
  rules[int(num)]=rule
 assert sorted(rules)==list(range(1,366))
 return rules
RULES=read_rules()
def record(rule,pattern):
 assert len(pattern)==3 and set(pattern)<=set('10?')
 return {q[0]:q[2] if c=='1' else q[3] for q,c in zip(rule,pattern) if c!='?'}
def judge(rule,row):
 bad=[];unknown=[]
 for key,op,value,other in rule:
  if key not in row:unknown.append(key);continue
  test=str(row[key])
  if op=='=':ok=test==value
  else:
   try:ok=int(test)>=int(value) if op=='>=' else int(test)<=int(value)
   except ValueError:ok=False
  if not ok:bad.append(key)
 return ('FAIL' if bad else 'REVIEW' if unknown else 'PASS'),bad,unknown
def short(rule,pattern):
 x=record(rule,pattern)
 return '   •   '.join(k+'='+x.get(k,'?') for k,*_ in rule)
def summary(rule):
 return '   •   '.join(k+op+v for k,op,v,_ in rule)
def suite():
 scores=Counter()
 for q in RULES.values():
  for m in itertools.product('01?',repeat=3):
   a,b,c=judge(q,record(q,m))
   assert a==('FAIL' if '0' in m else 'REVIEW' if '?' in m else 'PASS')
   assert len(b)==m.count('0') and len(c)==m.count('?')
   scores[a]+=1
 print('365 synthetic rule sets, 27 cases each',dict(scores))
if __name__=='__main__':
 if len(sys.argv)==1 or sys.argv[1]=='test': suite()
 else:
  n=int(sys.argv[1]);q=RULES[n]
  print('Rule',summary(q))
  if len(sys.argv)>2 and '=' in sys.argv[2]:
   rows=[dict(s.split('=',1) for s in sys.argv[2:])]
  else:rows=[record(q,p) for p in (sys.argv[2:] or ['101','1?1','111'])]
  for r in rows:
   verdict,failed,missing=judge(q,r)
   print(json.dumps(r,ensure_ascii=False),verdict, 'failed', failed,'unknown',missing)
