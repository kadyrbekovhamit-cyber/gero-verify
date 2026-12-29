# When a 13F amendment doubles the displayed NVIDIA position

Mizuho Securities USA, checked 29 December 2026. This is a comparison of public records and public displays. Neither the intended positions nor a loss can be established from this test.

## What the sites show

[InsiderFinance](https://www.insiderfinance.io/institutions/funds/mizuho-securities-usa-llc-812291) displays 3,951,200 NVIDIA shares in September. The [original table](https://www.sec.gov/Archives/edgar/data/812291/000106299326005832/xslForm13F_X02/form13fInfoTable.xml) and the [amended table](https://www.sec.gov/Archives/edgar/data/812291/000106299326006147/xslForm13F_X02/form13fInfoTable.xml) each report 1,975,600. The displayed count is twice either entry. [money.wiki](https://money.wiki/manager/mizuho-securities-usa) and [The 13F](https://the13f.com/filings/0000812291/2026-09-30/) show 1,975,600. [13f.info](https://13f.info/manager/0000812291-mizuho-securities-usa-llc) displays 6,303,174 in thousands excluding options for the November 17 filing. Tickerprofile displays a different figure at quarter-end prices, excluded from the exact total test.

| Period | Original | NEW HOLDINGS | Sum | InsiderFinance history |
|---|---:|---:|---:|---:|
| [June](https://www.insiderfinance.io/institutions/funds/mizuho-securities-usa-llc-812291/2026-q2) | 4,241,630,870 | 6,197,224,715 | 10,438,855,585 | 10,438,855,585 |
| September | 6,303,174,355 | 6,303,174,344 | 12,606,348,699 | 12,606,348,699 |

The exact totals come from the public chart data. September's rounded total is $12.61B including options. The share-only headline is $12.54B. Do not compare that narrower number to an all-in total.

The public tables showed 100 rows each. Match issuer plus class to a unique SEC CUSIP across the two versions, then sum by CUSIP and option side. June rank 40 matches two WEC note identifiers and is excluded. All 199 retained rows match summed quantities and dollar values within $5,000 (half of $0.01 million). In September, 95 of the 100 rows have the same positive quantity in both versions, and 94 of those also have identical values. Some other rows occur in only one version for that option side. The test concerns these observations only. It does not reveal internal algorithms.

## Why addition is ambiguous

[SEC staff FAQ 58b–c](https://www.sec.gov/rules-regulations/staff-guidance/frequently-asked-questions-about-form-13f) describes replacement for corrections and supplementation for newly added holdings. Both 2026 amendments identify additions. Summing is consistent with that label. Confirming the intended scope requires the filer.

* September, November 9 vs November 17. Both have 736 entries. Exact multiset intersection on all nonempty XML leaf fields after trimming is 696 rows worth $6,146,290,799 in either table. In table order, the only changes are removal of 22 option labels, seven quantity changes and 11 value changes. The total declines by $11. Akamai changes from 11,211,728 to 11,728 with $1,273,895 unchanged. All 736 voting fields stay the same. Matching rows alone cannot establish beneficial ownership.
* June, July 24 vs July 28. Every one of 684 original rows matches a March CUSIP, quantity and value. 679 match on all fields. Only two rows match in full between the June tables, which share 599 CUSIPs. Avoid treating all June entries as duplicates.
* September 2024 also has a NEW HOLDINGS amendment with 36 identical rows. This is a separate observation. No inference about that period's provider displays.

## Historical boundary

[Earlier CIK 1513006](https://data.sec.gov/submissions/CIK0001513006.json) and [later CIK 812291](https://data.sec.gov/submissions/CIK0000812291.json) under the same manager name span 64 consecutive quarters, December 2010–September 2026. Mizuho Americas names the earlier identifier in its [June notice](https://www.sec.gov/Archives/edgar/data/1785149/000178514925000003/primary_doc.xml) and the later one in its [amendment](https://www.sec.gov/Archives/edgar/data/1785149/000178514925000004/primary_doc.xml). We count 64 originals and five amendments separately, excluding affiliate portfolios.

In 12 legacy texts 6,595 rows matched the numeric pattern with a single sole voting count out of 6,600 cover entries. Those parsed counts all equal quantity. In the 17 XML submissions through June 2017 all 2,618 voting totals equal quantity. From September 2017 through September 2026, 13,440 of 13,466 parsed rows across 40 submissions have column 8 totals numerically equal to column 4. Compare FAQ 50a. The 2017 Q4 and 2018 Q2 covers exceed XML row counts by three and one respectively. The raw value field is compared as printed, with no dollar aggregation across historical units. Row counts include multiple versions. The September 2026 amendment alone retains the equality on 725 of 736 rows. No later public fix was identified as of the snapshot. No first-discovery claim.

## Replay

Run `python3 -B -m unittest -v test_mizuho` here. For fresh reconstruction, in a copy, obtain each complete submission from sources.csv and earlier.csv as ACCESSION.txt using an identifying user agent and [SEC fair access](https://www.sec.gov/os/accessing-edgar-data). Run `python3 -B earlier.py /path/to/files` and `python3 -B replay.py /path/to/files`. Compare the CSVs and hashes. The latter script also works offline without arguments for comparison.csv. To repeat the third-party sample with saved public HTML use `python3 -B site_check.py june.html september.html` and rerun replay.py and tests. The pages are mutable and may rotate quarters. pages.csv records snapshot hashes, observed.csv records numeric observations and the mapped identifiers. A different snapshot may require a new mapping.
