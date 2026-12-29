import unittest
from collections import Counter
from check import read, split, results, D


class TestReports(unittest.TestCase):
    def test_inventory(self):
        jobs = read('jobs')
        records = read('xml') + read('legacy')
        self.assertEqual(len(set(h['accession'] for h in jobs)),209)
        self.assertCountEqual([h['accession'] for h in jobs],[h['accession'] for h in records])
        for k,n,dates,amended in [('35527',120,111,'2017-02-13'),('1273087',89,81,'2019-08-15')]:
            part = [r for r in jobs if r['cik']==k]
            self.assertEqual((len(part),len(set(r['period'] for r in part))),(n,dates))
            self.assertEqual(max(r['filed'] for r in part if r['form'].endswith('/A')),amended)

    def test_xml(self):
        for k,count in [('35527',55),('1273087',56)]:
            rows = [r for r in read('xml') if r['cik']==k]
            self.assertEqual(len(rows),count)
            for r in rows:
                if r['date'].startswith('2026'):
                    self.assertEqual(r['declared_count'],r['count'])
                    self.assertEqual(r['declared_value'],r['sum'])

    def test_limit_cases(self):
        self.assertEqual(split(200,300,1,2),100)
        self.assertEqual(split(200,300,2,1),100)
        for v in [100,200,201,401]:
            self.assertIsNone(split(200,v,1,2))

    def test_puts(self):
        rows = [r for r in read('options') if r['cik']=='35527']
        self.assertEqual(Counter(r['kind'] for r in rows),{'SH':9,'PRN':5})
        for r in rows:
            self.assertEqual(r['side'],'Put')
            self.assertEqual(r['over10'],'1' if r['kind']=='SH' else '')
        for m,v,w in [('03',166600,4140069),('06',173510,13903310),('09',184250,2283174)]:
            part = [r for r in results() if r['cik']=='35527' and r['date'][5:7]==m]
            self.assertEqual(sum(r['filed'] for r in part),v)
            self.assertEqual(sum(r['usd_reference'] for r in part),w)

    def test_screen(self):
        rows = [r for r in read('options') if r['cik']=='1273087' and r['date']=='2026-09-30']
        self.assertEqual(len(rows),2013)
        pairs = [r for r in rows if r['disjoint']]
        self.assertEqual(len(pairs),1675)
        for r in pairs:
            q,v,n,w = [D(r[k]) for k in ('quantity','value','stock_quantity','stock_value')]
            self.assertEqual(abs(v/q-w/n) > (1/q+1/n)/2,r['disjoint']=='1')
            self.assertEqual(abs(v/q-w/n) > w/n/10,r['over10']=='1')
        self.assertEqual(sum(r['disjoint']=='1' for r in pairs),79)
        self.assertEqual(sum(r['over10']=='1' for r in pairs),23)
        matched = [r for r in results() if r['cik']=='1273087' and r['date']=='2026-09-30']
        self.assertEqual(Counter(r['match'] for r in matched),{'mixed':8,'local':11,'US':2,'unresolved':2})

    def test_azn(self):
        azn = [r for r in results() if r['ticker']=='AZN']
        self.assertEqual(len(azn),6)
        for r in azn:
            q = r['quantity']
            # Exhaust all nonnegative splits in normal 1,000 share UK blocks.
            choices = [n for n in range(0,int(q)+1,1000)
                       if n*D(r['local_close'])+(q-n)*r['usd_close']==r['filed']]
            self.assertEqual(choices,[r['implied_local_quantity'] or 0])
            if r['side']=='Put':
                self.assertEqual(choices,[40000])
        self.assertEqual(sum(r['difference'] for r in azn if r['date']=='2026-09-30'),1696594200)

    def test_outputs(self):
        self.assertEqual([{k:str(v) for k,v in r.items()} for r in results()],read('comparisons'))
