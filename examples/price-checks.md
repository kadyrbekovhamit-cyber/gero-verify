# Date and currency comparisons for seven Form 13F rows

Download the two original information tables from EDGAR as [pru.xml](https://www.sec.gov/Archives/edgar/data/1137774/000113777426000233/3Q202613Fxml.xml) and [tfc.xml](https://www.sec.gov/Archives/edgar/data/92230/000009223026000130/STI13FSep2026_Without_OS.xml). Keep the bytes unchanged. From the repository root run

```sh
python3 examples/price_checks.py /path/to/tables
python3 -m unittest discover -s examples -p test_price_checks.py
```

Use the September 30, 2026 unadjusted US close and round shares times price once per row to the nearest dollar. See [SEC Form 13F, instruction 8](https://www.sec.gov/files/form13f.pdf). The script checks source hashes, one-based row numbers, CUSIPs, manager codes and instrument type. The reference quotes are fixed inputs. Verify the Close column using the linked histories.

| Filer and row | Ticker | Sep 30 USD | Other quote | Filed USD minus Sep 30 benchmark |
|---|---|---:|---:|---:|
| Prudential 108 | [ADC](https://chartexchange.com/symbol/nyse-adc/historical/) | 66.81 | Aug 28 USD 73.20 | 138,823 |
| Prudential 109 | ADC | 66.81 | Aug 28 USD 73.20 | 1,893,242 |
| Prudential 654 | [CAVA](https://chartexchange.com/symbol/nyse-cava/historical/) | 54.10 | Aug 28 USD 66.94 | 49,241 |
| Prudential 1718 | [TIP](https://finance.yahoo.com/quote/TIP/history/) | 104.04 | Aug 28 USD 106.94 | 6,961,279 |
| Truist 1887 | [FIXD](https://finance.yahoo.com/quote/FIXD/history/) | 41.27 | Aug 31 USD 42.82 | 2,034,513 |
| Truist 5275 | [WLDN](https://chartexchange.com/symbol/nasdaq-wldn/historical/) | 73.88 | Aug 31 USD 87.95 | 101,966 |
| Prudential 3633 | [HSHP](https://www.quiverquant.com/stock/HSHP/historical-prices/) | 17.37 | [Sep 30 NOK 170.20](https://ca.finance.yahoo.com/quote/HSHP.OL/history/) | 1,068,434 |

The first four rows total $9,042,585 above the benchmark. Their filed values match the August calculation to the dollar. The two Truist rows total $2,136,479 above the benchmark. FIXD differs from the August calculation by $15 and WLDN matches exactly. For HSHP, 6,991 times the Oslo price rounds to 1,189,868 Norwegian kroner, which has the same digits as the filed dollar value. The dollar comparison uses the US listing. No NOK amount enters a dollar total.

Rows and dates were selected after screening for differences. Some quotes repeat on other days. These comparisons cannot establish which prices the filers used, the cause, a portfolio-wide estimate or any financial loss. No changes to the submissions are proposed.

## December 28 follow-up

[Prudential dates](prudential-dates.csv) includes all 24 non-option share rows for the 19 selected CUSIPs. We selected those securities after looking for price differences. This is an exploratory comparison. The 22 matching rows include the original four. Their filed $398,306,361 compares with $384,595,686 using September 30 closes, a $13,710,675 difference. Rows 1988 and 2666 for the same securities as 1989 and 2667 do not match the August 28 calculation and are excluded from both sums. The separate HSHP question is outside this sample.

The matching_dates column lists all exact whole-dollar matches for each row in the unadjusted Yahoo Finance daily closes we checked from August 26 through September 30, 2026. Five rows also matched another date. Three matched August 27 and two matched September 3. Quotes can repeat. This does not identify the dates actually used by the filer.

[Truist FIXD history](truist-fixd.csv) compares manager 12 and CUSIP 33740F805 over eight quarters. In the first six, quarter-end closes reproduce the filed amounts within $16. In June and September 2026 the previous month-end quotes reproduce the filings within $0 and $15 respectively. The quarter-end differences were $173,073 and $2,034,513. The latter is already included in the two-row Truist comparison above. Never add quarter-end snapshots as losses.

Use the daily Close column, for example [TIP](https://finance.yahoo.com/quote/TIP/history/) or [FIXD](https://finance.yahoo.com/quote/FIXD/history/), replacing the ticker with the CSV symbol. The script treats individual quote inputs as supplied and checks the SEC rows and both arithmetic comparisons. The optional matching_dates observations are descriptive and require the full price histories to recheck. No adjusted prices or dividend reinvestment enter the calculation.

Save the Prudential table as pru.xml and each full Truist EDGAR submission linked in its CSV under the period followed by .txt, such as 2026-06-30.txt. Use the original bytes. Run from the repository root

```sh
python3 examples/verify_dates.py /path/to/files
python3 -m unittest discover -s examples
```
