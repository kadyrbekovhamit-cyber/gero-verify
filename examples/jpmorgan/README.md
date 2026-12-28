# Which closing session fits JPMorgan Chase’s 13F?

This is an independent comparison of reported positions with two public closing prices. The issuer of the filing is JPMorgan Chase & Co., CIK 19617. The comparison cannot establish the valuations in customer accounts, the cause of any difference or a financial loss.

## Replay the 2026 result

Run from this directory using Python 3.10 or newer. No third-party packages are required.

    python3 verify.py
    python3 -m unittest discover

For a source-level replay, download the full EDGAR text submissions for [March](https://www.sec.gov/Archives/edgar/data/19617/000001961726000225/0000019617-26-000225.txt), [June](https://www.sec.gov/Archives/edgar/data/19617/000001961726000325/0000019617-26-000325.txt) and [September](https://www.sec.gov/Archives/edgar/data/19617/000001961726000404/0000019617-26-000404.txt). Retain their original filenames and raw bytes.

    python3 verify.py /path/to/files

The optional replay checks SHA-256, reporting date, row count, column sum and all selected rows against the submissions. The offline replay checks the supplied [rows](rows.csv) against the [closing prices](closes.csv). Price histories are external inputs. Yahoo Finance Close and ChartExchange agreed to the cent for all 90 inputs in these three comparisons. Use the unadjusted close on the stated date.

We used 15 securities with available histories from an earlier cross-manager screen. The sample is exploratory. Include all non-option SH rows in each selected CUSIP with at least 10,000 shares. Round filed dollars divided by shares to the nearest cent, half up. Compare this result to the previous and final trading sessions separately. The exception count includes all rows that missed the previous session. No portfolio totals are estimated.

|Period|Rows|Previous|Final|Median matches, previous / final|Filed less shares × final close, USD|
|---|---:|---:|---:|---:|---:|
|March 2026|281|277|0|15 / 0|−11,812,349,498|
|June 2026|272|265|0|15 / 0|−5,099,747,447|
|September 2026|274|270|0|15 / 0|−544,680,020|

The median is taken over unrounded ratios for one security within one quarter, then rounded to cents. The dollar comparison rounds each shares-times-close amount to the nearest dollar before subtraction. It includes all sampled rows. These are snapshots of changing positions. Do not add across periods.

## Historical screening ledger

[filings.csv](filings.csv) lists 111 original reports and 18 amendments indexed for CIK 19617 in [SEC submissions](https://data.sec.gov/submissions/CIK0000019617.json) through December 28, 2026. Every file has a source and digest. Quarterly screens span March 1999 to September 2026. The 2026 replay above is separate from these historical screening counts.

- Each row in the ledger is an individual submission. The screen uses one version per quarter. It takes the last XML restatement, otherwise the original. For the text filings it uses the replacement tables for March 2000 and December 2008. Supplemental filings are shown separately and never stacked. This convention does not reconstruct consolidated positions.
- The March 2026 original had 378 entries versus 33,063 on its cover. The same-day restatement had 33,063 entries and reconciled to its cover. The script uses the replacement. The September 2020 restatement retains the earlier price pattern.
- Earlier text layouts, eight-character CUSIP prefixes, renamed issuers, changing identifiers, fractional prices and corporate actions limit historical comparability. The 15 current CUSIPs were used where identifiable, restricted to rows with usable share and price inputs. Earlier issuer history includes the predecessor filer's records. Historical closes use Yahoo Finance Close with subsequent splits reversed where available. Quarter-end means the last trading session of the calendar quarter.
- For reports filed before January 3, 2023, the comparison allows a $500 rounding interval around each amount in thousands. Both prices can qualify. Later filings use the dollar rule in [SEC FAQ 36](https://www.sec.gov/rules-regulations/staff-guidance/frequently-asked-questions-about-form-13f). The December 2022 report filed in February 2023 has a separate apparent unit issue. We keep the as-filed test and do not use it to infer timing.
- The ledger screens prices, without certifying every historical cover total. A row count can differ from a cover entry. Earlier standalone previous-session signals occurred in September 2017, June 2019 and September 2020. Only the 2026 sample was checked against both price sources for every input.
