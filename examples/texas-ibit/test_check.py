import unittest
from collections import Counter
from check import compare, ledger, reconcile


class TexasTest(unittest.TestCase):
    def test_market_value_and_thousands_scenario_in_cents(self):
        rows = ledger('marks.csv')
        self.assertEqual([r['period'] for r in rows],
                         ['2025-12-31', '2026-03-31', '2026-06-30', '2026-09-30'])
        calculated = [compare(int(r['shares']), int(r['field']), int(r['close_cents'])) for r in rows]
        self.assertEqual([r[0] for r in calculated], [982295460, 760116648, 658622676, 936593496])
        self.assertEqual([r[2] for r in calculated], [-4540, -83352, -101577324, 176393496])
        self.assertEqual(calculated[-1][1], 935833296)

    def test_exact_repeat(self):
        reconcile(Counter(['x', 'x']), Counter(['x', 'x', 'ibit']), 'ibit')

    def test_missing_repeat(self):
        with self.assertRaises(ValueError):
            reconcile(Counter(['x', 'x']), Counter(['x', 'ibit']), 'ibit')

    def test_changed_row(self):
        with self.assertRaises(ValueError):
            reconcile(Counter(['x']), Counter(['y', 'ibit']), 'ibit')

    def test_ledger(self):
        from check import history_checks
        self.assertEqual(history_checks(), (48, 11, 8))
