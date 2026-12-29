import unittest
from collections import Counter
from reconcile import addition, replay


class TestAmendments(unittest.TestCase):
    def test_totals(self):
        self.assertEqual(replay(), (3738746102362, 1246388545549, 2492357556813))

    def test_counts_repeated_rows(self):
        with self.assertRaises(ValueError):
            addition(Counter({'a': 2}), Counter({'a': 1, 'b': 1}))

    def test_rejects_replacement(self):
        with self.assertRaises(ValueError):
            addition(Counter(['x']), Counter(['y', 'z']))

    def test_adjacent_quarters(self):
        from comparison import compare
        self.assertEqual(compare(), ([1134780996254, 2492357556813, 0], 572651, -243801585))
