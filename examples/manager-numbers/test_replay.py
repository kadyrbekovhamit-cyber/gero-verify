import unittest
from collections import Counter
from replay import read, selected, PRU


class TestManagerNumbers(unittest.TestCase):
    def test_literal(self):
        self.assertFalse(selected(PRU, '10', {'10'}))
        self.assertTrue(selected(PRU, '10', {'1', '0'}))
        self.assertFalse(selected(PRU, '03', {'3'}))
        self.assertFalse(selected('1126328', '1 3 4', {'1', '3', '4'}))
        self.assertTrue(selected('1126328', '134', {'1', '3', '4'}))

    def test_dates(self):
        for cik, size, first in [(PRU, 135, '2001-12-31'), ('1126328', 113, '2022-06-30')]:
            filings = [x for x in read('filings.csv') if x[0] == cik]
            self.assertEqual(len(set(x[1] for x in filings)), size)
            originals = [x for x in filings if x[2] == '13F-HR']
            self.assertEqual(len({x[3] for x in originals}), 100)
            for x in originals:
                self.assertEqual(int(x[-1]) > 0, x[3] >= first)
            for x in filings:
                if x[8] == 'RESTATEMENT' and cik == PRU:
                    self.assertGreater(int(x[-1]), 0)

    def test_dollars(self):
        for cik, distribution, amount in [(PRU, {'10': 12}, 67910579),
                                         ('1126328', {'134': 354, '234': 52, '14': 6}, 3474646609)]:
            rows = [r for r in read('september.csv') if r[0] == cik]
            self.assertEqual(Counter(r[2] for r in rows), distribution)
            self.assertEqual(len({r[1] for r in rows}), len(rows))
            self.assertEqual(sum(int(r[4]) for r in rows), amount)
