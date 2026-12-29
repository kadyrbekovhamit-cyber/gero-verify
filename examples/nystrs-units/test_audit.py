import unittest
from audit import compare, consensus, nearest, read


class Check(unittest.TestCase):
    def test_rounding(self):
        self.assertEqual([nearest(x, 100000) for x in (49999, 50000, 150000)], [0, 1, 2])
        self.assertEqual(nearest(10836904 * 33302, 100000), 3608906)

    def test_votes(self):
        self.assertEqual(consensus({1: {4}, 2: {4}, 3: {4, 5}}), (None, 0))
        self.assertEqual(consensus({i: {i % 2} for i in range(6)}), (None, 0))
        self.assertEqual(consensus({1: {5}, 2: {5}, 3: {5}, 4: {4, 5}}), (5, 3))

    def test_history(self):
        filings = read('history.csv')
        self.assertEqual(len(filings), 110)
        self.assertEqual(len(set(r['accession'] for r in filings)), 110)
        self.assertEqual(max(r['filed'] for r in filings if r['form'].endswith('/A')), '2020-11-13')
        self.assertEqual(len(read('xml-history.csv')), 56)

    def test_march(self):
        r, = [r for r in read('xml-history.csv') if r['period'] == '2014-03-31']
        self.assertEqual((int(r['entries']), int(r['counted'])), (380723, 1499))
        self.assertEqual(int(r['cover']), 1000 * int(r['quantity']))
        self.assertEqual(int(r['sum']), 38072342)

    def test_restatement(self):
        amended, original = [r for r in read('xml-history.csv') if r['period'] == '2020-09-30']
        self.assertEqual(original['zeros'], '1622')
        self.assertEqual((amended['zeros'], amended['sum']), ('0', amended['cover']))

    def test_all_quarters(self):
        rows, details = compare()
        self.assertEqual(len(rows), 16)
        self.assertTrue(all(int(r[3]) == r[4] and r[6] > 700 and r[7] == 0 for r in rows))
        self.assertEqual([sum(x[i] for x in rows) for i in [2,5,6,7]], [25913,15540,15530,0])
        self.assertEqual(rows[0][5:], [1597,1596,0,1412])
        self.assertEqual(details[107][2:], [33302, 12, 'thousands'])
        self.assertEqual(details[737][2:], [6849, 5, 'neither'])
