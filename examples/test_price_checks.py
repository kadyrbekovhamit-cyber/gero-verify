import unittest
from xml.etree.ElementTree import fromstring

from price_checks import CASES, evaluate, rounded


class PriceChecks(unittest.TestCase):
    def test_round_once(self):
        self.assertEqual(rounded(3, '1.50'), 5)

    def test_prudential(self):
        rows = [(21725, 1590270), (296282, 21687842), (3835, 256715), (2400441, 256703161)]
        delta = 0
        for (n, value), case in zip(rows, CASES['pru'][:4]):
            self.assertEqual(value, rounded(n, case[6]))
            delta += value - rounded(n, case[4])
        self.assertEqual(delta, 9042585)

    def test_truist(self):
        self.assertEqual(56204648 - rounded(1312579, '42.82'), 15)
        self.assertEqual(56204648 - rounded(1312579, '41.27') +
                         637374 - rounded(7247, '73.88'), 2136479)

    def test_different_units(self):
        self.assertEqual(rounded(6991, '170.20'), 1189868)
        self.assertEqual(rounded(6991, '17.37'), 121434)

    def test_row_identity(self):
        xml = ('<infoTable xmlns="urn:example"><cusip>008492100</cusip>'
               '<value>1590270</value><shrsOrPrnAmt><sshPrnamt>21725</sshPrnamt>'
               '<sshPrnamtType>SH</sshPrnamtType></shrsOrPrnAmt>'
               '<otherManager>14</otherManager></infoTable>')
        case = CASES['pru'][0]
        self.assertEqual(evaluate(fromstring(xml), case)[5], 138823)
        for invalid in [xml.replace('>14<', '>3<'), xml.replace('>SH<', '>PRN<'),
                        xml.replace('<value>', '<putCall>Put</putCall><value>')]:
            with self.assertRaises(ValueError):
                evaluate(fromstring(invalid), case)
