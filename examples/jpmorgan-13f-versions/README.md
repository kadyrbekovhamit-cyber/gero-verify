# One September denominator or two? JPMorgan Chase & Co., Q4 2025

As checked on 30 December 2026, 149 of 407 matched share counts **increase** from either single September table to December while [Trade Filings](https://tradefilings.com/manager/jpmorgan-chase-co/2025-q4) labels each a trim. The displayed percentages are consistent with adding both September tables. For GOOG, 100,602,893 shares compared with 99,529,742 gives +1.07822%. Compared with 199,059,484 it gives −49.46% (−49.5% displayed).

## Evidence and prior work

[Disclosery](https://disclosery.com/funds/jpmorgan-chase-co-19617/2025q3) already identified the overlap under rule H3. This study measures the effect on the next quarter. We make no priority claim. See [SEC guidance on amendments](https://www.sec.gov/rules-regulations/staff-guidance/frequently-asked-questions-about-form-13f). The second table is marked NEW HOLDINGS, so a reader has reason to add it. The intended treatment requires confirmation.

|SEC submission|Table rows|Reported dollars|
|---|---:|---:|
|[Original](https://www.sec.gov/Archives/edgar/data/19617/000001961725001081/0000019617-25-001081-index.htm)|32,847|1,669,071,139,042|
|[Amendment](https://www.sec.gov/Archives/edgar/data/19617/000001961725001093/0000019617-25-001093-index.htm)|32,847|1,669,077,787,156|
|[September display](https://tradefilings.com/manager/jpmorgan-chase-co/2025-q3), reconstructed sum|65,694|3,338,148,926,198|

32,846 rows worth $1,669,066,341,394 match across all XML leaf fields, counting multiplicity. Only the Ribbon Communications entry for manager 2 differs (1,262,539 vs 3,012,043 shares). The 17 manager mappings match through [December](https://www.sec.gov/Archives/edgar/data/19617/000001961726000083/0000019617-26-000083-index.htm).

## Reproduce

Run Python 3 without optimization. No dependencies or network calls.

* `python3 check.py` replays both comparisons, tests counts, precision, value sums and the entire ordered subset in JPMorgan-149.csv.
* Download the three complete submission .txt files in history.csv for September and December 2025, keeping the original filenames. Run `python3 reconcile.py /path/to/downloads`. This checks SHA-256, totals, exact overlap, management mapping and all 439 comparable CUSIPs against the SEC XML.
* For the display comparison use the first 500 main entries in December, in site order. Match by unique ticker to [The 13F in September](https://the13f.com/filings/0000019617/q3-2025/) and [December](https://the13f.com/filings/0000019617/q4-2025/) with the same CUSIP. Sum SH across managers excluding puts, calls and principal amounts. Require both September counts to equal The 13F and the December count to agree too. Require the first 500 September entries to contain the ticker and quantities and values in both displays to agree within half the last displayed unit with the combined September and single December amounts.
* sensitivity.csv excludes nine split markers, eight identifier failures, seven amount failures and 37 outside the September selection. Of 439 remaining, 159 reverse. jpm500.csv also requires the December percentage to match the combined basis within 0.05 percentage point. This leaves 407, with 149 reversals. It tests percentages before September membership, so three exclusion labels shift. Excluded rows may contain partial calculations or placeholders. Use Test for inclusion. Keep CUSIPs as text.

## History and limits

[SEC submissions](https://data.sec.gov/submissions/CIK0000019617.json) and 73 index segments yielded 129 reports, including 18 amendments across 111 reporting periods from March 1999 to September 2026. No later September 2025 amendment located. history.csv gives raw file hashes and observed row counts. SameRows compares each amendment with its original. Four earlier NEW HOLDINGS filings on December 26, 2024 also contain every row of their respective originals. Legacy counts use normalized fixed-width lines and are indicative only. XML counts use actual table elements, even where cover counts differ (September 2014 and March 2026). History is a filing version check. The 149 comparisons apply only to Q4 2025.

The sample follows site order. The comparisons use raw shares without an independent adjustment for every corporate action. Neither the table totals nor price movements establish trades, assets under management, loss, a particular internal software implementation or a regulatory conclusion.
