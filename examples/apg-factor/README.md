# APG Asset Management N.V. • September 30, 2026

Can a number derived from Apple reproduce values for unrelated securities? In this [combination report](https://www.sec.gov/Archives/edgar/data/1434819/000143481926000009/xslForm13F_X02/primary_doc.xml), the 489 rows sum to the cover total of $39,041,983,174. This audit covers just that table. It does not aggregate other managers’ reports.

## A reproducible pattern

Apple’s September 30 close was $333.02. Multiply by 6,366,380 shares and divide by the filed 1,866,559,728. Rounded to five decimal places, the result is **1.13585**. Divide each comparison amount by this number and round to the nearest whole dollar. The result matches **447 of 488 other rows**. This is an exploratory reconstruction on the same quarter, not a prediction of an unseen filing.

| Matched subset | Rows | Comparison less filed |
|---|---:|---:|
| Including Apple | 448 | $5,124,034,751.47 |
| Excluding Apple | 447 | $4,870,462,611.87 |
| At least ten agreeing managers | 426 | $4,862,593,649.43 |
| Independent close checks | 11 | $1,283,617,910.96 |

These subsets overlap. Do not add them. On the 448 matches, the amounts are $42,842,361,905.47 versus $37,718,327,154. The difference is a **peer benchmark**, not a realized loss, a restated filing, or a pension asset adjustment. The arithmetic cannot establish which currency or process was used. [SEC staff guidance](https://www.sec.gov/rules-regulations/staff-guidance/frequently-asked-questions-about-form-13f) describes reporting to the nearest US dollar.

## Replication

Run with Python 3.10+ from this directory.

    python3 -m unittest
    python3 check.py
    python3 check.py /path/to/submissions

The last command additionally reads 21 full EDGAR text submissions saved as accession-number.txt. See inputs.csv for URLs and SHA-256 hashes. No network calls are made. The first two commands use the supplied extracts. Keep assertion checks enabled.

* sample.csv holds all APG rows. refs.csv contains 41,785 non-option SH rows of 1,000 or more shares with positive value and matching CUSIP from a convenience sample of 20 other filers. For each filer we used the latest locally available September table in the scan. These are not necessarily independent pricing feeds. This is not a complete EDGAR sample.
* Within each CUSIP, divide reported value by shares and round to cents. Each filer gets at most one vote and abstains if its eligible rows disagree. Require at least three votes for one price and a strict majority of non-abstainers. Four securities fail the rule. Of the 485 accepted, 37 do not match the factor test. No adjustment is assigned to any of these 41 rows.
* closes.csv is the September slice of the 15-stock close panel from [GERO Verify PR 7](https://github.com/kadyrbekovhamit-cyber/gero-verify/pull/7). Eleven appear in this table. All eleven peer prices match the unadjusted Close field, including Apple. The script uses stored price observations and does not refresh those websites. Other peer prices are estimates.
* Each comparison amount is APG shares times the peer price. The factor only selects exact matches. The difference is computed directly from shares, prices and filed values without extrapolating the multiplier to the entire portfolio.

Other filings, revisions and market-data corrections may change a future replication. This snapshot is anchored to accession 0001434819-26-000009, filed November 12, 2026.
