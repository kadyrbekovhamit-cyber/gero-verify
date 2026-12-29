import unittest
from check import D, reference, rounded, reconcile, APPLE

class Audit(unittest.TestCase):
    def test_minimum_and_majority(self):
        self.assertIsNone(reference({'a':{120}, 'b':{120}}))
        self.assertIsNone(reference({i:{i//3} for i in range(6)}))
        self.assertIsNone(reference({i:{max(0,i-2)} for i in range(6)}))
    def test_conflicting_rows_abstain(self):
        self.assertEqual(reference({1:{11},2:{11},3:{11},4:{11,12}}),(11,3))
    def test_dollars(self):
        self.assertEqual(rounded(D('12.50')),13)
    def test_holdout(self):
        k, exact, skip, other, controls = reconcile()
        self.assertEqual((k,len(exact),len(skip),len(other)),(D('1.13585'),448,4,37))
        self.assertEqual(sum(x[8] for x in exact if x[1]!=APPLE), D('4870462611.87'))
        self.assertEqual(sum(x[8] for x in exact),D('5124034751.47'))
        self.assertEqual(sum(x[6]>=10 for x in exact),426)
        self.assertEqual(len(controls),11)
        self.assertEqual(sum(x[8] for x in exact if x[1] in controls),D('1283617910.96'))
