# One IBIT value across three quarter ends

Texas Treasury Safekeeping Trust Company (TTSTC, CIK 1176347) reported 197,844 shares of the iShares Bitcoin Trust ETF (CUSIP 46438F101). The March 2026 amendment, June filing and September filing all contain 7602 in the value field.

| Period end | Field | Price | Shares × price | Market value less field × 1,000 |
|---|---:|---:|---:|---:|
| Dec 2025 | 9823 | $49.65 | $9,822,954.60 | −$45.40 |
| Mar 2026 | 7602 | $38.42 | $7,601,166.48 | −$833.52 |
| Jun 2026 | 7602 | $33.29 | $6,586,226.76 | −$1,015,773.24 |
| Sep 2026 | 7602 | $47.34 | $9,365,934.96 | +$1,763,934.96 |

The [SEC instructions](https://www.sec.gov/rules-regulations/staff-guidance/frequently-asked-questions-about-form-13f) call for dollars for these filings. At face value the September difference is $9,358,332.96. Multiplying by 1,000 is a sensitivity test. [FilingExplorer](https://www.filingexplorer.com/form13f-holding/46438F101/0001176347?period_of_report=2026-03-31) displayed $7,602,000 for September. Either way the market value changes. This does not establish a loss, a trade or an error in internal accounts.

Prices are fixed inputs in marks.csv. December is a comparison price implied by another manager's non-option 13F rows, rounded to cents. The other three sources quote IBIT closes. [CryptoSlate](https://cryptoslate.com/texas-refuses-to-sell-as-its-10-million-bitcoin-bet-sinks-to-6-6-million/) had already noted the March and June repetition and discussed NAV. Market close and NAV can differ.

## Two amendments, each adding a single row

On July 24, 2026 the December and March amendments carried NEW HOLDINGS. Each repeats every original row and adds IBIT. [SEC staff FAQ 58c](https://www.sec.gov/rules-regulations/staff-guidance/frequently-asked-questions-about-form-13f) describes a supplement containing just the added holdings. The following are raw field sums, before any unit adjustment.

| Period | Original | Amendment alone | Both combined |
|---|---:|---:|---:|
| Dec 2025 | 757,966 | 767,789 | 1,525,755 |
| Mar 2026 | 620,149 | 627,751 | 1,247,900 |

The combined figures match historical totals displayed by [GO Insider](https://goinsider.kr/en/entity/texas-treasury-safekeeping-trust) and [Stockysis](https://www.stockysis.com/portfolio/investors/texas-treasury-safekeeping-trust-co-1176347). This match cannot establish either site's implementation. Do not apply a general latest-table-only rule to supplemental filings.

## Older summary fields

[March 2023](https://www.sec.gov/Archives/edgar/data/1176347/000117634723000002/0001176347-23-000002.txt) has eight rows. The summary value of 6,296,571 exactly equals the share count. The values sum to 380,693. [June 2024](https://www.sec.gov/Archives/edgar/data/1176347/000117634724000003/0001176347-24-000003.txt) shows 2,538,214 against 2,585,541 in the rows. The former also equals the rounded result of dividing the share count of 25,382,135 by ten. These are numerical relationships only.

The [SEC index](https://data.sec.gov/submissions/CIK0001176347.json) checked December 29, 2026 includes 90 Form 13F records from June 2002 through September 2026. There are 37 notices and 53 reports including six amendments. The 48 XML submissions include 11 count mismatches and eight value-sum differences. The sets overlap, include superseded filings and can include small rounding differences. Use the filed units for each period. The five earlier text or PDF tables were reviewed separately and are excluded from the XML counts. The ledger records the 2011 PDF summary and the value column in its seven visible rows.

## Reproduce with Python 3.10+

    python3 -m unittest
    python3 check.py
    python3 check.py /path/to/six /path/to/xml-submissions

The first two commands run offline. The last takes local copies of the complete .txt submissions linked in filings.csv and the 48 XML-bearing .txt submissions from history.csv (original, NEW HOLDINGS or RESTATEMENT). Both directories can be the same. Keep the accession numbers as filenames. This validates hashes, recomputes totals, compares nested row fields with multiplicity, and checks both historical share-count relationships. The script does not fetch prices or archived web pages.
