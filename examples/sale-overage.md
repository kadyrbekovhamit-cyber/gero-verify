# Compare a tax sale price and its overage

Save the HTML from the [Douglas County Tax Commissioner](https://douglastax.org/excess-funds) locally as douglas.html. From the repository root run the following with Python 3.8 or newer.

```sh
python3 -B -m unittest discover -s examples -p test_sale_overage.py
python3 -B examples/sale_overage.py douglas.html
```

On December 27, 2026 we found 484 rows, 9 marked NONE for overage and 475 comparable pairs. One row showed an overage greater than the sale price. Parcel 07261820005 on July 2, 2013 showed $1,900.00 and $14,826.36 respectively for price and overage. The gap was $12,926.36. Claimed was YES. Later versions of the page may differ.

See page 2 of the county's [June 2023 list](https://douglastax.org/pdf/2023/06/EXCESS-FUNDS-FILE-FOR-PDF-3.pdf#page=2) and [December 2026 list](https://douglastax.org/pdf/2026/12/EXCESS-FUNDS-FILE-FOR-PDF.pdf#page=2). These are editions of the same list. Only a separate sale and distribution record can resolve the figures. This test flags an internal inconsistency. It cannot establish a loss, an amount available to claim or which field to change.

The script reads one local HTML file. Keep the source private as it includes party names. The tests use synthetic placeholders for both parties.
