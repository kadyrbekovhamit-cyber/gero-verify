# GERO Verify

Try the [interactive examples](https://www.gero.uz/verify/) or connect your agent to an independent arithmetic check before reviewing a bill. Free access during this research pilot. No login or payment.

## Connect over MCP

Use a remote Streamable HTTP server. In clients that accept this JSON format, add the following entry.

```json
{
  "mcpServers": {
    "gero-verify": {
      "type": "http",
      "url": "https://www.gero.uz/api/mcp"
    }
  }
}
```

Stateless JSON responses. Supports MCP 2025-03-26, 2025-06-18 and 2025-11-25. Use a native or server-side client. Browser requests from other origins are rejected.

## Try REST

```sh
curl https://www.gero.uz/api/verify \
  -H 'Content-Type: application/json' -H 'X-Gero-Mode: demo' \
  -d '{"name":"verify_usage","arguments":{"currency":"USD","input_tokens":1000000,"cached_tokens":800000,"output_tokens":100000,"input_per_million":"5","cached_per_million":"1","output_per_million":"15","billed":"6.50"}}'
```

The example returns `above`. The expected cost is $3.30. Only 200,000 input tokens are uncached ($1), 800,000 are cached ($0.80) and output costs $1.50. The difference is +$3.20.

[Full OpenAPI definitions](https://www.gero.uz/verify/openapi.json) · [Arguments for each tool](https://www.gero.uz/verify/examples.json) · [Monthly counts](https://www.gero.uz/api/verify-stats)

## How it works

| Tool | Check | Limits |
| --- | --- | --- |
| verify_invoice | Sum quantity × unit price, subtract a fixed discount, then add tax rounded once on that net amount. 750 basis points means 7.5%. | Positive integer quantities. One tax rate, no per-line tax rounding. |
| verify_usage | Subtract cached tokens from total input, apply three supplied per-million rates and round the total once. | Flat pricing. No provider lookup, tiers, tax, credits or extra charges. |
| verify_duplicates | Group case-sensitive charge IDs in one batch. Rows start at 1. For same-amount repeats, sum all occurrences beyond the first. | A conflicting group is flagged and contributes zero to possible excess. Choose an ID that should be unique per charge. No cross-request history. |

Use one two-decimal currency per request. A three-letter code is a label. All money and rates are nonnegative decimal strings. Up to two decimal places for money and six for token rates. The service uses scaled integer arithmetic and rounds half up. Limits are 32 KiB and 200 rows per request. Invalid arguments return HTTP 422 or an MCP tool error.

A match means that the arithmetic agrees with the supplied inputs. Verify the original logs, agreement and applicable tax rules separately. Never release or refuse a payment based solely on this check. This service cannot initiate payments.

## Privacy and measurement

Send only anonymous numbers and opaque IDs. The application processes request data in memory and does not write invoices, prompts, event IDs, raw IPs or request bodies to its counter. The hosting provider may process connection metadata. For sensitive work, run the pure functions in `lib/checks.mjs` locally.

The server counts completed checks by UTC day, tool, outcome, transport and self-reported application. Optional headers are `X-Gero-Client` (claude, chatgpt, codex, cursor, gemini, n8n, copilot, other) and `X-Gero-Install` (random 32 lowercase hex characters, never a credential). The private monthly summary records a truncated hash of this optional random installation tag, first/last dates and counts for up to 2,000 tags per month. Omit it to remain untagged.

Use `X-Gero-Mode: test` or `demo` for trials. The page sends demo. Other calls count as live. These are best-effort counts, including retries and possibly bots. They cannot establish unique people or verified customers. A failed counter write leaves the calculation available with `X-Gero-Counted: no`. Anonymous public statistics exclude tags and client breakdown. Free hosting quotas apply.

## Run the tests

Use Node.js 22 or later. Run `npm ci --ignore-scripts` and `npm test`. Run `node generate.mjs` after schema changes. The API handlers use Vercel Functions. For optional telemetry connect a dedicated private Blob store in production. Keep credentials outside this repository.

GERO research by Xamit Kadirbekov and Daniyal Kadirbekov. Built with AI assistance.
