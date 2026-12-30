# Prairie Advisory · Same put totals, two different comparisons with shares

For each of 25 CUSIPs with puts in the [September 2026 filing](https://www.sec.gov/Archives/edgar/data/2144052/000214405226000006/0002144052-26-000006-index.htm), compare the displayed put quantity with the same site's non-option share quantity. The former exceeds the latter for 21 names on [The 13F](https://the13f.com/filings/0002144052/q3-2026/) and none on [Disclosery](https://disclosery.com/funds/prairie-advisory-llc-2144052/2026q3). Both sites display the same put quantities for all 25.

## Reconciliation

Separate shares and puts by CUSIP before comparing the 365 records. Of 151 non-option identifiers, 149 occur twice with equal shares and value. Two appear once. The 13F displays one quantity for each pair and Disclosery displays the sum. Both agree on the singletons. For the 65 put entries, both websites display the sum within each identifier. In 13 groups there are two equal entries by quantity and value. In 11 groups of three to five, one largest entry equals the sum of the others on both measures. One group consists of a single row.

Abbott (ABT) has two lines of 5,615 shares and two puts referencing 5,200 shares each. The put total of 10,400 falls between 5,615 and 11,230. Altria (MO) has three put entries referencing 7,700, 8,300 and 600 shares. Both sites show 16,600. The equality 7,700 + 600 = 8,300 does not identify a subtotal.

As a control, [June](https://www.sec.gov/Archives/edgar/data/2144052/000214405226000003/0002144052-26-000003-index.htm) had 144 stock and 23 put entries without repeats within type. All quantities matched [The 13F](https://the13f.com/filings/0002144052/q2-2026/) and [Disclosery](https://disclosery.com/funds/prairie-advisory-llc-2144052/2026q2).

## Scope and replay

The [SEC FAQ](https://www.sec.gov/divisions/investment/13ffaq.htm) explains option reporting in underlying securities. These quantities do not measure contract counts or economic exposure. The table lacks strike and expiration details. Separate positions can coincide. The comparison cannot establish trades, the size of a hedge, losses or the manager's intent.

The [SEC submissions index](https://data.sec.gov/submissions/CIK0002144052.json) contained two holdings reports without amendments on December 30, 2026. Both XML tables matched the quarterly SEC data. The CSVs record observations on that date. Match The 13F by CUSIP and type, then Disclosery by ticker and type. Target was matched by full issuer name and type because the ticker was missing. The value fields are in reported dollars. Space-separated lists preserve SEC row order within each group.

Run `python3 check.py` to test both panels locally. For an independent replay, save the complete June and September submission files from EDGAR as their hyphenated accession numbers with a .txt suffix. Run `python3 check.py /path/to/files` to check the SHA-256 hashes, both covers and every source quantity and value.
