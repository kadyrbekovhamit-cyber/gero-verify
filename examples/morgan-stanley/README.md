# Two extra rows in three Morgan Stanley 13F tables

For March 31, 2024, [the original](https://www.sec.gov/Archives/edgar/data/895421/000089542124000355/primary_doc.xml) contains 46,942 rows. [Amendment 1](https://www.sec.gov/Archives/edgar/data/895421/000089542124000436/primary_doc.xml) repeats every row and adds Skillsoft ($287,181, manager 23). [Amendment 2](https://www.sec.gov/Archives/edgar/data/895421/000089542124000486/primary_doc.xml) repeats all 46,943 and adds Morgan Stanley Direct Lending ($209,623,552, manager 00).

Both use NEW HOLDINGS in the XML, while their explanations describe restatements. [SEC staff FAQ 58c](https://www.sec.gov/rules-regulations/staff-guidance/frequently-asked-questions-about-form-13f) describes an additions-only amendment as a supplement carrying the added securities. Treating both submissions as incremental produces $3,738,746,102,362. The last table sums to $1,246,388,545,549. The $2,492,357,556,813 difference is repeated reporting data. It establishes no loss, mispricing or effect on client accounts.

[Trading Journl](https://www.tradingjournl.io/13f/895421/2024-q1/en) displayed that combined amount on December 29, 2026. Its Microsoft figures of 366,561,354 shares and $154,219,697,034 equal exactly three times the 122,187,118 shares and $51,406,565,678 in each submission, excluding options. This comparison does not establish the site's internal algorithm. [directEDGAR](https://directedgar.blog/2022/09/11/more-of-we-dont-know-what-we-dont-know/) described a related problem for Morgan Stanley's March 2017 quarter in 2022.

The code 00 has a documented meaning. [Morgan Stanley's April 2019 amendment](https://www.sec.gov/Archives/edgar/data/895421/000089542119000449/primary_doc.xml) identifies the parent as manager 00. The code itself is not the overlap test.

## Reproduction

Use Python 3.10 or later from this directory. The first two commands check the ledger and rejection cases offline.

    python3 reconcile.py
    python3 -m unittest
    python3 reconcile.py /path/to/submissions

For the third command save the three complete EDGAR .txt submissions linked in quarter.csv using their original names. This verifies hashes, dates, labels, counts and totals before comparing nested XML field values with row multiplicity preserved. Only the two specific one-row extensions pass. No general rule to discard earlier filings follows from this example. For a real incremental amendment, taking just the latest table can omit most of a portfolio.

## A change of direction in the Microsoft series

Run `python3 comparison.py` for the arithmetic or `python3 comparison.py /path/to/submissions` with the eight complete files linked in comparison.csv. The latter verifies each SEC source and recounts Microsoft shares excluding options. The website values are observations from December 29, 2026, recorded in comparison.py.

| Report date and Trading Journl page | Last SEC table ($) | Page ($) | MSFT shares in last table | MSFT shares on page |
|---|---:|---:|---:|---:|
| [Dec 2023](https://www.tradingjournl.io/13f/895421/2023-q4/en) | 1,134,781,557,214 | 2,269,562,553,468 | 123,945,835 | 247,891,670 |
| [Mar 2024](https://www.tradingjournl.io/13f/895421/2024-q1/en) | 1,246,388,545,549 | 3,738,746,102,362 | 122,187,118 | 366,561,354 |
| [Jun 2024](https://www.tradingjournl.io/13f/895421/2024-q2/en) | 1,292,343,304,803 | 1,292,343,304,803 | 122,759,769 | 122,759,769 |

For December the page matches the sum of two versions. For March it matches three. June matches the [May 2025 restatement](https://www.sec.gov/Archives/edgar/data/895421/000089542125000378/primary_doc.xml) alone. From March to June, the last tables show an increase of 572,651 shares while the page shows a decrease of 243,801,585. Quarter-end snapshots cannot establish trades. These dates describe separate portfolios in time, so their dollar differences should never be added together.
