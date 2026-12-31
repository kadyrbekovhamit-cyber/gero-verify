# Gallagher Fiduciary Advisors • 26 rows that pass a reverse price check

Review dated January 1, 2027. [March 2026 SEC filing](https://www.sec.gov/Archives/edgar/data/1527781/000152778126000002/0001527781-26-000002-index.htm) · [EDGAR filing index](https://data.sec.gov/submissions/CIK0001527781.json) · [SEC data sets](https://www.sec.gov/data-research/sec-markets-data/form-13f-data-sets)

The March table adds up to the cover total of $2,575,796,341. Its voting quantities also add up to the reported shares on all 362 rows. A check against independent prices finds a different pattern.

## A worked example

In row 338 for Vanguard Total Stock Market ETF (VTI), the filing shows 153,052,035 shares and $477,080. Dividing the second number by the first gives $0.00312 per share. Dividing the first by the second gives $320.8100004. The median implied price among 3,424 other managers is $320.8100255.

Row 337 adds another 4,506 shares of VTI. The filed total of 153,056,541 is also shown on [Disclosery](https://disclosery.com/filings/0001527781-26-000002) and [The 13F](https://the13f.com/filings/0001527781/q1-2026/). Reversing only row 338 would give 481,586 shares in all, between 481,663 in December and 481,191 in June. Nearby balances provide context only.

## Test and scope

Of 32 rows with investment discretion DFND, 26 show fewer dollars than shares. None of the 330 SOLE rows do. Each of those 26 has a distinct CUSIP and passes the reverse check with relative error below one part per million. Compare shares divided by value to the peer median, divide by that median and measure the absolute distance from one. At least 40 other filers contribute to every median. Matching that closely supports a field reversal hypothesis. The voting fields repeat the reported quantity, so any reconciliation also needs to account for voting authority.

[The 13F](https://the13f.com/filings/0001527781/q1-2026/) already highlights price deviations. Its 23 flagged CUSIPs correspond to $5,587,746 in suspect rows. FPE, IGLB and QUAL also pass the reverse test and had no such badge in the page we checked. The site groups some rows by CUSIP. We compare flags by identifier, not by row number. The site may change. We found no earlier account of this exact 26-row comparison in the sources reviewed and make no claim to priority.

| Measure | Dollars |
|---|---:|
| Reported value for 26 rows | 7,095,842 |
| Value if the two fields were reversed in those rows | 486,080,583 |
| Difference under that assumption | 478,984,741 |
| Hypothetical filing total | 3,054,781,082 |

These are sensitivity calculations. The filing alone cannot establish underlying holdings, how the data was prepared, fund valuation, trading activity or losses. A downstream system that prices the filed quantities independently can produce yet another total.

## History and a negative control

The SEC index for CIK 1527781 spans June 2011 through September 2026. We reviewed 10 notices, 52 original reports and three restatements for June 2015, December 2017 and December 2022. No March 2026 amendment appeared in the index reviewed. Subsequent reports cover different dates. We kept all 4,429 table rows across versions separate, including five in September 2022 despite a zero cover count. Values in the historical files are raw. Older forms used thousands of dollars. Avoid comparing unscaled totals across filing regimes.

None of the 26 identifiers occurs before 2023 in this history. In the [June 2025 filing](https://www.sec.gov/Archives/edgar/data/1527781/000108514625005267/0001085146-25-005267-index.htm), 26 rows also have fewer reported dollars than shares. They overlap 25 of the March identifiers, but zero pass the same reverse-price test. [The 13F also flags prices that quarter](https://the13f.com/filings/0001527781/q2-2025/). We do not extrapolate the March scenario to June 2025.

## Reproduce

Run `python3 check.py` offline with the Python standard library. [history.csv](history.csv) links to each filing. [rows.csv](rows.csv) contains the numeric extracts in SEC table order, numbered from one. [comparison.csv](comparison.csv) lists the 26 cases, share totals by quarter, manually reviewed site labels and price checks. [peers.csv](peers.csv) includes all rows for both test periods.

To regenerate the medians from the SEC, download the June–August 2025 and March–May 2026 Form 13F archives. Run `python3 peers.py june2025.zip march2026.zip > rebuilt.csv`, then `diff peers.csv rebuilt.csv`. This checks both full tables against SEC bulk data and uses one largest eligible position per other CIK per CUSIP in original 13F-HR reports for that quarter. Include SH rows without a put/call marker, positive quantities and values of at least $10,000. Medians are comparison points, not exchange quotes. The offline test does not query live websites.
