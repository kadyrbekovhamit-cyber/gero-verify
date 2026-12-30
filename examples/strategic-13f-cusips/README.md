# Ten ticker differences in the same $905.13 million 13F

Strategic Wealth Investment Group, LLC, [CIK 1802365](https://data.sec.gov/submissions/CIK0001802365.json), quarter ended December 31, 2024. Public pages checked December 30, 2026.

## Three public versions

* [January 22 original](https://www.sec.gov/Archives/edgar/data/1802365/000174434925000002/0001744349-25-000002-index.htm) lists 132 rows totalling $905,130,161. The summary states $9,051,301,611.
* [First amendment](https://www.sec.gov/Archives/edgar/data/1802365/000174434925000003/0001744349-25-000003-index.htm) brings the summary to $905,130,161. The table is unchanged.
* [Second amendment](https://www.sec.gov/Archives/edgar/data/1802365/000180236525000001/0001802365-25-000001-index.htm), January 23, changes all 132 CUSIPs. Across the information table, that is the only reported field that changes. Every value/share pair is unique. Row order also matches. Both amendments are marked NEW HOLDINGS.

Both sets of identifiers appear in the [official SEC list](https://www.sec.gov/files/investment/13flist2024q4.pdf). Checking that an identifier exists cannot determine whether it describes the named security. In row 2, APPLE INC, $44,832,976 and 179,030 shares remain fixed. The original identifier corresponds to AbbVie on PDF page 62 and the later one to Apple on page 97.

## The effect today

[AkkruData](https://www.akkrudata.ai/funds/1802365-strategic-wealth-investment-group-llc/2024q4) displays REPLACE for amendment 1 and REJECTED for amendment 2 in its version history. Those are the site's labels. Both amendments are public on EDGAR. [The 13F](https://the13f.com/filings/0001802365/q4-2024/) shows different tickers. The ten largest rows have matching dollar values and share quantities at displayed precision yet all ten ticker labels differ. Their $372,619,616 represents 41.17% of the sum of rows. This is the value covered by the comparison, with no inference of loss or trading.

[Disclosery](https://disclosery.com/funds/strategic-wealth-investment-group-llc-1802365/2024q4) previously disclosed treating a NEW HOLDINGS amendment as a restatement. [13f.info](https://13f.info/manager/0001802365-strategic-wealth-investment-group-llc) already displays both sets of leading tickers by version. We compare current public displays. We found no evidence of triple counting here. Whether a site intends to display a specific vintage is an open question.

## Checks

Run `python3 check.py`. The top10.csv snapshot is transcribed from public tables. Quantities and dollar values must match within half the last displayed unit. PDF page numbers count from 1. We make no extrapolation to undisplayed rows.

Run `python3 check.py /path/to/submissions` to verify all 31 complete filings under this CIK, including four amendments, covering 27 distinct reporting dates with gaps. Use the SEC links and accession filenames from history.csv. Original monetary units are retained, including thousands for older forms. The test reconstructs the three Q4 tables, checks hashes, counts and values, and compares all fields by row. It does not refresh third-party sites.
