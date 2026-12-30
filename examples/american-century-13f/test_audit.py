import unittest
from audit import load,compare,keyed,bag,Counter

class Audit(unittest.TestCase):
    def test_history(self):
        h=load('history')
        self.assertEqual(len(h),89)
        self.assertEqual([a['accession'] for a in h],[a['accession'] for a in reversed(load('sources'))])
        self.assertEqual(sum(int(a['rows']) for a in h),151828)
        self.assertEqual([int(x['period'][:4])*4+int(x['period'][5:7])//3 for x in h if x['kind']=='original'],list(range(8025,8108)))
        self.assertEqual([int(x['exact_repeats']) for x in h if x['kind']=='NEW HOLDINGS'],[0,1,0,1,2926])
        self.assertEqual([int(x['delta']) for x in h if x['delta']!='0'],[38])

    def test_overlap(self):
        a,b=keyed('original'),keyed('amended')
        self.assertEqual((len(a),len(b)),(2926,2933))
        self.assertTrue(all(b[c]==a[c] for c in a))
        self.assertEqual(sum(int(b[c]['value']) for c in b.keys()-a.keys()),276753956)
        self.assertEqual(sum(int(a[c]['value']) for c in a),228936565771)
        self.assertEqual(sum(int(r['value']) for r in b.values()),229213319689+38)

    def test_display(self):
        rows=compare()
        self.assertEqual(len(set(r['cusip'] for r in rows)),100)
        self.assertTrue(all(int(r['site_quantity'])==2*r['amended_qty'] for r in rows))
        self.assertEqual(int(load('page')[0]['chart']),458149885498)
        self.assertEqual(sum(int(r['row_sum']) for r in load('history')[-2:]),458149885498)
        self.assertEqual(sum(int(x['value']) for k in ('original','amended') for x in load(k) if x['sshPrnamtType']=='SH'),457623817268)

    def test_direction(self):
        rows=compare()
        self.assertEqual(Counter(x['opposite'] for x in rows),{True:47,False:49,'':4})
        self.assertEqual(Counter(x['exclude_reason'] for x in rows if x['exclude_reason']),{'split label':2,'no site comparison':1,'no same June CUSIP':1})
        self.assertTrue(all(float(x['site_change'])>0 for x in rows if not x['exclude_reason']))
        self.assertEqual([str(x['single_change']) for x in rows],[r['single_change'] for r in load('comparison')])

    def test_controls(self):
        controls=load('controls')
        self.assertEqual(len(controls),100)
        n=0
        for r,x in zip(controls,compare()):
            self.assertEqual(r['cusip'],x['cusip'])
            self.assertEqual(int(r['the13_q3']),x['amended_qty'])
            if x['opposite'] is True:
                self.assertEqual(int(r['disclosery_q2']),x['june_qty'])
                self.assertEqual(int(r['disclosery_q3']),x['amended_qty'])
                n+=1
        self.assertEqual(n,47)

    def test_nvidia(self):
        x=compare()[0]
        self.assertEqual((x['symbol'],x['june_qty'],x['amended_qty'],int(x['site_quantity'])),('NVDA',60626286,60033658,120067316))
        self.assertEqual((x['single_change'],x['site_change']),('-0.98','98.04'))

if __name__=='__main__':
    unittest.main()
