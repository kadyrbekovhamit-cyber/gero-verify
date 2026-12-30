# Sava Infond and the direction of a change in reported holdings

What happens when two public datasets handle repeated rows differently? We matched all 231 CUSIPs common to June and September 2026 for CIK 2055882. Five changes reverse sign. Another 16 are flat on one basis and either double or halve on the other. Each quarter has 242 distinct CUSIPs.

| Security | Disclosery, June to September | The 13F, June to September | Changes in shares |
| --- | ---: | ---: | ---: |
| Goldman Sachs | 4,630 → 7,460 | 4,630 → 3,730 | +2,830 / −900 |
| Nike | 27,630 → 54,820 | 27,630 → 27,410 | +27,190 / −220 |
| Berkshire Hathaway B | 6,850 → 4,125 | 3,425 → 4,125 | −2,725 / +700 |
| Merck | 88,000 → 47,930 | 44,000 → 47,930 | −40,070 / +3,930 |
| S&P Global | 13,596 → 6,998 | 6,798 → 6,998 | −6,598 / +200 |

## Reproduce

Run `python3 check.py` here with the standard library and assertions enabled. For the independent XML checks, save each complete public SEC submission from history.csv under its accession with the .txt suffix. Run `python3 check.py /path/to/filings`. The code checks SHA-256, covers, row totals and exact repeats across all eight filings, then compares each matched share count and value to the original records. Site observations are a dated extract. The script checks their arithmetic offline.

## Evidence and boundaries

We checked the [SEC submissions index](https://data.sec.gov/submissions/CIK0002055882.json) on December 30, 2026. The first six holdings reports had no exact repeats. The September 2025 cover separately exceeds the sum of its 212 rows by $10,000. The 2026 June and September covers both equal their full tables. We found no amendments to those reports. Fields in a pair agree across issuer, security class, identifiers, value, quantity, discretion, other manager and voting authority. Both reports show DFND and manager 1, Pozavarovalnica Sava, d.d.

* [June](https://www.sec.gov/Archives/edgar/data/2055882/000205588226000004/0002055882-26-000004-index.htm) has 306 rows including 64 pairs. A second copy of each pair totals $549,090,157.
* [September](https://www.sec.gov/Archives/edgar/data/2055882/000205588226000006/0002055882-26-000006-index.htm) has 329 rows including 87 pairs. A second copy of each pair totals $793,665,284.
* [Disclosery in June](https://disclosery.com/funds/sava-infond-d-o-o-2055882/2026q2) and [September](https://disclosery.com/funds/sava-infond-d-o-o-2055882/2026q3) matches the sum of all rows. DisplayedChange records its September change. RawChange independently subtracts June from September.
* [The 13F in June](https://the13f.com/filings/0002055882/q2-2026/) and [September](https://the13f.com/filings/0002055882/q3-2026/) matches taking one copy of each distinct row. SingleChange is our subtraction of the two published snapshots. We matched by CUSIP on The 13F and cross-checked Disclosery by ticker and issuer. For TotalEnergies we matched TTFNF to TTE in June by issuer and amount under F92124100. We normalized punctuation in tickers.
* [InsiderFinance June](https://www.insiderfinance.io/institutions/funds/sava-infond-doo-2055882/2026-q2) and [September snapshot](https://www.insiderfinance.io/institutions/funds/sava-infond-doo-2055882) show the full sums for the 88 matched securities available on both initial pages, including all five reversals. Blank entries indicate missing observations.

Copies is the number of identical rows per CUSIP. Each and ValueEach are units and USD per row. Multiplicity changed for 37 common CUSIPs. The flag flip requires strictly opposite signs, flat requires zero SingleChange and nonzero RawChange, and same covers the remainder. The 21 highlighted CUSIPs keep the same class and FIGI. No adjustments for corporate actions are made. These comparisons describe quarter-end data only. They cannot establish trades, economic duplication, intentions of data providers, portfolio valuation errors or losses. Each quarter stands alone. The sites already publish the underlying counts and no priority claim is made.
