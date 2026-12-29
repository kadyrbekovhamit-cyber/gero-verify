import csv
import unittest
from audit import overlaps

def rows(name):
    with open(name+'.csv') as f:
        return list(csv.DictReader(f))

class Check(unittest.TestCase):
    def test_history(self):
        h=rows('history')
        self.assertEqual(len(h),115)
        self.assertEqual(len(set(r['accession'] for r in h)),115)
        self.assertEqual(sum(r['kind']!='original' for r in h),15)
        q=rows('quarters')
        self.assertEqual([int(r['period'][:4])*4+int(r['period'][5:7])//3 for r in q],
                         list(range(2002*4,2026*4+4)))
        self.assertTrue(all(int(r['hundred'])==0 for r in q[:-34]))
        self.assertTrue(all(int(r['hundred'])>0 for r in q[-34:]))
        self.assertEqual([sum(int(r[k]) for r in q[-34:]) for k in ('options','hundred','other')],
                         [270539,270533,6])
        ex=[r for r in rows('exceptions') if r['period']>='2018-06']
        self.assertEqual(sorted(int(r['col8'])/int(r['qty']) for r in ex),[110]*4+[150]*2)
        self.assertEqual([int(r['hundred']) for r in h if r['period']=='2023-12-31'],[7602]*3)

    def test_september(self):
        t=rows('latest')
        self.assertEqual(len(set(int(a['row']) for a in t)),14713)
        self.assertEqual(len(t),14713)
        self.assertEqual([sum(int(a[k]) for a in t) for k in ('qty','col8','value')],
                         [4755695,475569500,97121844276])
        count=0
        for a in t:
            q,v=int(a['qty']),int(a['value'])
            self.assertGreater(q,0)
            self.assertEqual(a['unit'],'SH')
            self.assertIn(a['side'],('Call','Put'))
            self.assertEqual(sum(int(a[k]) for k in ('sole','shared','none')),100*q)
            self.assertEqual(int(a['col8']),100*q)
            if a['peer_row']:
                count+=1
                n,w=int(a['peer_qty']),int(a['peer_value'])
                self.assertTrue(overlaps(100*q,v,n,w))
                self.assertFalse(overlaps(q,v,n,w))
        self.assertEqual(count,11113)
        self.assertEqual((t[0]['row'],t[0]['cusip'],t[0]['qty'],t[0]['value']),('10','88579Y101','50','820750'))
        self.assertEqual(5000*16415,820750*100)

if __name__=='__main__':
    unittest.main()
