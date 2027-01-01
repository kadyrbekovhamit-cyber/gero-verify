# Cape Cod Five filed the same 305 rows for all four quarters of 2025

[SEC index for CIK 1054646](https://data.sec.gov/submissions/CIK0001054646.json) checked January 1, 2027. All 305 ordered entries have the same issuer, class, identifier, amount, quantity, discretion and voting fields in each of four separate information tables. There are 189 distinct identifiers. Each table adds to $1,092,018,428.

| Report date | Summary count | Summary value | Summary minus rows |
| --- | ---: | ---: | ---: |
| [March 31](https://www.sec.gov/Archives/edgar/data/1054646/000105464625000007/0001054646-25-000007-index.htm) | 305 | $1,092,018 | −$1,090,926,410 |
| [June 30](https://www.sec.gov/Archives/edgar/data/1054646/000105464625000008/0001054646-25-000008-index.htm) | 295 | $10,550,877,941 | $9,458,859,513 |
| [September 30](https://www.sec.gov/Archives/edgar/data/1054646/000105464625000009/0001054646-25-000009-index.htm) | 295 | $10,550,877,941 | $9,458,859,513 |
| [December 31](https://www.sec.gov/Archives/edgar/data/1054646/000105464626000001/0001054646-26-000001-index.htm) | 305 | $1,092,018,428 | $0 |

Quarterly snapshots cannot be added to estimate losses. December reconciles internally. That check misses the repeated table. [13f.info](https://13f.info/manager/0001054646-cape-cod-five-cents-savings-bank) already displays recurring totals. Its four 2025 datasets were identical when accessed. Grouping 194 records by identifier reproduced the filed share quantities for all 189 identifiers. We make no claim of priority.

## Which date fits?

The [September 2024 restatement](https://www.sec.gov/Archives/edgar/data/1054646/000105464625000001/0001054646-25-000001-index.htm) matches 304 entries exactly. Only the 652-share WEC entry changes from $62,709 to $62,000. December 2024 matches 303. All 305 sets of non-value fields recur across these six quarters.

We divided each reported amount by quantity, then compared against six quarter-end closing prices. The main test uses 294 entries with 181 identifiers mapped to symbols via [13f.info](https://13f.info/data/13f/000105464626000001). We count an entry when the absolute percentage difference is at most 0.1%. Each entry counts once, regardless of size. Several entries can describe the same security.

| Date | Market matches / 294 | Other managers' median matches / 292 |
| --- | ---: | ---: |
| Sep 2024 | 290 | 290 |
| Dec 2024 | 8 | 8 |
| Mar 2025 | 4 | 4 |
| Jun 2025 | 2 | 2 |
| Sep 2025 | 4 | 4 |
| Dec 2025 | 4 | 4 |

The 290 September market matches cover 179 identifiers and $1,081,735,781 of filed value. Tightening the threshold to 0.01% leaves 289. Rows 88, 198, 247 and 304 miss the 0.1% threshold. The date was selected after observing the restatement. This is a descriptive test of the public data. It cannot establish the preparation process, actual holdings, account valuations or investment losses.

The 11 remaining entries stay outside the main test. Eight tested using issuer-name hypotheses for FTNT, QQQ, RTX, TGT and VRSN match September within 0.1%. Two London shares use indicative GBP conversion and differ by about 0.275%. The [Rosneft GDR listing was cancelled in 2022](https://limited.rosneft.com/Investors/Equity/Securities_information/). We leave that row unpriced. No domestic substitute was assumed.

## History and corrections

history.csv covers every 13F on this index, 77 original submissions and 7 amendments across 76 distinct period dates from December 2005 through September 2026. No 2025 amendment appeared. No report for December 2010 through June 2012 or March 2026 appeared under this CIK. We draw no conclusion about any filing obligation. The next two tables differ from 2025. June 2026 has a separate $831,850 difference and September 2026 balances.

The 28 legacy text filings use SH lines, with the first entry count and value total as printed when available. Some earlier summaries and footers conflict or contain malformed numbers. The earliest five have a footer count and no labeled summary value. The 56 XML submissions are compared by ordered leaf fields, preserving voting and discretion. All history values retain their filed units. Older reports used thousands of dollars. See [SEC instructions](https://www.sec.gov/files/form13f.pdf).

## Reproduce

1. Run python3 check.py from this directory. Supply a directory of original SEC submission files named by accession with .txt extension to check every hash and row directly. Source links are in history.csv.
2. In a working copy run python3 quotes.py /path/to/prices. inputs.csv identifies Yahoo Finance chart files, URLs and snapshot hashes. Use filenames without the prices/ prefix in that directory. Take the close field and restore then-current units using all subsequent split factors in each series through 2026. Some vendor factors reflect other corporate actions. Use [ChartExchange](https://chartexchange.com/symbol/nyse-plym/historical/) for PLYM because the current symbol history lacks those dates. The six closes are embedded. Vendor revisions can alter results. tested.csv stores percentage deviations, with blank values for unavailable observations.
3. Run python3 peers.py followed by the six [SEC archive paths](https://www.sec.gov/data-research/sec-markets-data/form-13f-data-sets) in archives.csv. Use only original 13F-HR share entries with no option marker, at least $10,000 and positive quantity. Keep the largest entry per other manager, date and identifier. Compare with the median only where at least 10 managers qualify. This parallel test uses filed units and a different subset. It depends on other managers' reporting accuracy.
