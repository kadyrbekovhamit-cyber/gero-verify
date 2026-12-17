# GERO Verify

Check 1 to 100 bills in a single run. Recompute an invoice after tax and discounts, compare an AI bill against token rates, or flag repeated charge IDs. The Actor writes one result per check in the same order as your input. It uses integer arithmetic and needs no provider API keys.

## Try a sample

The prefilled input runs three checks. At $0.01 per result, all three together cost $0.03. A duplicate scan counts as one result for the entire group of up to 200 events. Remove the other checks to try just one.

| Example | Billed | Expected | Difference |
| --- | ---: | ---: | ---: |
| Invoice after $10 discount and 7.5% tax | $155.00 | $150.50 | +$4.50 |
| AI bill including cache hits | $6.50 | $3.30 | +$3.20 |
| Repeated ID with two $14.50 entries | | | $14.50 possible excess |

The AI example has one million input tokens, including 800,000 cache hits, plus 100,000 output tokens. Fresh input costs $1, cached input costs $0.80 and output costs $1.50. Charging all input at the fresh rate would explain the discrepancy.

## Input

Use the input editor or pass a JSON object containing a checks array. Each check needs a name and an arguments object. This example produces one result.

```json
{"checks":[{"name":"verify_usage","arguments":{"currency":"USD","billed":"6.50","input_tokens":1000000,"cached_tokens":800000,"output_tokens":100000,"input_per_million":"5","cached_per_million":"1","output_per_million":"15"}}]}
```

- **verify_usage** takes total input including cache hits, cached input, output, and three prices per million tokens. It rounds the sum once. Use a single flat tier excluding other fees.
- **verify_invoice** takes currency, billed, lines such as [{"qty":2,"unit_price":"25.00"}], discount as a fixed amount and tax_bps as an integer. Use 750 for 7.5%. Tax applies once after the discount. Use zero for missing discounts or tax only when they do not apply.
- **verify_duplicates** takes currency and events such as [{"id":"a","amount":"4.50"},{"id":"a","amount":"4.50"}]. Each ID must identify one expected charge. Keep all occurrences of the same ID in one check. Different amounts sharing the same ID require manual review.

Use nonnegative decimal strings for money and rates. Use one two-decimal currency per check, up to six decimal places for rates, and integers for counts. Each invoice or duplicate check allows 200 rows. Each check can occupy up to 32 KiB. An invalid check stops the batch before output is written.

## Interpret the dataset

Each result includes a one-based row number, tool, currency and status. For invoices and usage, positive billed_minus_expected means the amount billed exceeds the computed total. For duplicates, flags identify one-based event rows. Conflicting amounts are excluded from possible excess. The Actor does not determine whether a charge was actually paid or contractually due.

Use anonymous figures and opaque IDs. The calculation runs inside the Actor container. Apify can retain run inputs and results. Do not send personal data, account numbers, credentials or prompts.
