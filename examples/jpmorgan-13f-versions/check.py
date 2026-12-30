from pathlib import Path
from decimal import Decimal as D
import csv,collections
def read(f):return list(csv.DictReader(open(Path(__file__).with_name(f+'.csv'),encoding='utf-8-sig')))
for f,n,count in [('jpm500',407,149),('sensitivity',439,159)]:
 r=read(f);assert len(r)==500
 sample=[x for x in r if x['Test']in ('opposite','same sign')]
 assert len(sample)==len(set(x['CUSIP']for x in sample))==n
 z=[]
 for x in sample:
  a,b,c,d=map(lambda col:D(x[col]),('Q3_original','Q3_amended','Combined','Q4_single'))
  p=D(x['DisplayPct'][:-1])
  assert a==b and c==a+b and abs(100*(d/b-1)-D(x['SinglePct']))<=D('0.0000051')
  if f=='jpm500':assert abs(100*(d/c-1)-p)<=D('0.05')
  assert (p<0 and b<d<c)==(x['Test']=='opposite')
  if x['Test']=='opposite':z.append(x)
 assert len(z)==count
 if f=='jpm500':assert z==read('JPMorgan-149')
 print(f,n,len(z))
history=read('history')
assert len(history)==len({h['Accession']for h in history})==129
assert len(set(h['Period']for h in history))==111
assert [h['SameRows'] for h in history if h['Type']=='NEW HOLDINGS']==['30972','32040','32916','33716','32846']
assert [sum(int(x[k])for x in read('JPMorgan-149'))for k in ('AmendedValue','Q4Value')]==[315080715292,360615015763]
print('All offline checks passed')
