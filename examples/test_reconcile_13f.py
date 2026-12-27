from unittest import TestCase
from xml.etree import ElementTree as ET
from reconcile_13f import price_check, reconcile


def line(code, manager=1, votes=10, value=20):
    return f"""<infoTable><cusip>TEST</cusip><value>{value}</value>
    <shrsOrPrnAmt><sshPrnamt>10</sshPrnamt><sshPrnamtType>SH</sshPrnamtType></shrsOrPrnAmt>
    <investmentDiscretion>{code}</investmentDiscretion><otherManager>{manager}</otherManager>
    <votingAuthority><Sole>{votes}</Sole><Shared>0</Shared><None>{10-votes}</None></votingAuthority>
    </infoTable>"""


def check(*items, total=20, count=None):
    n = len(items) if count is None else count
    cover = ET.fromstring(f'<cover><tableEntryTotal>{n}</tableEntryTotal>'
                          f'<tableValueTotal>{total}</tableValueTotal></cover>')
    table = ET.fromstring('<informationTable xmlns="urn:test">' + ''.join(items) + '</informationTable>')
    return reconcile(cover, table)


class TestReconcile(TestCase):
    def test_multiplicity(self):
        r = check(line('OTR'), line('OTR'), line('DFND'))
        self.assertEqual((r['pairs'], r['one_side'], r['gap'], r['residual']), (1, 20, 40, 20))

    def test_matching_fields(self):
        r = check(line('DFND'), line('OTR', votes=9), line('OTR', manager=2),
                  line('OTR', value=21), line('SOLE'))
        self.assertEqual((r['pairs'], r['table']), (0, 101))

    def test_balanced_report_stays_balanced(self):
        r = check(line('OTR'), line('DFND'), total=40)
        self.assertEqual((r['gap'], r['pairs'], r['residual']), (0, 1, -20))

    def test_bad_count(self):
        with self.assertRaises(ValueError):
            check(line('SOLE'), count=2)

    def test_round_to_dollars_and_exclude_options(self):
        row = ET.fromstring(line('DFND'))
        self.assertEqual(price_check(row, '2.05')['difference'], 1)
        ET.SubElement(row, 'putCall').text = 'Put'
        with self.assertRaises(ValueError):
            price_check(row, '2.05')
