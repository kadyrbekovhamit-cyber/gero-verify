# Wealthspire Advisors and the cost of matching by text

Compare rows 1,429 and 1,524 for CUSIP 464287200 in the [September 2025 filing](https://www.sec.gov/Archives/edgar/data/1646247/000164624725000006/0001646247-25-000006-index.htm). One is named iShares Core S&P 500 ETF, the other ISHARES TR. Both have 2,628,886 shares and $1,759,513,585. Their class descriptions differ. Every other reported field matches.

## Reproduction

Run `python3 check.py` for the offline checks. For the full comparison download the complete SEC submissions indicated by the 32 accession numbers in history.csv. Use https://www.sec.gov/Archives/edgar/data/1646247/ followed by the accession without hyphens, a slash and the accession with hyphens and the .txt suffix. Run `python3 check.py /path/to/filings`. The script verifies file hashes, groups the XML rows and checks the panel. The three focal tables were independently checked against SEC bulk records across all 5,079 rows. The [SEC submissions index](https://data.sec.gov/submissions/CIK0001646247.json) contained no holdings amendments through December 30, 2026.

The first pass compares every reported leaf field. The second omits nameOfIssuer and titleOfClass only. It preserves CUSIP, other identifiers if present, value, units, unit type, option status, discretion, other manager and all three voting fields. Pairs are within a single filing. Each group has one or two records. All 378 paired observations are non-option shares with sole discretion. The 378 observations cover 161 distinct CUSIPs. Ninety appear as pairs in all three reports.

| Quarter | Full matches | Additional matches | All pairs | USD for one copy of each pair | Matched on both sites |
| --- | ---: | ---: | ---: | ---: | ---: |
| [March](https://www.sec.gov/Archives/edgar/data/1646247/000164624725000004/0001646247-25-000004-index.htm) | 37 | 95 | 132 | 6,669,268,928 | 129 |
| [June](https://www.sec.gov/Archives/edgar/data/1646247/000164624725000005/0001646247-25-000005-index.htm) | 41 | 82 | 123 | 7,190,618,024 | 121 |
| [September](https://www.sec.gov/Archives/edgar/data/1646247/000164624725000006/0001646247-25-000006-index.htm) | 2 | 121 | 123 | 7,633,814,622 | 111 |

## Public observations on December 30, 2026

* The 13F for [March](https://the13f.com/filings/0001646247/q1-2025/), [June](https://the13f.com/filings/0001646247/q2-2025/) and [September](https://the13f.com/filings/0001646247/q3-2025/).
* Disclosery for [March](https://disclosery.com/funds/wealthspire-advisors-llc-1646247/2025q1), [June](https://disclosery.com/funds/wealthspire-advisors-llc-1646247/2025q2) and [September](https://disclosery.com/funds/wealthspire-advisors-llc-1646247/2025q3).

Match CUSIP on The 13F and its ticker to Disclosery's share table, normalizing dots to hyphens. The 361 matched quarter-ticker observations are unique within each quarter. In every case The 13F shows one row quantity and Disclosery shows the sum. The other 17 observations lack a two-site match in the inspected tables. Blank cells mean unverified. The CSV is a dated snapshot. The sites already publish their counts and the check makes no claim to priority.

September has $6,713,669 in exact repeats and a further $7,627,100,953 in pairs with text differences. The full $19,125,610,520 agrees with the cover. Counting each pair once yields $11,491,795,898. These are alternative treatments of the reported table. A matching pair alone cannot establish whether two distinct account groups were intended. No estimate of financial losses, actual holdings or trading is made. Quarter-end balances should not be added across dates.
