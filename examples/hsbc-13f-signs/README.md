# When the sign of a 13F change depends on the amendment

For HSBC Holdings plc, the two available December 2025 tables lead to different comparisons with March 2026. Keeping the amended December table by itself gives 22,138,798 Microsoft shares. Appending both gives 44,277,596. Both comparisons end with 23,968,571 in March. That gives +8.27% and −45.87% respectively.

## Data and test

Run `python3 check.py` for offline arithmetic. To replay the SEC comparison, place the complete submissions linked in history.csv in one directory, named by accession with the .txt suffix. Run `python3 check.py /path/to/directory` with assertions enabled.

* [SEC filing history](https://data.sec.gov/submissions/CIK0000873630.json) checked December 30, 2026. The manifest includes 135 public holdings filings since 1999, including 24 amendments. We checked accessions and hashes for all files, parsed the 69 XML tables and limited the 66 older text filings to document checks. Historical dollar conventions differ across years. The history table retains native units. Blank overlap fields indicate no original XML comparison.
* HSBC said it would add puts and calls in its [March 6 original](https://www.sec.gov/Archives/edgar/data/873630/000087363026000001/0000873630-26-000001-index.htm). The [March 20 amendment](https://www.sec.gov/Archives/edgar/data/873630/000087363026000002/0000873630-26-000002-index.htm) is marked NEW HOLDINGS. No further amendment appeared for that quarter. The two filings use the same 15 other-manager names and sequence numbers. Each of the original 11,613 rows appears in the amendment with all reported fields intact, including multiplicities. We also compared the three focal XML tables against the SEC bulk records.
* Subtracting the original multiset from the amendment leaves 685 entries. There are 350 calls and 329 puts. Six rows marked SH with no put/call field total $336,452. These comprise Celsius (708 and 2,368 shares), Restaurant Brands (1,211), Suncor (1,000) and Toyota (307 and 13). An options-only extraction would miss them.
* For each common CUSIP, put/call category and unit type, compare the [March 2026 table](https://www.sec.gov/Archives/edgar/data/873630/000087363026000003/0000873630-26-000003-index.htm) with either the amendment alone or both December filings added together. Sum across managers within each version. A reversal requires strictly opposite signs. New and exited positions are excluded.

| Form fields | Matched keys | Reversals |
| --- | ---: | ---: |
| SH without option | 2,057 | 789 |
| PRN without option | 23 | 8 |
| Call | 192 | 0 |
| Put | 223 | 0 |

## Public observations

[Disclosery](https://disclosery.com/funds/hsbc-holdings-plc-873630/2025q4) already identifies substantial overlap and interprets the amendment as a restatement. [Trade Filings](https://tradefilings.com/manager/hsbc-holdings-plc/2025-q4) shows $372.13 billion across 23,911 positions, consistent with adding $175,931,642,618 to $196,199,722,185. The latter is the full amended table. The difference is a reporting basis effect. No priority claim is made.

display.csv records 21 examples among the first 100 rows of [InsiderFinance in March](https://www.insiderfinance.io/institutions/funds/hsbc-holdings-plc-873630/2026-q1). These are share rows uniquely matched by issuer and class with the same March share count, a published percentage consistent within rounding with appending, no split label, and a sign reversal. Warning equals 1 for the eight carrying a reporting-group caveat. Column IFDec records direct [December](https://www.insiderfinance.io/institutions/funds/hsbc-holdings-plc-873630/2025-q4) counts where visible. WDC and SPY fell outside that initial page. For all 21, [Disclosery in March](https://disclosery.com/funds/hsbc-holdings-plc-873630/2026q1) and [The 13F in December](https://the13f.com/filings/0000873630/q4-2025/) and [March](https://the13f.com/filings/0000873630/q1-2026/) supply matching counts on the amendment-only comparison. AltPercent is our arithmetic. Website extracts are dated observations and may change.

The count of 789 is a sensitivity calculation across the SEC tables. Only the 21 selected examples were cross-checked in the displays. Changes in reporting managers, corporate actions and reclassification can affect comparisons. These unadjusted snapshots cannot establish purchases, sales, actual exposure, losses or how any vendor's software is implemented.
