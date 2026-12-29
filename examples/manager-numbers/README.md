# Can a reader look up the manager in Column 7?

For [Principal Financial Group](https://www.sec.gov/Archives/edgar/data/1126328/000112632826000225/0001126328-26-000225.txt), compare Abbott Laboratories rows 17 and 19 in September 2026. The former has `1 3 4` and the latter has `134`. Only numbers 1 through 5 appear on the summary. For [Prudential Financial](https://www.sec.gov/Archives/edgar/data/1137774/000113777426000233/0001137774-26-000233.txt), Bank of Montreal row 400 shows `10`. The included managers have numbers 3, 14, 16, 22 and 26. Rows count from one in document order.

[Form 13F instructions](https://www.sec.gov/files/form13f.pdf#page=9) link Column 7 to the numbered list on the summary page. [SEC spreadsheet guidance](https://www.sec.gov/submit-filings/filer-support-resources/how-do-i-guides/create-xml-information-table-form-13f-using-excel) uses commas between multiple numbers. A missing separator is one possible explanation. No attempt is made to infer the intended manager, identify duplicate holdings or estimate losses. The dollar values are position values as filed.

## Scope and cut-off

The SEC submissions indexes retrieved December 29, 2026 for [1126328](https://data.sec.gov/submissions/CIK0001126328.json) and [1137774](https://data.sec.gov/submissions/CIK0001137774.json) each cover 100 original holdings reports from December 2001 through September 2026. Five Principal notices without holdings are excluded. Each accession stays separate. The 48 amendments include nine restatements and 39 additions. Additions do not replace the whole table. Neither index showed a September 2026 amendment.

* Prudential has an unlisted literal 10 in every original and in all three restatements. No assumption that an identifier meant the same thing over 25 years. The September 2026 screen returns 12 rows worth $67,910,579.
* Principal first has a match in June 2022 and in each of the following 17 originals. The literal screen covers 14, 134, 234 and the historical 15. In September 2026 only the first three occur, across 412 rows worth $3,474,646,609. The separate June 2022 report has 68 entries with 15 and lists no manager 5.
* A [previous parser issue](https://github.com/dgunning/edgartools/issues/523) concerns the choice of cover or summary. This example reads the numbered summary directly. No claim of priority.

## Replay

Run in this folder with Python 3.10+ and assertions enabled.

    python3 replay.py
    python3 -m unittest
    python3 replay.py /path/to/submissions

The first two commands check bundled evidence. The third checks each of the 248 full submissions against the SHA-256 in filings.csv and repeats extraction. Save the linked text files as ACCESSION.txt using the accession with hyphens. The script never makes network requests. september.csv contains every September 2026 hit with its row, identifier and filed dollar amount.

In XML the comparison uses otherManager and the summary's otherManager2 sequenceNumber. The screen only tests specified literal strings. It tolerates spaced lists and ignores other potential problems. In old text it reads numeric runs after the discretion field. Prudential's list is extracted and checked against its declared length. For Principal's older text only literal token presence is screened, with no reconstruction of its list. Legacy parsed_rows counts recognizable tokens, which may differ from declared totals. For example, Prudential's December 2012 restatement yields 2,970 tokens against 2,976 declared entries. A positive hit establishes presence only. Historical dollar amounts and quarterly positions are never added.
