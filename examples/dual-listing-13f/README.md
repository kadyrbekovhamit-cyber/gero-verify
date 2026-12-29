# What can a Form 13F option row tell us about units?

Two independent checks of public data as reviewed on 29 December 2026. See [Form 13F, Special Instructions 8 and 10](https://www.sec.gov/about/forms/form13f.pdf#page=6) and the [SEC FAQ](https://www.sec.gov/rules-regulations/staff-guidance/frequently-asked-questions-about-form-13f). The public table refers to the underlying security for both value and quantity. Threshold calculations have a different rule. We use unadjusted US closes as a common reference. These comparisons cannot establish the correct reportable contract population, financial losses, option premiums, intent, NAV or a required correction amount.

## Millennium Management LLC (1273087)

[September table](https://www.sec.gov/Archives/edgar/data/1273087/000127308726000011/MLP_Filing_20260930.xml), rows 545–547. The stock row reports 993,727 AstraZeneca ordinary shares worth 160,457,099. At $161.47 per share the product rounds to that value. The two option rows give this result when evaluated as plain numbers:

* Call: 90,100 × 161.47 + 100,000 × 12,280 = 1,242,548,447.
* Put: 113,600 × 161.47 + 40,000 × 12,280 = 509,542,992.

161.47 is the New York close in dollars and 12,280 the London close in **pence**. Adding numbers in different currencies without conversion is a diagnostic experiment. For 343,700 shares the all-US reference is $55,497,239. The filed sum exceeds this reference by $1,696,594,200. This is a sensitivity comparison.

[AstraZeneca's listing change](https://www.astrazeneca.com/media-centre/press-releases/2026/astrazeneca-begins-trading-on-NYSE.html) took effect on 2 February 2026. We keep earlier ADR rows separate. [ICE](https://www.ice.com/products/38716781/AstraZeneca-PLC) describes a normal London option size of 1,000 shares and pricing in pence. There can be adjustments. The same formula reproduces all six ordinary-share option rows for March, June and September, including a US-only call in June. All three put rows yield exactly 40,000 in the London term. For each row the test exhausts all feasible 1,000-share splits. Contract venues, multipliers and the actual currency treatment are unobserved.

We first screened all 2,013 September option rows. Of 1,675 positive SH rows with a unique same-CUSIP positive SH stock position, 79 had non-overlapping price intervals. 23 were more than 10% away from the same-filing stock price. Two Boston Scientific options match the US close exactly. GRAB and BULL remain unresolved. For the other 19 we found 11 direct non-US price matches and eight exact mixed matches. Candidate quotes were explored after screening. A fit is evidence of numeric consistency only. In particular the venue, holdings split and cause cannot be inferred uniquely across alternative models.

For reported value v and quantity q and two price numbers U and L, the inferred second quantity is (v − qU)/(L − U). We accept a nonzero second term only if both quantities are nonnegative multiples of 100 and the equality holds exactly. The 100-unit grid is an analytical filter. We do not assume all options have the same contract size.

## Fifth Third Bancorp (35527)

[September table](https://www.sec.gov/Archives/edgar/data/35527/000119312526449610/60236.xml), rows 3734–3735 and 3756–3757. Standex and Stryker puts show 1,100 and 7,200 units. The filed values add to $184,250 against a $2,283,174 US underlying reference.

|2026 quarter end|SH puts|Filed sum|Quantity × US close|Reference minus filed|
|---|---:|---:|---:|---:|
|March|3|166,600|4,140,069|3,973,469|
|June|4|173,510|13,903,310|13,729,800|
|September|2|184,250|2,283,174|2,098,924|

Every pair differs by more than 10% even against its own same-filing stock row. The five 2025 puts have PRN quantities and are excluded. No inference about premiums, contract adjustments or unreported holdings. Quarterly snapshots may refer to the same position and should not be added together.

## History and replay

* jobs.csv contains the [Fifth Third](https://data.sec.gov/submissions/CIK0000035527.json) and [Millennium](https://data.sec.gov/submissions/CIK0001273087.json) indexes filtered to forms beginning with 13F, including all linked historical chunks. The 120 Fifth Third documents cover 111 dates from March 1999, including six amendments and two notices. Millennium has 89 documents for 81 dates, including eight amendments. Its index jumps from December 2003 to December 2006. No interpolation. Scope is these CIKs only. Both run through September 2026. Last indexed amendments filed February 2017 and August 2019 respectively. No 2025–26 amendment found.
* 111 XML tables from June 2013. xml.csv counts rows, reported totals, sums and screening results separately for each accession including restatements. All six 2026 summaries reconcile. Some older Fifth Third summaries differ. Values before January 2023 retain historical units. legacy.csv is a limited text search for Standex and Stryker at Fifth Third and AstraZeneca at Millennium across the remaining 98 documents. This is not a full reconstruction of old option books.
* options.csv includes Fifth Third option rows, Millennium AstraZeneca by the two identifiers and all September 2026 Millennium options. Row numbers start at one. Blank tests mean no eligible pair. We require a unique positive non-option SH row for the exact CUSIP. For quantities q,n and values v,w the rounded intervals are disjoint if 2|nv−qw| > n+q. The relative screen uses 10|nv−qw| > qw with w positive.
* comparisons.csv shows each tested 2026 result. prices.csv contains the quote inputs from Yahoo Finance historical Close, e.g. [AZN](https://finance.yahoo.com/quote/AZN/history/) and [AZN.L](https://finance.yahoo.com/quote/AZN.L/history/). Use the listed tickers and dates, local exchange time. Preserve the third decimal for Milan. Data providers can revise history.
* [The 13F](https://the13f.com/filings/0001273087/q3-2026/) and [its Fifth Third page](https://the13f.com/filings/0000035527/q3-2026/) already display the values. We make no claim of priority.

Run in this directory with Python 3.10+ and assertions enabled.

    python3 check.py
    python3 -m unittest -v

For a full SEC replay, save each of the 211 public inputs in sources.csv to DATA/file using its relative path, following SEC fair access guidance. Two filings use separate XML documents because the combined submission was unavailable. The replay checks hashes and every extracted record.

    python3 replay.py DATA

Optional quote check: save public Yahoo chart JSON for each ticker as DATA/TICKER.json with daily data spanning each source date (chart endpoint /v8/finance/chart/TICKER, interval=1d). Use a fixed date window covering 2026 if the default rolling year no longer contains these dates.

    python3 quotes.py DATA
