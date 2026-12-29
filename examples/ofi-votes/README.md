# Ofi Invest Asset Management • a check across columns of Form 13F

In 13 reports from June 2023 to September 2026, **every one of 4,131 rows** has the same number under Value and Sole voting authority. Every one differs from the share count. [SEC instructions, Column 8](https://www.sec.gov/about/forms/form13f.pdf#page=9) call for share counts. All entries here are SH, without put or call indicators. Shared and None are zero throughout. In 3,933 rows Sole exceeds the share count.

[Apple, September 2026](https://www.sec.gov/Archives/edgar/data/1977602/000197760226000009/xslForm13F_X02/Position13F_20260930.xml) illustrates the distinction. The filing shows 2,290,030 shares, a value of 675,146,752 and Sole of 675,146,752. A 13F describes authority. These figures cannot establish how many votes were cast. The data do not identify the underlying process, any change in the value of assets or any loss.

## Scope and replication

[EDGAR index](https://data.sec.gov/submissions/CIK0001977602.json), CIK 1977602, file 028-23244, checked December 29, 2026. All 14 available 13F reports are included. No 13F-HR/A appears. The index has no September 2024 13F. We draw no conclusion about filing obligations for that period.

From this directory, use Python 3.10 or later with assertions enabled.

    python3 -m unittest
    python3 audit.py
    python3 audit.py /path/to/edgar-text-files

The optional replay reads 44 original submissions named accession-number.txt, verifies SHA-256 and period, and checks both extracts. URLs are in manifest.csv and sources.csv. The first two commands use only local CSVs. positions.csv contains all 4,266 OFI positions. Row numbers are one-based, in the order of the submitted XML. We did not combine repeated CUSIPs. reference.csv contains matching comparator rows for March 2023 and September 2026 only.

## A different pattern in the first report

In [March 2023](https://www.sec.gov/Archives/edgar/data/1977602/000197760223000001/0001977602-23-000001.txt) the cover value of 2,367,010,174 equals the total of the share column. The value column sums to 19,340,444. Sole matches Shares. Using peer prices, 82 of 87 comparable rows reproduce the number under Shares to the nearest integer when treating the Value field as the quantity. Zero reproduce Value using the printed order. For Microsoft, 842,922 × $288.30 gives $243,014,412.60, which rounds to the reported share number 243,014,413.

Two issuer names, Charles Schwab and Edwards Lifesciences, appear with CUSIP 808513105 in rows 46 and 73. The [June report](https://www.sec.gov/Archives/edgar/data/1977602/000197760223000004/0001977602-23-000004.txt) uses 28176E108 for Edwards. The disputed March identifier is retained in the test and is one of the five misses.

## A separate price comparison

For the 371 rows of September 2026, 346 have a qualifying peer price. Multiplying shares by that price and rounding reproduces 32 values. Dividing first by 1.13585, the factor from [the separate APG check](https://github.com/kadyrbekovhamit-cyber/gero-verify/pull/11), reproduces 135 others. Of these, 127 have at least ten agreeing managers. The two sets are disjoint. The remaining 179 comparable rows match neither calculation. Another 25 lack a majority price. Adjacent five-decimal factors reproduce seven and five rows.

For the 135 matches only, the benchmark is $1,038,375,359.43 and the filed numbers sum to 914,183,525. The difference of $124,191,834.43 is conditional on the selection. It is neither a loss estimate nor a correction to the full table. We cannot identify the currency used from this comparison alone.

Prices are estimates from convenience samples of nine and twenty other managers respectively. We retain positive, non-option SH entries with at least 1,000 shares. For each CUSIP, divide value by shares and round to cents. Each manager has one vote or abstains if its eligible rows disagree. Require at least three votes and a strict majority of non-abstainers. September uses the Morgan Stanley restatement and includes both Canada Life tables, counting Canada Life as a single manager. That leaves one fewer quoted security than the exploratory sample with only its supplement. The 135 matches and their difference are unchanged. These are descriptive screens. No priority claim is made.
