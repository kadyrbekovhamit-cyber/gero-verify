import unittest
from verify_dates import records, rounded


class DateChecks(unittest.TestCase):
    def test_all_selected_cusips(self):
        rows = records('prudential-dates.csv')
        self.assertEqual(len({x['cusip'] for x in rows}), 19)
        self.assertEqual(len(set(x['row'] for x in rows)), 24)
        matches = []
        for r in rows:
            n, value = int(r['shares']), int(r['reported'])
            if value == rounded(n, r['aug28']):
                matches.append(value - rounded(n, r['sep30']))
        self.assertEqual((len(matches), sum(matches)), (22, 13710675))

    def test_truist_history(self):
        rows = records('truist-fixd.csv')
        self.assertEqual(len(set(x['period'] for x in rows)), 8)
        for col, series in [('end_close', [-1, -16, -14, 1, -16, 9, 173073, 2034513]),
                            ('prior_close', [0, 15])]:
            self.assertEqual([int(r['reported']) - rounded(int(r['shares']), r[col])
                              for r in rows[-len(series):]], series)
