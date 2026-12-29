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

## All 75 quarters since March 2008

Run `python3 timeline.py` here, optionally passing a directory of the 84 EDGAR text submissions named by accession as above. The manifest in history.csv covers APG Asset Management N.V., CIK 1434819, through December 29, 2026. [Index](https://data.sec.gov/submissions/CIK0001434819.json). Nine amendments are kept separately, including six marked as new holdings. We never add versions or quarterly portfolio values together. The 61,345 rows, including earlier versions, reconcile to their respective cover counts and sums. This does not validate their units.

For each filing we matched the same 15 identifiers as in closes.csv against positive share positions. There are 910 observations across 83 filings. One single-row supplement has no panel stock. In panel.csv, Close is the last session's Yahoo Finance Close, with subsequent stock splits reversed to reconstruct historical share units, rounded to cents. Historical vendor data can change. The unit column applies the [SEC filing-date rule](https://www.sec.gov/rules-regulations/staff-guidance/frequently-asked-questions-about-form-13f), thousands before January 3, 2023 and dollars thereafter. No assumption that all entries meet this rule is needed.

For each filing take the median of shares × close / (filed value × required unit). In 33 of 36 **original** quarterly filings from December 2017 through September 2026, the median falls within 0.01 of the last available [ECB USD per EUR](https://www.ecb.europa.eu/stats/eurofxref/eurofxref-hist.zip) on or before quarter end. The date range and tolerance are descriptive, chosen after inspection. The three exceptions are March 2020, December 2022 and September 2023. The March 2020 restatement brings the median to 1. September 2021 still has a median of 1.15895 after restatement. No amendment to September 2026 appears in this snapshot.

* December 2015, restated February 17, 2016. The original share counts changed. In the restatement, 11 of 12 control values equal the whole-dollar amount and Apple differs by one dollar. The required unit at that time was thousands.
* December 2022, filed February 14, 2023. All 12 controls match rounded thousands under the new dollar rule. The [cover](https://www.sec.gov/Archives/edgar/data/1434819/000143481923000002/xslForm13F_X02/primary_doc.xml) shows 52,600,180. [HoldingsIntel](https://www.holdingsintel.com/filers/0001434819/q4-2022) already shows the billion-scale amount.
* September 2026. Another fund used exactly 1.13585 USD per EUR in its [published exchange-rate table](https://dl.avl-investmentfonds.de/fds/LU1818626969-HALBJAHRBER-EN-20260930.pdf#page=88). The [ECB reference](https://www.ecb.europa.eu/stats/exchange/eurofxref/shared/pdf/2026/09/20260930.pdf) was 1.1355. These comparisons cannot identify APG's accounting process.

The scripts check the archived observations. They do not retrieve prices or measure trading costs, pension payments or fund net asset values. Source totals and some normalized figures predate this work. We make no priority claim.
