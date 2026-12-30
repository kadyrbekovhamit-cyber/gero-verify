# American Century Companies, Inc. | How a 13F amendment changes the sign of 47 comparisons

Snapshot on December 30, 2026. [SEC CIK 748054](https://data.sec.gov/submissions/CIK0000748054.json), file 028-11918. This is a reproducible comparison of public displays. It cannot identify the manager’s intended holdings, actual trades, internal valuations, provider logic or investor losses.

**Prior work.** [Disclosery](https://disclosery.com/funds/american-century-companies-inc-748054/2026q3) already flags the extensive repetition and treats this amendment as a replacement under [method H3](https://disclosery.com/methods/amendments). [The 13F](https://the13f.com/filings/0000748054/2026-09-30/) also describes a restatement. The [SEC cover](https://www.sec.gov/Archives/edgar/data/748054/000074805426000009/xslForm13F_X02/primary_doc.xml) actually marks additional holdings. The full overlap, provider checks and directional sample below are our independent measurements. No priority claim.

## What each interpretation produces

| September 2026 data | Rows | Sum of values | NVIDIA shares |
|---|---:|---:|---:|
| [November 12 original](https://www.sec.gov/Archives/edgar/data/748054/000074805426000008/xslForm13F_X02/infotable.xml) | 2,926 | $228,936,565,771 | 60,033,658 |
| [November 20 amendment](https://www.sec.gov/Archives/edgar/data/748054/000074805426000009/xslForm13F_X02/infotable.xml) | 2,933 | $229,213,319,727 | 60,033,658 |
| Add both tables before grouping | 5,859 | $458,149,885,498 | 120,067,316 |

All 2,926 original entries occur again with identical fields, including manager numbers and voting counts. Seven new CUSIPs add $276,753,956. The amended cover reports $229,213,319,689, $38 below its row sum. The manager lists and their numbering agree. These are combination reports, so the test uses only the named filer’s own tables.

[SEC staff FAQ 58b and 58c](https://www.sec.gov/rules-regulations/staff-guidance/frequently-asked-questions-about-form-13f) distinguishes a corrected full table from an amendment supplying omitted positions. Adding follows the designation here. Using only the second table follows its apparent contents. The filer should clarify. No subsequent amendment resolving this was found at the snapshot date.

## The display test

[InsiderFinance](https://www.insiderfinance.io/institutions/funds/american-century-companies-inc-748054) showed $458.15B. Its chart data contain the exact sum above. The narrower $457.62B figure corresponds to the combined SH entries, excluding principal amounts. The [June table](https://www.sec.gov/Archives/edgar/data/748054/000074805426000005/xslForm13F_X02/infotable.xml) reports 60,626,286 NVIDIA shares. From that base a single September entry implies a decline of 0.98%, whereas the combined amount implies the displayed increase of 98.04%.

Match the 100 visible September rows by exact issuer and class to a unique CUSIP. Each quantity equals the sum of both filings, and each displayed value matches within half the last displayed unit. The 100 September quantities on The 13F, matched directly by CUSIP, each equal a single entry.

Exclude two site-marked splits (APH and CRWD), one entry with no site comparison and XOM without a matching June CUSIP. For each of the remaining 96, the combined count reproduces the positive displayed percentage to two decimals. Using one September table yields 47 decreases and 49 increases. For those 47, both quarterly counts also match the corresponding unique symbol on Disclosery. The sample is selected by the displayed table, not random. These are raw count comparisons without independent corporate action adjustments. Do not extrapolate them to the entire portfolio or equate them to buys or sells.

## History and reproduction

The 89 available submissions under this CIK span 83 quarterly periods from March 2006 through September 2026. Version totals count 151,828 rows with amendments included. One restatement replaces the preceding table and five additions are compared to the prior active rows. The earlier additions overlap in 0 of 3, 1 of 1, 0 of 1 and 1 of 34 rows respectively. Only the latest repeats the whole preceding table. In 30 legacy files equality uses whitespace-normalized lines. In 59 XML files it uses all trimmed leaf fields with multiset comparison. Cover counts reconcile in every submission. The only raw value difference is $38. Older values are in thousands as indicated in history.csv and are never summed across dates.

Run `python3 -B -m unittest -v test_audit` from this directory. Run `python3 -B audit.py` to recompute comparison.csv offline. For independent reconstruction in a copy, download the URLs in sources.csv as ACCESSION.txt using [SEC fair access](https://www.sec.gov/os/accessing-edgar-data) with a descriptive user agent. Run `python3 -B audit.py /path/to/submissions`. To rebuild the numeric sample as well, pass the saved InsiderFinance HTML as a second argument. For controls use `python3 -B controls.py /path/to/pages` with the two public HTML files named the13.html and dis.html. Compare CSVs and hashes. Live sites can rotate periods or change layouts. page.csv and secondary.csv identify the snapshots. Original third-party HTML is not redistributed.
