import unittest
from audit import D, FIRST, LAST, FACTOR, read, summarize, comparisons, consensus, rounded


class OFITest(unittest.TestCase):
    def test_history(self):
        forms = read("manifest.csv")
        self.assertEqual(len(forms), 14)
        self.assertEqual({r["form"] for r in forms}, {"13F-HR"})
        self.assertNotIn("20240930", {r["period"] for r in forms})
        for entry in forms:
            rows = [r for r in read("positions.csv") if r["period"] == entry["period"]]
            stats = summarize(rows)
            self.assertEqual(stats["rows"], int(entry["cover_rows"]))
            if entry["period"] == FIRST:
                self.assertEqual(stats["shares"], int(entry["cover_value"]))
                self.assertEqual(stats["value"], 19340444)
                self.assertTrue(all(r["sole"] == r["shares"] for r in rows))
            else:
                self.assertEqual(stats["value"], int(entry["cover_value"]))
                self.assertEqual(stats["copies"], len(rows))

    def test_authority(self):
        rows = [r for r in read("positions.csv") if r["period"] != FIRST]
        self.assertEqual((len(rows), summarize(rows)["above"]), (4131, 3933))
        self.assertTrue(all(r["shared"] == r["none"] == "0" and r["type"] == "SH" and not r["option"] for r in rows))

    def test_identifier(self):
        names = {r["name"] for r in read("positions.csv") if r["period"] == FIRST and r["cusip"] == "808513105"}
        self.assertEqual(names, {"CHARLES SCHWAB CORP", "EDWARDS LIFESCIENCES CORP"})

    def test_aggregation(self):
        self.assertIsNone(consensus({"a":{3},"b":{3},"c":{2,3}}))
        self.assertIsNone(consensus(dict(enumerate([{3}]*3+[{4}]*3))))
        self.assertEqual(consensus(dict(enumerate([{3}]*3+[{4},{2,4}]))), (3,3))
        self.assertEqual(rounded(D("1.50")), 2)

    def test_reversed(self):
        sample = [(int(r["shares"]), int(r["value"]), p) for r,p,_ in comparisons() if r["period"]==FIRST]
        self.assertEqual(len(sample),87)
        self.assertEqual(sum(rounded(v*p)==n for n,v,p in sample),82)
        self.assertEqual(sum(rounded(n*p)==v for n,v,p in sample),0)

    def test_prices(self):
        sample = [(int(r["shares"])*p, int(r["value"]), n) for r,p,n in comparisons() if r["period"]==LAST]
        self.assertEqual(len(sample),346)
        matches=[(b,v,n) for b,v,n in sample if rounded(b/FACTOR)==v]
        self.assertEqual((len(matches),sum(n>=10 for b,v,n in matches)), (135,127))
        self.assertEqual(sum(b-v for b,v,n in matches), D("124191834.43"))
        self.assertEqual(sum(rounded(b)==v for b,v,n in sample),32)
        self.assertFalse(any(rounded(b)==v for b,v,n in matches))


if __name__ == "__main__":
    unittest.main()
