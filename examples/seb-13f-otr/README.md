# Five SEB Form 13F counts match a single exclusion rule

Skandinaviska Enskilda Banken AB (publ), [CIK 1534653](https://data.sec.gov/submissions/CIK0001534653.json). Review date December 30, 2026.

## Five consecutive counts match the same exclusion

From June 2024 to June 2025 the number of filed rows minus the summary count exactly equals the number coded OTR in the investment discretion field. In order, those differences are 100, 102, 104, 108 and 104 entries. The [SEC instructions](https://www.sec.gov/about/forms/form13f.pdf) describe a total across information table entries. We tested the OTR exclusion as a numerical hypothesis.

For [June 2025](https://www.sec.gov/Archives/edgar/data/1534653/000153465325000009/0001534653-25-000009-index.htm) the amount reconciles too. The 1,034 rows sum to $22,958,873,987. Removing 104 OTR entries worth $38,136,464 leaves precisely the 930 entries and $22,920,737,523 on the summary. In the previous four quarters excluding OTR does **not** reconcile the value. The count pattern stops in September 2025 even though the table still includes 94 OTR entries.

[Disclosery](https://disclosery.com/filings/0001534653-25-000009) already shows the two totals. The question is whether the five quarter count pattern and the single exact dollar match reflect how the summaries were prepared.

## A separate test in March 2026

The [March information table](https://www.sec.gov/Archives/edgar/data/1534653/000153465326000005/0001534653-26-000005-index.htm) sums exactly to its cover. Its 346 entries consist of 169 identical pairs and eight singletons. The 169 pairs span 155 CUSIPs. Of the pairs, 128 have SOLE discretion and 41 have OTR. Retaining one copy of each distinct row gives $2,196,820,461 compared with $4,335,487,678 across all rows. That difference is a sensitivity measure only.

[InsiderFinance March](https://www.insiderfinance.io/institutions/funds/skandinaviska-enskilda-banken-ab-publ-1534653/2026-q1) and [June](https://www.insiderfinance.io/institutions/funds/skandinaviska-enskilda-banken-ab-publ-1534653/2026-q2) are the source of the displayed changes. [The 13F March](https://the13f.com/filings/0001534653/q1-2026/) provides a second view. NVDA goes from 3,550,602 shares to 2,128,849, down 40.04%. Against 1,775,301 shares, June is up 19.91%. In the first 100 entries on the June page, 72 comparisons reproduce the displayed change to within 0.005 percentage points using unadjusted counts. Eighteen of the 72 switch signs under one copy per identical row.

InsiderFinance flags reporting group comparability. The number of other included managers fell from one in December 2025 to zero in March 2026 and stayed at zero in June. Equal counts of managers cannot establish identical reporting scope. None of this resolves whether the two copies represent separate positions or establishes any trade, loss or valuation error.

The share comparison is mechanical. Of the 18 June sign changes, 16 had daily Yahoo Finance price histories with no split recorded from March 31 through June 30. GTLS and KVUE were unavailable in that check. Excluding those two leaves 16 reversals. The March panel also contains a reversal for HOLX whose split history could not be checked there. The sites may use different aggregation rules. The comparison does not assume the managers traded any of these shares.

The 47 filings cover 44 periods from December 2015 through September 2026. No amendment for any of the five count gaps or March 2026 appeared in the index. Values in history.csv use the original reporting units, including thousands of dollars for older submissions. Run python3 check.py for offline checks or pass a directory containing the 47 original submissions named by accession with a .txt extension.
