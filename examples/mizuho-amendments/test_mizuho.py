import unittest
from collections import Counter
from replay import read, compare, tables, overlap, key

class Evidence(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.t=tables()
        cls.h=read('history')

    def test_earlier(self):
        old=read('earlier_history')
        self.assertEqual(len(old),61)
        dates=sorted(set(x['period'] for x in old+self.h))
        self.assertEqual([int(d[:4])*4+int(d[5:7])//3 for d in dates],list(range(2011*4,2026*4+4)))
        self.assertEqual(sum(int(x['voting_equals_qty']) for x in old[:29]),9213)
        self.assertEqual(old[29]['period'],'2017-09-30')
        self.assertEqual(sum(int(x['voting_equals_value']) for x in old[29:]+self.h),13440)
        self.assertEqual(sum(int(x['parsed']) for x in old[29:])+sum(map(len,self.t)),13466)

    def test_covers(self):
        self.assertEqual(len(self.h),8)
        self.assertEqual(len(set(h['period'] for h in self.h)),6)
        self.assertEqual([h['kind'] for h in self.h],['original']*5+['NEW HOLDINGS','original','NEW HOLDINGS'])
        for t,h in zip(self.t,self.h):
            self.assertEqual(len(t),int(h['entries']))
            self.assertEqual(sum(int(x['value']) for x in t),int(h['dollars']))

    def test_column8(self):
        all_rows=sum(self.t,[])
        self.assertEqual(len(all_rows),5657)
        self.assertTrue(all(x['Shared']==x['None']=='0' for x in all_rows))
        self.assertEqual(sum(x['Sole']==x['value'] for x in all_rows),5646)
        self.assertEqual(sum(x['Sole']==x['sshPrnamt'] for x in all_rows),1)
        self.assertTrue(all(x['Sole']==y['Sole'] for x,y in zip(*self.t[-2:])))

    def test_march_and_june(self):
        march,june,add=self.t[3:6]
        self.assertEqual(overlap(march,june),679)
        self.assertEqual(overlap(june,add),2)
        self.assertEqual(len({x['cusip'] for x in june}&{x['cusip'] for x in add}),599)
        self.assertTrue(all(any((x['cusip'],x['sshPrnamt'],x['value'])==
                                (y['cusip'],y['sshPrnamt'],y['value']) for y in march) for x in june))

    def test_september(self):
        a,b=self.t[-2:]
        self.assertEqual(overlap(a,b),696)
        self.assertEqual(sum(int(x['value']) for x,y in zip(a,b) if key(x)==key(y)),6146290799)
        changes=Counter(tuple(k for k in x if k not in ('accession','line') and x[k]!=y[k]) for x,y in zip(a,b))
        self.assertEqual(changes,{():696,('putCall',):22,('value',):11,('sshPrnamt',):7})
        self.assertEqual(sum(int(x['sshPrnamt'])-int(y['sshPrnamt']) for x,y in zip(a,b)),78005800)
        self.assertEqual(sum(bool(x['putCall']) for x in b),0)

    def test_displays(self):
        self.assertEqual([int(r['history_dollars']) for r in read('pages')],[10438855585,12606348699])
        for page in read('pages'):
            self.assertEqual(sum(int(h['dollars']) for h in self.h if h['period']==page['period']),int(page['history_dollars']))
        a=compare()
        self.assertEqual(len(a),199)
        self.assertTrue(all(r['qty_matches_sum'] and r['value_matches_sum'] for r in a))
        self.assertEqual(sum(r['equal_nonzero'] for r in a[99:]),95)
        self.assertEqual(sum(r['equal_nonzero'] and r['original_value']==r['added_value'] for r in a[99:]),94)
        self.assertEqual([r['site_qty'] for r in a if r['symbol']=='NVDA'],['3365235','3951200'])

if __name__=='__main__':
    unittest.main()
