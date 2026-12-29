import unittest
from collections import defaultdict
from audit import read, nearest, separated, summarize, consensus
from lists import triples


class TestSG(unittest.TestCase):
    def test_rounding_boundaries(self):
        self.assertFalse(separated(10, 10, 10, 11))  # endpoints touch
        self.assertTrue(separated(10, 10, 10, 12))
        self.assertEqual(nearest(50000, 100000), 1)
        self.assertEqual(nearest(49999, 100000), 0)

    def test_panel(self):
        self.assertEqual(consensus({1:{5}, 2:{5}, 3:{5, 6}}), (None, 0))
        self.assertEqual(consensus({1:{5}, 2:{5}, 3:{5}}), (5, 3))

    def test_lists_and_ambiguity(self):
        a = '037833 10 0 *\nAPPLE INC\nCOM\n037833 90 0\nAPPLE INC\nCALL\n'
        b = '037833 95 0\nAPPLE INC\nPUT\n'
        self.assertEqual(triples([a, b])['037833950'], ['037833100','Put',1,2])
        self.assertFalse(triples([a,b,a,b]))
        self.assertFalse(triples([a,b.replace('APPLE','OTHER')]))

    def test_inventory(self):
        h = read('filings.csv')
        self.assertEqual(len(set(r['accession'] for r in h)), 94)
        self.assertEqual(len(set(r['period'] for r in h)), 87)
        self.assertEqual(sum(r['form'].endswith('/A') for r in h), 7)
        self.assertEqual(max(r['filed'] for r in h if r['form'].endswith('/A')), '2017-02-08')
        xml = [r for r in read('history.csv') if r['format']=='xml']
        self.assertEqual(len(xml),54)
        self.assertEqual([r['accession'] for r in xml if r['cover'] != r['sum'] or r['declared'] != r['rows']],
                         ['0001313360-16-000015','0001313360-13-000016','0001313360-13-000014'])

    def test_apple_history(self):
        groups = defaultdict(list)
        for r in read('apple.csv'):
            groups[r['accession']].append(r)
        periods, checked = set(), 0
        for rows in groups.values():
            stock = [r for r in rows if r['code']=='037833100']
            for r in rows:
                if r['side'] not in ('Call', 'Put'):
                    continue
                s, = stock
                self.assertTrue(separated(int(r['quantity']), int(r['filed_value']),
                                          int(s['quantity']), int(s['filed_value'])))
                self.assertEqual(r['code'], {'Put':'037833950','Call':'037833900'}[r['side']])
                periods.add(r['period'])
                checked += 1
        self.assertEqual((len(periods),checked), (76,158))

    def test_independent_close(self):
        rows = [r for r in read('rows.csv.gz') if r['period']=='2026-06-30' and r['example']=='AAPL']
        self.assertEqual([(int(r['row']), int(r['quantity'])*28936, int(r['filed_value'])) for r in rows],
                         [(511,670124483600,6701245),(1359,52579605600,16360),(1529,50302342400,17179)])
        self.assertEqual(nearest(670124483600,100000),6701245)

    def test_aggregates(self):
        q = summarize(read('rows.csv.gz'))
        self.assertEqual(len(q),60)
        for k, expected in {'Call':(3543,3421,1236,0,0,3330,3330),
                            'Put':(2724,2614,974,0,0,2562,2562),
                            'SH':(39189,0,15505,15464,0,0,0),
                            'PRN':(1227,0,0,0,0,0,0)}.items():
            group = [r for r in q if r[1]==k]
            self.assertEqual(tuple(sum(r[i] for r in group) for i in (2,4,5,6,7,10,11)), expected)
        self.assertEqual(sum(r[3] for r in q if r[0]=='2026-06-30'),178734950)
