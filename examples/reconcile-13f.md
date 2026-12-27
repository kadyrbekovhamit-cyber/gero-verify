# Comparing a Form 13F summary with its information table

Use complete EDGAR text submissions with one cover and one XML table in whole dollars. The [snapshot manifest](pnc-snapshots.json) provides each SEC source URL, local filename, SHA-256 and expected output. Download a submission from its URL under the corresponding filename. From the repository root run

```sh
python3 -B -m unittest discover -s examples -p test_reconcile_13f.py
python3 -B examples/reconcile_13f.py 2026-06-30.txt
python3 -B examples/reconcile_13f.py 2026-09-30.txt --compare 7298 765.85
```

The script checks row counts and sums every Column 4 value. The [SEC instructions](https://www.sec.gov/files/form13f.pdf) define the summary total and distinguish two kinds of shared discretion. For each OTR row, the script looks for one unused DFND row with the same remaining XML fields, including voting authority and manager. It ignores indentation and trims surrounding whitespace. A row match cannot determine economic ownership.

- gap = table sum minus the reported summary.
- one_side = sum of matched OTR values, counting each matched pair once.
- residual = gap minus one_side. This is a diagnostic. The filed rows remain intact.

For PNC, use the December 2023 restatement (-A) and the 11 subsequent quarters through September 2026. The original December filing is included separately for comparison. Across 199,663 rows all 44,233 OTR entries matched. Four quarters have zero residual and four more are within 39 dollars. In June 2026 the gap and matched amount both equal $17,474,168,030.

In September 2026 the raw gap is $7,444,439,880 and the residual is −$9,999,997,687. The optional comparison uses a one-based row number. For IVV (464287200), 13,094,483 shares at $765.85 imply $10,028,409,806 after rounding, exactly $10 billion above the filed value. Two other rows for the same CUSIP show 37,094 shares valued at $28,408,440 and 786,006 at $601,962,695. Both fit this price. Applying the difference only as a sensitivity test leaves $2,313 unexplained. The calculations say nothing about customer balances or actual losses.

[Disclosery](https://disclosery.com/filings/0001193125-26-450808) shows the September totals and [The 13F](https://the13f.com/filings/0000713676/q3-2026/) highlights IVV. This example tests the pattern across quarters. No claim of priority.
