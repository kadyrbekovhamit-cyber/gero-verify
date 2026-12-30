# How eight June pairs affect two quarters of PBU share changes

PBU – The Pension Fund of Early Childhood & Youth Educators, [CIK 2103310](https://data.sec.gov/submissions/CIK0002103310.json). Snapshot on December 30, 2026. All six public 13F holdings filings under this CIK cover December 2025 to September 2026. Use the April 10 restatements for December and March in place of the originals. March retained the AbbVie pair and all share totals, while changing reported values. No June or September amendment appeared in that index.

The June 30 [filing](https://www.sec.gov/Archives/edgar/data/2103310/000210331026000010/0002103310-26-000010-index.htm) totals $4,422,202,755 across 132 entries. Eight pairs match in every XML leaf field including voting authority. Counting each exact row once gives 124 entries and $3,956,209,192. The $465,993,563 difference is a sensitivity calculation. Separate positions can have identical fields. Neither the intended quantities nor any trade, loss or accounting error can be established from this comparison.

| MSFT shares | March 31 | June 30 | September 30 | June change | September change |
|---|---:|---:|---:|---:|---:|
| Both rows | 746,276 | 1,028,078 | 545,360 | +37.76% | −46.95% |
| One copy | 746,276 | 514,039 | 545,360 | −31.12% | +6.09% |

Within each of the first 100 public InsiderFinance rows, match by CUSIP and require the all-row share change to match the displayed percentage within 0.005 percentage points. Exclude zero prior quantities and the September split-adjusted CRWD comparison. Among 97 June and 98 September matches, four and six respectively switch strictly between positive and negative. MSFT, V and GE do so twice. GOOG reaches zero change in September under one copy, outside the strict test. No split appeared for the eight paired tickers in the Yahoo Finance daily chart events over March 31 through September 30. The comparison measures reported counts only.

## Public observations

* [InsiderFinance June](https://www.insiderfinance.io/institutions/funds/pbu-the-pension-fund-of-early-childhood-and-youth-educators-2103310/2026-q2) and [September snapshot of its rolling page](https://www.insiderfinance.io/institutions/funds/pbu-the-pension-fund-of-early-childhood-and-youth-educators-2103310) supply IF_pct.
* [Disclosery June](https://disclosery.com/funds/pbu-the-pension-fund-of-early-childhood-youth-educators-2103310/2026q2) also shows combined quantities for the eight pairs. [FilingExplorer](https://www.filingexplorer.com/investment-manager/pbu-pension-fund-early-childhood-youth-educators/2026-q2) shows 1,028,078 MSFT in its summary and 514,039 at row level.
* The 13F shows one copy of each June pair. See [March](https://the13f.com/filings/0002103310/q1-2026/), [June](https://the13f.com/filings/0002103310/q2-2026/) and [September](https://the13f.com/filings/0002103310/q3-2026/). Single_pct is our calculation. Site outputs were already public. Their internal logic is unknown.

## Reproduce

Run `python3 check.py` with assertions enabled. The CSVs contain accession history with hashes and complete submission URLs, one-based repeated row numbers and the two comparison panels. Raw sums share amounts across non-option SH rows by CUSIP. Single first keeps one copy of each distinct XML row. Both use 100 × (current / previous − 1).

To rebuild from SEC files, save each complete submission under its original accession filename from history.csv and run `python3 check.py /path/to/submissions`. An optional second argument points to a folder of tab-delimited files, one per accession named ACCESSION.tsv, each including the header and corresponding INFOTABLE.tsv records from the [SEC datasets](https://www.sec.gov/data-research/sec-markets-data/form-13f-data-sets). The verifier checks all fields except accession and internal row ID as an unordered multiset. It does not refresh third-party sites.
