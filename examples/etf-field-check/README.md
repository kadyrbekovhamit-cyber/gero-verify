# When two 13F prices look upside down, check the arithmetic twice

Run `python3 check.py` from this directory without optimization. It checks local CSV extracts with standard-library decimal arithmetic. The SEC files linked in history.csv are the source of record. Rows are numbered from one, before any aggregation by security.

## BIP Wealth, LLC · USFR · September 30, 2025

The [cover and table](https://www.sec.gov/Archives/edgar/data/1590214/000159021425000007/0001590214-25-000007-index.htm) agree on 426 entries. The cover reports $2,038,304,395. The values add to $2,024,179,277.

For each row independently, ask whether replacing its reported dollars with the number in the share column eliminates the difference. Only row 408 does. Its 14,411,806 shares less the numeric value 286,688 equals the entire $14,125,118 gap. Two checks support a transposition hypothesis.

- Rows 407 and 415 have the same CUSIP, 97717Y527. Both imply $50.27 to the cent. Row 408 implies $0.01989, while 286,688 × $50.27 gives $14,411,805.76.
- The [September 30 close](https://chartexchange.com/symbol/nyse-usfr/historical/) and the median among 504 other filers round to $50.27.

The three rows together show 19,545,603 units and $258,362,650. Changing row 408 alone would yield 5,420,485 units and $272,487,768. Relative to June's 5,474,972 units, the change switches from +14,070,631 to −54,487. The voting column marked None repeats the filed count. The hypothesis explains the dollars but needs filer confirmation for the unit and voting fields.

## Curran Financial Partners, LLC · YALL · September 30, 2026

The [143 entries](https://www.sec.gov/Archives/edgar/data/1843867/000184386726000006/0001843867-26-000006-index.htm) sum to the reported $615,411,311. Row 128 lists 81,826,150 shares and $1,945,000. The [closing price](https://chartexchange.com/symbol/nyse-yall/historical/) was $42.07, also the median to the cent among 12 other filers. Multiplying 1,945,000 by $42.07 gives 81,826,150 exactly. Reversing the fields would raise the total to $695,292,461, breaking the existing agreement. Neither quantity equals the voting total of 1,120,925. The June row also has a voting discrepancy.

[The reorganization](https://www.sec.gov/Archives/edgar/data/876882/000087688226000014/ruleprovisionnotice.htm) took effect June 18, 2026. Both the June and September observations use 89844T885. The [fund's annual report](https://www.sec.gov/Archives/edgar/data/1040674/000113322826014048/tsgba-efp27917_ncsr.htm) names Curran as a sub-adviser. We do not equate a 13F entry with proprietary ownership. Our change calculations compare snapshots and cannot establish purchases or sales.

## Scope and previous observations

We checked the complete indexed 13F series for [BIP](https://data.sec.gov/submissions/CIK0001590214.json) and [Curran](https://data.sec.gov/submissions/CIK0001843867.json) through December 31, 2026 US time. All 39 reports were originals. No amendment for either quarter appeared. Dynamic pages can change.

- history.csv records all 7,628 entries in aggregate by filing. Both value columns are in filing units. Multiply by unit to get dollars. Earlier reports use thousands.
- positions.csv keeps all rows in either portfolio for the three CUSIPs, including 12 Curran USFR control rows. There are 24 BIP USFR rows across 15 quarters and 16 Curran YALL rows across 16 quarters, including predecessor 886364462.
- tables.csv preserves quantities, values, option status and voting totals for every row of the two focal filings. No option appears on the focal CUSIPs.
- peers.csv uses [SEC Form 13F datasets](https://www.sec.gov/data-research/sec-markets-data/form-13f-data-sets) for September–November 2025 and 2026. For each target period and CUSIP take the highest-value non-option SH row of at least $10,000 with positive quantity per other CIK from original 13F-HR reports. The estimates use the median of individual row prices.

The 13F flagged both [USFR](https://the13f.com/filings/0001590214/q3-2025/) and [YALL](https://the13f.com/filings/0001843867/q3-2026/) for price deviations. [Disclosery](https://disclosery.com/filings/0001590214-25-000007) displays both BIP totals. [ETFIQ](https://etfiq.com/etf-owners/curran-financial-partners-llc/) and its [public JSON](https://etfiq.com/etf-owners/curran-financial-partners-llc/index.json) showed $1.9 billion for YALL alone at review. That figure exceeds Curran's entire 13F total and differs from both readings of row 128. Its derivation is unknown.

We make no priority claim. The tests isolate what each proposed change explains. Neither case establishes the intended figures, actual investment losses, client valuations or a specific cause.
