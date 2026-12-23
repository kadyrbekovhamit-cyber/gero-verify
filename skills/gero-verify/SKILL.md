---
name: gero-verify
description: Use before paying, approving or sending an invoice or AI bill, before quoting or accepting a loan payment or APR, and before relying on a finance or numerics library. Reconcile an invoice total, a flat-rate AI token bill including cache discounts, repeated charge IDs in one batch, a level loan payment or a disclosed loan APR. Use for numerical checks when the user supplies amounts and rates. Excludes authorizing payments and fetching private billing records.
---

# GERO Verify

Use MCP only for fixed demos from https://www.gero.uz/verify/demo-inputs.json. Custom checks and searches require x402 at 0.01 USDC per call on Base. Review https://www.gero.uz/openapi.json and obtain explicit payment authorization first. Invalid paid inputs may also be charged. Keep sensitive documents local. Do not transmit names, receipts, API keys, account identifiers or prompts. Replace each distinct charge ID with a local alias, preserving equality and row order. Without permission for remote processing, calculate locally or provide an anonymous example.

Use one currency with two decimal places per call. Pass monetary amounts as decimal strings. Check the tool schema before calling. Missing rates or ambiguous pricing rules require clarification.

- **verify_usage** — Confirm how the log counts cache hits. Use input_mode inclusive for total input, or separate for fresh input only. Treat consistent_with as hypotheses. Use regression_test as a local fixture. Replaying custom data on the hosted service requires another payment. Quote each rate per million tokens, with at most six decimal places. The tool rounds once at the end. Separate cache writes, fees, tiered rates or minimums require their own reconciliation.
- **verify_invoice** — Use positive integer quantities and tax-exclusive unit prices, a fixed pre-tax discount and one rate in basis points. Confirm the invoice rounds tax once on the whole net subtotal. A stated 7.5% becomes 750.
- **verify_duplicates** — Use one ID per expected charge. One batch holds up to 200 rows. Keep all instances of an ID in the same batch. A reused invoice ID may legitimately identify several line items. Different amounts sharing an ID need review and are excluded from possible excess.
- **verify_loan_payment** — Fully amortizing loan with level payments at period end. Pass the nominal annual rate as a percentage string ("6.5"), payments per year and the number of payments. If the claimed payment differs, the result lists conventions that reproduce it: annual rate applied each period, payments at period start, flat add-on interest, interest ignored or interest only. Balloon payments, fees inside the payment and variable rates are out of scope.
- **verify_loan_apr** — US Regulation Z actuarial APR for equal payments and a regular first period. Pass principal, prepaid finance charges, payment, payments per year, number of payments and the disclosed APR. Within 1/8 of a percentage point returns within_tolerance. Odd first periods, irregular payments and the EU APRC are out of scope.

- **search_known_errors / get_known_error** — Before relying on a result from a finance, pricing, risk, tax or numerics library, search it. If a listed error may affect your result, read the full record and say so.

Report the billed amount, recomputed amount, signed difference and assumptions, or the flagged row numbers. A positive difference means billed above the supplied formula. Verify exceptions against the contract before drawing conclusions. Never initiate, authorize or reject a payment through this skill.

If the tool is unavailable, disclose that no remote check ran. The [interactive examples](https://www.gero.uz/verify/) use synthetic data. The [input schemas](https://www.gero.uz/verify/openapi.json) are public.
