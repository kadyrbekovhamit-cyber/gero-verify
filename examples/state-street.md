# A dividend timing check for two 13F holdings

We selected NVIDIA and Coca-Cola after seeing September 2026 differences and followed them back four quarters in State Street Corporation filings. The sample is exploratory.

[Ten observations and sources](state-street.csv) · [Python verifier](state_street.py)

Save each distinct SEC full submission linked in the filing and original_url columns under its original accession filename in one folder. Six .txt files cover five reporting dates, including both June 2026 versions. Use unmodified bytes.

Run from the repository root with Python 3.10 or newer.

    python3 examples/state_street.py /path/to/filings
    python3 -m unittest discover -s examples -p test_state_street.py

The verifier checks SHA-256, reporting period, count and sum against each cover, then selects the sole non-option share row per CUSIP. It also compares the two June positions with the original submission. Row numbers start at one. Dates and unadjusted daily closes are supplied inputs. Cross-check the Close column on [NVDA](https://finance.yahoo.com/quote/NVDA/history/) and [KO](https://finance.yahoo.com/quote/KO/history/) and the linked issuer payment announcements. last_ex is the ex-dividend date.

For each row subtract shares times the closing price rounded to the nearest dollar from the filed value. Divide that difference by the share count and the declared cash dividend per share. Seven payments were scheduled after quarter-end and these ratios ranged from 97% to 99%. For the three paid by quarter-end the dollar differences were zero. The issuer dates describe scheduled payments. They cannot identify who was entitled to receive a distribution.

This comparison cannot determine the filer's pricing method, establish a filing error, measure loss or imply any effect on clients. Do not sum snapshots across dates.
