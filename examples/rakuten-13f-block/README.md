# Rakuten Investment Management · the 33-row block and its price date

Checked 30 December 2026. This example compares public records and display conventions. It cannot establish the manager’s intended holdings, transactions, losses or the cause of any discrepancy.

## Source check

The [SEC submissions index](https://data.sec.gov/submissions/CIK0002062680.json) returned 26 holdings reports and no amendments under CIK 2062680. The first period is December 2019 and the last September 2026. December 2024 and June 2025 are absent from this index. We compared all 26 original XML tables with [SEC bulk data](https://www.sec.gov/data-research/sec-markets-data/form-13f-data-sets) and verified the cover totals. Each row comparison includes all XML leaf names and trimmed text, including discretion and voting authority. Positions are one-based in SEC XML order.

In the [March 2026 report](https://www.sec.gov/Archives/edgar/data/2062680/000089843226000355/0000898432-26-000355-index.htm), rows 430–462 match 477–509 in order. They total $21,032,567,259 per copy. The table contains 509 rows worth $49,190,635,342. Keeping one copy per exact row yields 476 rows worth $28,158,068,083. March is the only internal exact repetition in these 26 reports. Separate rows sharing only a CUSIP remain separate.

Every one of the 33 rows also appears in [September](https://www.sec.gov/Archives/edgar/data/2062680/000089843225000856/0000898432-25-000856-index.htm) and [December 2025](https://www.sec.gov/Archives/edgar/data/2062680/000089843226000121/0000898432-26-000121-index.htm). All 47 entries in March rows 430–476 occur in December.

## Why removing one copy is insufficient

For each of the 33 securities, multiply the September 29, 2025 US closing price in then-current units by reported shares and discard fractional dollars. All 33 values reproduce exactly. Only one implied price matches September 30. None match December 30–31 or March 30–31. A different local cutoff could explain a nearby session. These calculations do not determine the pricing convention or prove how the records were produced. See [Form 13F, instruction 8](https://www.sec.gov/files/form13f.pdf).

block.csv uses the Yahoo Finance daily close field, excluding dividend adjustments. Reverse two later splits before rounding to cents, [HDV ×5](https://infomemo.theocc.com/infomemos?number=58762) and [SOXX ×3](https://infomemo.theocc.com/infomemos?number=60137). ChartExchange prices in the two Chart columns retain split-adjusted units as displayed. September 29 agrees within half a cent per adjusted share on all 33. ChartExchange rounds the two split series before conversion, limiting precision. On March 31 the sources also differ for VGLT ($55.35 versus $55.36). Neither figure matches the implied $56.98.

## What readers saw

[InsiderFinance March](https://www.insiderfinance.io/institutions/funds/rakuten-investment-management-inc-2062680/2026-q1) and [Disclosery March](https://disclosery.com/funds/rakuten-investment-management-inc-2062680/2026q1) show 94,959,476 VTI shares. [The 13F](https://the13f.com/filings/0002062680/q1-2026/) already shows 47,479,738. The single count was public. Our analysis connects the repeated rows to prior filings, a common price date and the subsequent changes.

For the first 100 [June InsiderFinance](https://www.insiderfinance.io/institutions/funds/rakuten-investment-management-inc-2062680/2026-q2) entries, match unambiguous SEC issuer and class to CUSIP and verify quantity. Aggregate SH excluding options. Omit missing bases, split markers or percentages outside 0.005 point of the reported-count calculation. Of 96 comparable entries, nine displayed cuts become increases if one copy is retained. This is a sensitivity test on raw counts in a site-ordered sample. No inference about actual holdings or internal code follows.

## Reproduction

Run `python3 check.py` without optimization. For XML verification place the 26 complete submissions linked in history.csv in a directory with their original filenames and run `python3 check.py /path/to/directory`. The checks need only the standard library. sources.csv provides URLs and snapshot hashes for market data and displays. Dynamic responses can change. Keep CUSIPs as text.
