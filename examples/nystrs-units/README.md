# NYSTRS • a Form 13F unit check across 16 filings

The New York State Teachers’ Retirement System reported **10,836,904 Apple shares** with a value of **3,608,906** at September 30, 2026. Twelve other managers imply $333.02 per share. Multiplication gives $3,608,905,770.08. Rounding to thousands gives the exact integer in [row 108](https://www.sec.gov/Archives/edgar/data/314969/000031496926000011/xslForm13F_X02/r13fprod093026.xlsx.xml).

The [SEC, FAQ 36](https://www.sec.gov/rules-regulations/staff-guidance/frequently-asked-questions-about-form-13f) changed the reporting unit to the nearest dollar for filings starting January 3, 2023. This includes the December 2022 report filed January 27, 2023. [All 16 reports](quarters.csv) balance internally. Of 25,913 rows, 15,540 have qualifying prices. **15,530** reproduce in thousands and **zero** in dollars. Ten fit neither. We leave 10,373 unpriced. Coverage varies with the panel.

For September 2026, 1,596 of 1,597 comparable rows reproduce in thousands, including 1,412 with ten or more matching managers. Three lack prices. Row 738, International Bancshares, is the exception. 64,159 × $68.49 gives $4,394,249.91, which rounds to 4,394 thousand against 4,395 filed. The [cover](https://www.sec.gov/Archives/edgar/data/314969/000031496926000011/xslForm13F_X02/primary_doc.xml) shows 52,889,873. Applying the inferred scale gives about $52.89 billion. Multiplication cannot recover the discarded precision.

[NYSTRS’s own domestic equities list](https://www.nystrs.org/investments/portfolio/domestic-equity-holdings/) for September 30, 2026 shows 11,329,649 Apple shares worth $3,772,999,710, independently implying $333.02. We use the price only. The share counts and portfolio scopes differ. [The 13F](https://the13f.com/filings/0000314969/q3-2026/part-2/) already describes the thousands convention and displays billions. We make no priority claim. This is a public reporting check. It cannot establish internal valuations, losses, intent or impact on benefits.

## Historical boundaries

[EDGAR index](https://data.sec.gov/submissions/CIK0000314969.json), CIK 314969, checked December 29, 2026. The [inventory](history.csv) covers all 110 listed 13F submissions for periods from December 1993 through September 2026. Gaps exist. Seven are amendments, the latest on November 13, 2020. No amendment appears for the 16 recent reports. The 54 pre-XML submissions include header-only records. Those are inventoried and hash-checked only. We recompute [counts and sums](xml-history.csv) from all 56 XML submissions, including originals and amendments separately. Earlier thousands reporting is consistent with the old rule. Historical cover discrepancies are separate from the recent scale test.

* [March 2014](https://www.sec.gov/Archives/edgar/data/314969/000031496914000008/0000314969-14-000008.txt) has 1,499 rows against a cover count of 380,723. The sum of share quantities is 714,737,205. The cover value equals exactly 1,000 times that number, while the value column sums to 38,072,342 in the then-required thousands. This numerical relationship cannot identify the process that produced it.
* [September 2020 original](https://www.sec.gov/Archives/edgar/data/314969/000031496920000010/0000314969-20-000010.txt) has 1,622 zero values among 1,629 entries. The [restatement](https://www.sec.gov/Archives/edgar/data/314969/000031496920000012/0000314969-20-000012.txt) a week later has no zeros and reconciles to 41,315,921. That period was corrected.

## Replay

Use Python 3.10+ in this folder with assertions enabled.

    python3 audit.py
    python3 -m unittest -v
    python3 audit.py /path/to/submissions

The optional last command requires the raw EDGAR text submissions listed in history.csv and sources.csv saved as accession.txt. It verifies 176 SHA-256 hashes and rebuilds the extracts in memory before comparing them with the checked-in data. The default command checks the offline calculations. Join positions.csv and matches.csv by period and one-based row. In peers.csv.gz, source is the one-based data record in sources.csv and row is one-based within its table.

For the first 15 periods use the original filings from Principal Financial, Prudential Financial and Morgan Stanley as price references. September 2026 uses the wider 20-manager panel with the Morgan Stanley restatement and both Canada Life tables. These are selected observations, not a consolidated history of the comparison managers. Keep non-option SH rows with at least 1,000 shares and positive value for matching CUSIPs and periods. Normalize field whitespace. Round each value divided by shares to cents. Give a manager one vote if its eligible rows agree, otherwise abstain. Require at least three matching managers and a strict majority of non-abstainers. Multiply the price by NYSTRS shares and round half up to whole dollars and separately to thousands. Peer prices can be wrong or stale. No totals are added across quarters.
