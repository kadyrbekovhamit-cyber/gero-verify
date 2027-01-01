import json, csv, sys, math, datetime as dt,collections
from pathlib import Path
D='2024-09-30 2024-12-31 2025-03-31 2025-06-30 2025-09-30 2025-12-31'.split()
def day(t):return str(dt.datetime.fromtimestamp(t,dt.timezone.utc).date())
def rates(t):
 q=json.load(open(Path(sys.argv[1])/(t+'.json')))['chart']['result'][0]
 a={day(k):v for k,v in zip(q['timestamp'],q['indicators']['quote'][0]['close'])}
 splits=q.get('events',{}).get('splits',{})
 return {d:a[d]*math.prod(z['numerator']/z['denominator']for z in splits.values()if day(z['date'])>d)for d in D if a.get(d)}
m={r['cusip']:r['symbol'] for r in csv.DictReader(open('mapping.csv')) if r['mapping']=='identifier'}
suggest={'349633113':'FTNT','460993107':'QQQ','755133105':'RTX','876133110':'TGT','923433106':'VRSN','000939007':'VLX.L','00B4T3BW6':'GLEN.L'}
fx=rates('GBPUSD')
pos=list(csv.DictReader(open('positions.csv')))
w=csv.writer(open('tested.csv','w'),lineterminator='\n')
w.writerow(['row','cusip','symbol','mapping','implied',*D])
r=[]
for i,x in enumerate(pos,1):
 c=x['cusip'];t=m.get(c)or suggest.get(c)
 v=int(x['value'])/int(x['sshPrnamt'])
 q=rates(t) if t and t!='PLYM' else {}
 if c=='729640102':q=dict(zip(D,[22.60,17.80,16.30,16.06,22.33,21.88]))
 if t and t.endswith('.L'):q={d:p*fx[d]/100 for d,p in q.items()}
 group='identifier' if m.get(c) else 'name' if t and not t.endswith('.L') else 'indicative-FX' if t else 'unpriced'
 dev=[(v/q[d]-1)*100 if d in q and q[d] else None for d in D]
 w.writerow([i,c,t,group,'%.6f'%v,*['%.6f'%e if e!=None else ''for e in dev]])
 if dev[0]==None or abs(dev[0])>.1 or None in dev:print(i,c,t,round(v,4),[round(e,3) if e!=None else None for e in dev])
 r.append((group,t,c,dev))
for g in ['identifier','name','indicative-FX','unpriced']:
 a=[x for x in r if x[0]==g]
 print(g,len(a),len(set(x[2] for x in a)))
 for j,d in enumerate(D):
  b=[x[3][j]for x in a if x[3][j]!=None];print(d,len(b),*[sum(abs(v)<=k for v in b)for k in [.01,.1,1]])
