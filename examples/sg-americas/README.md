# One underlying security, three implied prices

SG Americas Securities LLC • CIK 1313360 • snapshot of [EDGAR](https://data.sec.gov/submissions/CIK0001313360.json) reviewed 29 December 2026.

## Inspect one filing

In the [30 June 2026 table](https://www.sec.gov/Archives/edgar/data/1313360/000131336026000003/form13fInfoTable20260806.xml), count rows from 1. The [official list](https://www.sec.gov/files/investment/13flist2026q2.pdf#page=119) groups these Apple codes. See also its identifier guidance on page 2.

|Row|Code|Position|Quantity|Value field|1,000 × value / quantity|
|---:|---|---|---:|---:|---:|
|511|037833100|Stock|23,158,850|6,701,245|$289.36|
|1359|037833950|Put|1,817,100|16,360|$9.00|
|1529|037833900|Call|1,738,400|17,179|$9.88|

Multiplying by 1,000 is a hypothesis. At the [unadjusted closing price](https://idc.chase.com/stockspublic/historicalquotes?symbol=AAPL) of $289.36 on 30 June, the stock position comes to $6,701,244,836. Its nearest thousand matches the value field. Using the same close and the reported quantities gives $525,796,056 and $503,023,424 in underlying securities for the put and call respectively. These products say nothing about the options' own prices. This illustration is separate from the peer test.

[Special Instructions 8 and 10](https://www.sec.gov/about/forms/form13f.pdf#page=6) specify the quarter-end close, rounding and the use of the underlying security in columns 1–5 and 7–8. The option treatment for the reporting threshold is different. See also [SEC FAQ 36](https://www.sec.gov/rules-regulations/staff-guidance/frequently-asked-questions-about-form-13f) on the change to nearest-dollar reporting effective 3 January 2023.

## Population and exclusions

* filings.csv lists all 94 indexed submissions from December 2004 through June 2026, covering 87 distinct reported dates. Each accession appears once. The last of seven amendments was filed on 8 February 2017. No amendment for the 15 most recent reports was visible in this CIK's index. No inference about other entities or subsequent unpublished changes.
* history.csv compares 54 XML documents with their summaries. Three originals differ (June and September 2013, September 2016). The September 2016 amendment reconciles. For 40 older text documents the parser only extracts recognizable fixed-width SOLE rows. Blank summary fields indicate no comparison. Legacy amounts retain their historical units.
* apple.csv includes the three Apple codes across formats. Restricting to explicit option labels gives 158 pairs in 79 submissions across 76 dates starting in June 2007. All fail the common-price test. Amendments can repeat positions. This subset overlaps the main test.
* rows.csv.gz holds 46,683 row-level inputs for all 15 submissions after the change, beginning with the December 2022 reporting date. Summary counts and totals reconcile in each. PRN rows (1,227) are excluded from price tests. Row numbers start at 1 within each filing.
* For each quarter, lists.py extracts contiguous starred security, call and put triples with matching issuer text in the official list. Match the exact option code and side. Of 6,267 option rows, 6,035 use a mapped option-specific identifier. Leave 232 unresolved. Require one positive-quantity non-option SH row for the underlying in that filing and a positive option quantity. This excludes 143 more. PDF page numbers count the cover.
* With quantities q,n and reported values v,w, a common price is possible only if intervals (v ± 0.5)/q and (w ± 0.5)/n overlap. Endpoints count as overlap. In all 3,330 calls and 2,562 puts, 2 × |nv − qw| > n + q. A common multiplier scales both intervals and cannot remove a gap. Pairs can share a stock row.
* Separate sensitivity check in quarters.csv. Take positive values for non-option SH rows with at least 1,000 shares from each of three other filings per date (sources.csv). Require all three filers to agree on value per share rounded half up to cents for that date and CUSIP. A filer with conflicting cent prices abstains. Compare quantity times those cents rounded to the nearest dollar or thousand. benchmark_cents sums unrounded products in cents only over matched rows. Of 15,505 comparable non-option SH rows, 15,464 match in thousands and zero in dollars. 41 match neither. Of 2,210 comparable option rows, zero match either scale. Coverage differs from the internal test. Peer filings can share errors.

These checks cannot distinguish value conventions, contract adjustments, quantity errors or other causes. They do not establish losses, premiums, portfolio value, intent or a regulatory determination. No priority claim. [13f.info](https://13f.info/manager/0001313360-sg-americas-securities-llc) already shows scaled figures and [Stockzoa](https://stockzoa.com/cusip/037833950/ownership/sg-americas-securities-llc/) tracks the put series.

## Run

Python 3.10+ in this directory, assertions enabled. Offline tests use the standard library.

    python3 audit.py
    python3 -m unittest -v

For a full replay, use the URLs and SHA-256 values in filings.csv and sources.csv. Store each complete submission as DATA/raw/ACCESSION.txt with hyphens. Save the 15 PDFs from lists.csv under DATA using the listed filenames. Follow SEC fair access guidance. Use PyMuPDF (tested with 1.26.5) for the PDF step.

    python3 lists.py DATA
    python3 audit.py DATA

The replay checks raw file hashes and compares regenerated records with the stored tables. The optional --build flag after DATA rewrites the derived files. Recheck the independent Apple closing quote manually using the date above.
