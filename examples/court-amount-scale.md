# Checking a public sale amount

Run `node examples/court-amount-scale.mjs` and `node --test test/court-amount-scale.test.mjs` offline. The inputs are transcribed figures, so a later website correction will not change the example.

On 27 December 2026 we matched New Castle County case N24L-04-043 to the 13 May 2025 sale.

* [Delaware Superior Court Q–T list](https://www.courts.delaware.gov/superior/rightfulowner/sale_q_t1.aspx) displayed $16,300,794.00.
* [CourtConnect](https://courtconnect.courts.delaware.gov/cc/cconnect/ck_public_qry_doct.cp_dktrpt_docket_report?case_id=N24L-04-043) showed receipt SCU7168908 on 31 July 2025 as -$163,007.94. Compare the magnitude of this receipt only. The public docket is unofficial and includes later disbursements.
* The indexed excerpt of the [sheriff’s report, page 7](https://www.newcastlede.gov/ArchiveCenter/ViewFile/Item/3735#page=7) showed $400,000.00 for sale 25-002472. The original PDF was unavailable to our client. This cross-check is independent of the ratio.

The listed figure exceeds the sale price and is exactly 100 times the receipt magnitude. The difference is 1,613,778,606 cents. The flags prompt human review. They establish neither a cause nor any loss, payout or current balance. Recheck identifiers, receipt signs and later entries before interpreting any match.
