# Two ways to read Oaktree’s Indivior position

Run `python3 check.py` to test the included data offline. This checks the arithmetic and filing versions. The SEC links below let readers verify the extracts separately.

[September 2025 Form 13F](https://www.sec.gov/Archives/edgar/data/949509/000094950925000007/0000949509-25-000007-index.htm), row 80, reports 257,785,398 common shares worth $10,692,053. Sole voting authority is also 257,785,398. The figures imply $0.04148 per share.

1. In the [November 13 Schedule 13D/A](https://www.sec.gov/Archives/edgar/data/1790787/000114036125042045/xslSCHEDULE_13D_X01/primary_doc.xml), Item 5 gives four direct holdings totaling 8,745,084. Counting all reporting persons would duplicate interests. Item 5(c) lists nine sales after September 30 totaling 1,946,969 shares (sales.csv).
2. Assuming comparable holdings and no other changes, adding back those sales gives 10,692,053 shares, exactly the number filed as dollars. The aggregate covers the group, not Oaktree Capital Management alone. Beneficial ownership and investment discretion can differ.
3. The [September 30 closing price](https://chartexchange.com/symbol/nasdaq-indv/historical/) and the peer median were $24.11. Multiplication gives $257,785,397.83, rounding to the filed share count. The alternative value exceeds the reported one by $247,093,345. This is a conditional difference in one disclosure. It does not establish a loss or an error in a client account.
4. From June’s 11,009,125 shares, the quarterly change is +246,776,273 as filed or −317,072 under that interpretation. Neither measure identifies actual trades.

## Versions and coverage

[SEC submissions for CIK 949509](https://data.sec.gov/submissions/CIK0000949509.json) reviewed through December 31, 2026 US time. history.csv links all 176 indexed Form 13F submissions including 66 amendments. We searched the raw filings for Indivior and G4766E116, 04546C106 or 45579U109, then extracted the 12 matching XML rows in positions.csv. Row numbers start at one. The September 2026 notice contains no holdings table. No exit can be inferred.

We found no September 2025 amendment. For March 2026 the May 19 restatement reversed the two figures with a $1 difference in value. The May 20 restatement exactly reversed them and changed the identifier to 45579U109. The [January 2026 reorganization](https://classic.nasdaqtrader.com/TraderNews.aspx?id=ECA2026-48) occurred after the September observation.

For peers.csv we used the [SEC Form 13F data sets](https://www.sec.gov/data-research/sec-markets-data/form-13f-data-sets), September–November 2025 archive. Filter to original September 30 13F-HR reports, G4766E116, SH, no put/call, positive quantity and at least $10,000. Keep the largest qualifying row by value per other CIK. Of 164, 154 imply $24.11 to the cent.

## Prior observations

[Disclosery](https://disclosery.com/filings/0000949509-25-000007) and [The 13F](https://the13f.com/filings/0000949509/q3-2025/) already flag the price. [SECWatch](https://www.reddit.com/r/SECWatch/comments/1owkn30) previously derived 10,692,053 shares before the sales. [AlphaBaseline](https://alphabaseline.com/s/INDV/p/2025q3) showed a 2,241.6% increase at review. We make no priority claim. This test connects the ownership calculation, price, direction of change and later amendments. Only the filer can confirm the intended September figures.
