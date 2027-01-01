import sys
import csv
from pathlib import Path
from decimal import Decimal as D
rows=list(csv.DictReader((Path(sys.argv[1]) if len(sys.argv)>1 else Path(__file__).with_name("spectrum.csv")).open()))
assert len(rows)==92
for scale in ['1','0.5']:
    data=[r for r in rows if r['scale']==scale]
    assert len(data)==46 and len(set((r['sheet'],r['row']) for r in data))==46
    for part in [data,[r for r in data if r['row']!='5']]:
        print(scale,len(part),sum(int(r['matches_4dp']) for r in part),'/',sum(int(r['n']) for r in part),
              'max',max(D(r['max_abs_meV']) for r in part))
    a,=[r for r in data if r['row']=='74']
    print('Row 74, gap, ratio lower bound',a['gap_meV'],D('.78')/D(a['gap_meV']))
    print('By panel',[(key,sum(int(r['matches_4dp']) for r in data if r['sheet']==key))for key in 'defghijkl'])
