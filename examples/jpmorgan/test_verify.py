import unittest
from decimal import Decimal
from verify import cents, run


class SessionChecks(unittest.TestCase):
    def test_nearest_cent(self):
        self.assertEqual(cents(Decimal("1.005")), Decimal("1.01"))

    def test_counts_and_differences(self):
        self.assertEqual(list(run()), [
            (281, 277, 0, 15, 0, -11812349498),
            (272, 265, 0, 15, 0, -5099747447),
            (274, 270, 0, 15, 0, -544680020),
        ])
