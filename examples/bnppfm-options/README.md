# When 50 and 5,000 refer to the same 3M call

BNP Paribas Financial Markets, [CIK 1166588](https://data.sec.gov/submissions/CIK0001166588.json). Snapshot checked 29 December 2026. This study follows one filing identifier across names. It does not combine affiliated managers.

[September 2026 table](https://www.sec.gov/Archives/edgar/data/1166588/000116658826000012/xslForm13F_X02/PBI13F09302026.xml), filed November 12. Row numbers start at the first holding. All 14,713 put/call entries have SH in column 5. The three column 8 counts sum to exactly 100 times that amount on each row. The sums of the two quantity fields are 4,755,695 and 475,569,500. Row 10 shows 50, $820,750 and 0 / 5,000 / 0. Row 9 shows 1,196,235 shares valued at $196,361,975. Both values are consistent with a $164.15 underlying price using 5,000 shares on row 10.

[Form 13F, Special Instruction 10](https://www.sec.gov/about/forms/form13f.pdf#page=7) calls for reporting in terms of the underlying security in both columns when populated. Column 8 may be omitted for calls. Here the filer populated it for all 6,973 calls and 7,740 puts. Row 23, a 3M put, shows 93 against 9,300 and $1,526,595, again consistent with $164.15 times the larger count. One plausible explanation is a contract count in column 5 and underlying units in column 8. Only the preparer can confirm. Column 8 is a reporting field and does not establish exercisable votes. The $97,121,844,276 sum of filed option-row values measures neither loss nor correction size. No inference about premiums, net exposure, portfolio accounting or intent.

## Checking the quantities

For 11,113 rows there is exactly one positive-quantity non-option SH entry with the same CUSIP. Test whether both values could be rounded to the nearest dollar from a common price. With option quantity q, value v, comparison quantity n, value w and multiplier m, require

    2 * abs(n*v - m*q*w) <= n + m*q

All 11,113 pairs pass with m=100 and none with m=1. The 3,600 remaining rows enter only the column comparison. A reference entry can be reused. These are internal consistency tests, not independent market-price observations.

## Time series

* 115 submissions, including 15 amendments, spanning 100 quarterly periods from December 2001 to September 2026. Each restatement replaces the earlier table for that period. New-holdings amendments append. See history.csv for every version, quarters.csv for the resulting quarterly counts.
* March 2018 had equal quantities in all 5,425 marked rows. June 2018 had a 100-fold ratio in all 5,967. Across the next series from June 2018 through September 2026 inclusive, 270,533 of 270,539 rows have that ratio. All six others have ratios of 110 or 150. Adjusted deliverables exist, e.g. [OCC memo 56054](https://infomemo.theocc.com/infomemos?number=56054) on Itaú in March 2025. No series-level match is claimed. The older Microsoft exception in exceptions.csv is outside this series.
* December 2023 has one original and two restatements. All three have 7,602 rows at 100x. The index shows no later amendment removing the pattern through the snapshot. This says nothing about private remediation.
* Only explicit put/call entries are counted. 51 older text filings are screened for standalone markers in the table area with a numeric quantity and three trailing voting counts. The older format is less uniform. Absence of a marker cannot establish absence of options. The 64 XML documents use putCall. Zero quantity is separate. No dollar values are aggregated across periods. Counts can repeat holdings over time.

## Replay with standard Python 3

Run `python3 -B -m unittest -v test_audit` here for the offline tests. latest.csv includes the raw quantity, value and voting fields plus comparison row references. For full reconstruction download the SEC submission URLs in sources.csv under their accession numbers with .txt suffix, observing [SEC fair access](https://www.sec.gov/os/accessing-edgar-data) with an identifying user agent. In a copy, run `python3 -B audit.py /path/to/submissions`, compare generated CSVs including SHA-256 hashes with the originals and rerun tests. The script expects this fixed snapshot. Text exceptions use physical file lines and XML exceptions use one-based table rows.
