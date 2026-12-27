import unittest
from sale_overage import audit, HEADERS


def page(*pairs):
    headers = ''.join(f'<th>{h}</th>' for h in HEADERS)
    rows = ''.join(f'<tr><td>7/2/2013</td><td>Redacted<br>\nName</td>'
                   f'<td>07261820005</td><td></td><td>Buyer</td>'
                   f'<td>{price}</td><td>{extra}</td><td>YES</td></tr>'
                   for price, extra in pairs)
    return f'<table><tr>{headers}</tr>{rows}</table>'


class Check(unittest.TestCase):
    def test_douglas(self):
        report = audit(page(('$1,900.00', '$14,826.36')))
        self.assertEqual(report['flags'], [
            dict(date='7/2/2013', parcel='07261820005', price='$1,900.00',
                 overage='$14,826.36', claimed='YES', difference_usd='12926.36')])

    def test_boundaries(self):
        report = audit(page(('$5.00', '$5.00'), ('$6.00', '$5.99'),
                            ('$1.00', 'NONE'), ('$4.99', '$5.00')))
        self.assertEqual((report['rows'], report['compared'], report['missing']), (4, 3, 1))
        self.assertEqual([f['difference_usd'] for f in report['flags']], ['0.01'])

    def test_bad_input(self):
        good = page(('$1.00', '$2.00'))
        for text in (good + good, good.replace('Overage', 'Other'),
                     good.replace('<td>Buyer</td>', ''), good.replace('$1.00', '$1,00')):
            with self.subTest(text=text), self.assertRaises(ValueError):
                audit(text)
