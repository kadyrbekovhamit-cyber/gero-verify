# Three implied Apple prices from two Corient tables

The [original](https://www.sec.gov/Archives/edgar/data/1948780/000117266126001311/0001172661-26-001311-index.htm) and [amended](https://www.sec.gov/Archives/edgar/data/1948780/000194878026000003/0001948780-26-000003-index.htm) Corient tables refer to December 31, 2025. Dividing dollars by shares gives different answers depending on the rows selected.

| Apple calculation | Reported USD | Shares | USD per share |
| --- | ---: | ---: | ---: |
| Original row 343 | 2,438,373,087 | 29,331,951 | 83.13 |
| Amendment | 2,992,209,103 | 11,001,858 | 271.97 |
| All non-option Apple share rows from both filings | 5,669,590,176 | 41,212,815 | 137.57 |

The median among 6,038 other reporting CIKs is $271.86. This is a consistency check on reported ratios, separate from market-price verification. The original contains several Apple entries. The combined calculation includes them all except the put option.

## What was already visible

[Trade Filings](https://tradefilings.com/manager/corient-private-wealth-lp/2025-q4) already flags Apple's $137.57 implied price and quotes a $271.86 median for its own sample of 193 filers. [InsiderFinance](https://www.insiderfinance.io/institutions/funds/corient-private-wealth-lp-1948780/2025-q4) shows 41,212,815 shares. [Disclosery](https://disclosery.com/funds/corient-private-wealth-lp-1948780/2025q4) flags the overlap and treats the NEW HOLDINGS amendment as a restatement. It and [The 13F](https://the13f.com/filings/0001948780/q4-2025/) show 11,001,858. Observed December 30, 2026. No priority claim.

## Testing the two versions

1. Retrieve all 20 holdings reports across 16 dates in the [SEC index](https://data.sec.gov/submissions/CIK0001948780.json). The [March 9 amendment](https://www.sec.gov/Archives/edgar/data/1948780/000194878026000003/0001948780-26-000003-index.htm) was the last for December 2025 as of the observation date. The two focal tables also matched the SEC bulk records field by field.
2. For every eligible original row, compare its reported USD per share to the one amended row with the same CUSIP. Require SH, no option, positive values and quantities. Select ratios differing by a factor of two or more. The filter yields 309 original rows across 309 different CUSIPs. The version comparison is row-level, not an inference that these rows represent the same accounts.
3. Independently benchmark each version against other managers. Use the SEC [December to February](https://www.sec.gov/files/structureddata/data/form-13f-data-sets/01dec2025-28feb2026_form13f.zip) and [March to May](https://www.sec.gov/files/structureddata/data/form-13f-data-sets/01mar2026-31may2026_form13f.zip) archives. Retain original 13F-HR reports for December 31, 2025, excluding Corient. For each CIK and CUSIP use the largest dollar row over $1,000 with a positive share count and no option. Ties keep the first row. Take the median of unrounded USD per share. Coverage ranges from 37 to 6,038 other CIKs.
4. All 309 original ratios differ from those medians by more than 40%. In the amendment 306 are within 2%. Banco Santander Chile, First Trust 33739E108 and Rivian remain outside that range. The 306 original entries total $17,646,095,195. This measures selected row values. It cannot establish a loss, a valuation adjustment, a price paid, or which field caused the discrepancy.

Run `python3 check.py` for offline tests. Supply a folder containing the complete submissions from history.csv named by accession with .txt suffix to `python3 check.py /path/to/folder` to verify hashes, table counts and sums and reproduce the selection. Run `python3 peers.py 01dec2025-28feb2026_form13f.zip 01mar2026-31may2026_form13f.zip` to verify all peer counts and medians. The ratios in medians.csv use full precision. Ratio is original divided by amended USD per share.
