"""Optional independent price replay from Yahoo Finance chart JSON saved in DATA."""
import csv
import datetime
import json
import sys
import zoneinfo
from decimal import Decimal as D
from pathlib import Path

for p in csv.DictReader((Path(__file__).parent/'prices.csv').open()):
    for ticker,unit,col in [('us','currency','close'),('foreign','unit','local_close')]:
        if not p[ticker]:
            continue
        s = p[ticker]
        data = json.loads((Path(sys.argv[1])/(s+'.json')).read_text(), parse_float=D)
        z = data['chart']['result'][0]
        m = z['meta']
        assert (m['symbol'],m['currency']) == (s,p[unit])
        tz = zoneinfo.ZoneInfo(m['exchangeTimezoneName'])
        i, = [i for i,t in enumerate(z['timestamp']) if str(datetime.datetime.fromtimestamp(t,tz).date())==p['date']]
        v = D(z['indicators']['quote'][0]['close'][i])
        assert abs(v-D(p[col]))<D('0.001'),(s,p['date'],v,p[col])
print('Quote checks passed')
