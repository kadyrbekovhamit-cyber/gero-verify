import unittest
import xml.etree.ElementTree as ET

from state_street import dollars, position


class FilingChecks(unittest.TestCase):
    def test_round_half_up(self):
        self.assertEqual(dollars(5, "10.10"), 51)

    def test_september(self):
        self.assertEqual(234355573846 - dollars(1025075347, "228.38"), 248866098)

    def test_options_and_duplicates(self):
        row = "<r><cusip>x</cusip><sshPrnamt>5</sshPrnamt><sshPrnamtType>SH</sshPrnamtType><value>10</value></r>"
        option = row.replace("</r>", "<putCall>Call</putCall></r>")
        table = ET.fromstring("<t>" + option + row + "</t>")
        self.assertEqual(position(table, "x"), (2, 5, 10))
        table.append(ET.fromstring(row))
        with self.assertRaises(ValueError):
            position(table, "x")
