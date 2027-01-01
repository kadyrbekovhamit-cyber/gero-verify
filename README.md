# GERO Verify

**Check a dependency before merging, or a bill before approving it.** The [GitHub Action](https://github.com/marketplace/actions/gero-known-calculation-errors) scans dependency files locally against 378 documented calculation errors. [Run a fixed demo](https://www.gero.uz/verify/) for free. Each custom check or lookup costs **0.05 USDC on Base** via [x402](#paid-access-over-x402).

MCP, A2A, WebMCP and REST only run [published examples](https://www.gero.uz/verify/demo-inputs.json). Editing a value returns payment instructions without charging anything. The GitHub Action runs locally.

[![GERO Verify MCP tool-list grade on mcprush](https://mcprush.com/badge/gero-verify-mcp/card.svg)](https://mcprush.com/to/gero-verify-mcp?ref=badge)

| Start here | What you can check |
| --- | --- |
| [Add the Action to CI](#check-your-dependencies-in-github-actions) | Which pinned versions predate a known fix? |
| [Try a token bill](https://www.gero.uz/verify/#usage) | Did the bill count cache hits at full price? |
| [Import n8n or Postman examples](https://github.com/kadyrbekovhamit-cyber/gero-verify/tree/main/examples) | Does a hotel bill include a second transfer? |
| [Preview an x402 price](https://github.com/kadyrbekovhamit-cyber/gero-verify/tree/main/examples#preview-a-price-without-paying) | Optional USDC payments on Base for agents with a budget. |

**Example from QuantLib.** With a 91-day lag, a date mismatch produced an interpolation weight of 3.31 instead of 0.47. See the [upstream fix](https://github.com/lballabio/QuantLib/pull/3095). A dependency match is a reason to check the affected calculation. It does not establish that your application used it.

## Check a sample in one minute

> The bill says $6.50. Total input was 1,000,000 tokens including 800,000 cache hits. Output was 100,000 tokens. Rates per million were $5 fresh, $1 cached, $15 output. Use GERO Verify on these synthetic figures. What explains the difference?

The expected bill is **$3.30**. Applying the fresh rate to all input would account for the full **$3.20** difference. Try [the same example in your browser](https://www.gero.uz/verify/#usage). This is an illustrative rate card.

[Official MCP Registry](https://registry.modelcontextprotocol.io/v0.1/servers/uz.gero.www%2Fverify/versions/latest) · [Agent skill](skills/gero-verify/SKILL.md) · [Sample requests](verify/examples.json)

### Muse and other personal agents

[Personal Agent Protocol 1.0](https://www.gero.uz/.well-known/poppy.json) advertises signed-out web and MCP access. No user identity or session state is read from Poppy headers. The MCP endpoint has no checkout or payment authority. Discovery does not imply a verified directory listing.

For a free smoke test, ask Muse to open https://www.gero.uz/verify/#usage and run the fixed token example without paying. Both built-in input formats produce $3.30. The $6.50 bill is consistent with pricing cache hits at the fresh rate. That is a possible explanation, not proof.

Use `input_mode: "inclusive"` (default) when the input count includes cache hits. Use `"separate"` when input counts only fresh tokens. Confirm the provider convention first. The `mapping` and `breakdown` fields show how each amount was calculated. The `regression_test` object describes the original request and its expected result for a local test. Never automatically replay a paid request.

### Codex

```sh
codex mcp add gero-verify --url https://www.gero.uz/api/mcp
```

### Claude Code

```sh
claude mcp add --transport http gero-verify https://www.gero.uz/api/mcp
```

### Optional agent skill

The skill helps the agent select a tool and catch incompatible pricing assumptions. Review [the instructions](skills/gero-verify/SKILL.md) before installing. Connect the MCP endpoint separately if your client needs it.

```sh
npx skills add kadyrbekovhamit-cyber/gero-verify --skill gero-verify
```

## Tell your agent when to call it

Agents call a tool when their instructions name the moment for it. Paste this line into your agent's system prompt or `AGENTS.md`:

```text
Run only published examples over MCP. For custom inputs, validate the arguments, request an unsigned x402 quote and obtain explicit authorization before paying. Report any discrepancies to a person.
```

## Install as a plugin

Claude Code:

```
/plugin marketplace add kadyrbekovhamit-cyber/gero-verify
/plugin install gero-verify@gero
```

Codex:

```
codex plugin marketplace add kadyrbekovhamit-cyber/gero-verify
codex plugin add gero-verify@gero
```

Gemini CLI:

```
gemini extensions install https://github.com/kadyrbekovhamit-cyber/gero-verify
```

Each one connects the MCP server below and adds a skill that tells the agent when to call it.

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

## Browser agents

On the [demo page](https://www.gero.uz/verify/#usage), compatible browsers can discover all five tools through the experimental WebMCP API. The tools submit the supplied anonymous arguments to GERO over REST. Browser agent calls count under REST with a webmcp tag. Only the fixed examples run here. [Glama connector](https://glama.ai/mcp/connectors/uz.gero.www/verify)

## Try REST

```sh
curl https://www.gero.uz/api/verify \
  -H 'Content-Type: application/json' -H 'X-Gero-Mode: demo' \
  -d '{"name":"verify_usage","arguments":{"currency":"USD","input_tokens":1000000,"cached_tokens":800000,"output_tokens":100000,"input_per_million":"5","cached_per_million":"1","output_per_million":"15","billed":"6.50"}}'
```

The example returns `above`. The expected cost is $3.30. Only 200,000 input tokens are uncached ($1), 800,000 are cached ($0.80) and output costs $1.50. The difference is +$3.20.

[Full OpenAPI definitions](https://www.gero.uz/verify/openapi.json) · [Arguments for each tool](https://www.gero.uz/verify/examples.json) · [Monthly counts](https://www.gero.uz/api/verify-stats)

## Paid access over x402

**Opt-in only. Invalid arguments can also cost money.** [Check the price without a wallet](https://github.com/kadyrbekovhamit-cyber/gero-verify/tree/main/examples#preview-a-price-without-paying).

Agents that pay per call can use the same checks at `POST https://www.gero.uz/api/x402/<tool>` with the tool arguments as the JSON body, for example `/api/x402/verify_loan_apr`. A request without payment returns HTTP 402 with a `PAYMENT-REQUIRED` header (x402 v2): **$0.05 in USDC** on Base (`eip155:8453`); preview deployments also accept Base Sepolia (`eip155:84532`) for testing. Payments are verified and settled through the Coinbase CDP facilitator, with discovery metadata for the x402 Bazaar. The terms are repeated in the response body. The arguments are checked before the payment is used: malformed JSON (400), a body over 32 KiB (413) and invalid arguments (422) are not charged, and the reply names the fault and gives complete sample arguments. Each custom search and record lookup is billed separately.

## Known calculation errors

`search_known_errors` searches confirmed calculation errors in public finance, pricing, risk, tax, public-budget and numerics code (Goldman Sachs gs-quant, Google tf-quant-finance, ISDA CDM, QuantLib, FinancePy and others). Every record links a public pull request, issue or write-up. `get_known_error` returns the wrong and correct values, a minimal reproducing input, the impact, the fix and the upstream status. The data is in `data/known-errors.json` under [CC BY 4.0](data/LICENSE): use it freely, with credit to "GERO known calculation errors, https://www.gero.uz/verify/".

## Check your dependencies in GitHub Actions

The action scans the repository's dependency files and reports every dependency with a known calculation error, with the version that fixed it.

```yaml
# .github/workflows/known-errors.yml
on: [push, pull_request]
permissions:
  contents: read
jobs:
  known-errors:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v7
      - uses: kadyrbekovhamit-cyber/gero-verify@v1
        # with:
        #   fail-on: affected   # fail when a dependency is older than a fix or has an unfixed error
```

Each match becomes an annotation on the dependency line, with a table in the job summary. Verdicts:

- **older than the fix**: the pinned or locked version predates the release that fixed the error;
- **not fixed upstream**: the error is still open;
- **not released**: fixed on the main branch, not in a release yet;
- **requirement allows older versions**: a loose requirement such as `>=1.0` admits affected versions.

It reads Python (`requirements*.txt`, `pyproject.toml`, `setup.py`, `setup.cfg`, `Pipfile`, `Pipfile.lock`, `poetry.lock`, `uv.lock`, `pdm.lock`, conda `environment.yml`), npm (`package.json`, `package-lock.json`, `yarn.lock`, `pnpm-lock.yaml`), Maven and Gradle, Go modules, Composer, Swift packages, vcpkg and Conan. Lock files take precedence over loose requirements. The data ships with the action, so the scan sends nothing anywhere. To run it locally: `node action/check.mjs path/to/project`.

The first fixed version of each record comes from the release tags that contain the fix commit. Where a project stopped tagging releases, it comes from the first version set in the project file after the fix. Packages are matched by the names published on PyPI, npm and the other registries; [data/packages.json](data/packages.json) lists them.

## Signed receipts

Every arithmetic check result carries a `receipt`: an Ed25519 signature over the tool name, the verdict, the time and SHA-256 hashes of the arguments and of the result. A second party, such as another agent, a marketplace or an auditor, can confirm that GERO returned this verdict for these numbers without calling the service again. The public key is at `https://www.gero.uz/.well-known/gero-receipt-keys.json`.

To verify: remove `receipt` from the result, hash the canonical JSON (keys sorted at every level, no whitespace, UTF-8) of the arguments and of the result, compare the two hashes with the receipt, then check `signature` (base64url) over the canonical JSON of the receipt without `signature`. In Node.js, `verifyReceipt(receipt, arguments, result, publicJwk)` in [lib/receipt.mjs](lib/receipt.mjs) does all of this.

## A2A

The agent card is at `https://www.gero.uz/.well-known/agent-card.json`. `POST https://www.gero.uz/api/a2a` answers JSON-RPC `SendMessage` (A2A 1.0) and `message/send` (0.3) with one message. Send a data part `{"skill":"verify_invoice","arguments":{...}}`; any other message returns the list of skills and an example.

## How it works

| Tool | Check | Limits |
| --- | --- | --- |
| verify_invoice | Sum quantity × unit price, subtract a fixed discount, then add tax rounded once on that net amount. 750 basis points means 7.5%. | Positive integer quantities. One tax rate, no per-line tax rounding. |
| verify_usage | Use inclusive or separate cache counts, test possible billing mistakes and return a replay fixture. | Flat pricing. No provider lookup, tiers, tax, credits or extra charges. |
| verify_loan_payment | Level payment of a fully amortizing loan: nominal annual rate divided by payments per year, payments at period end, exact rational arithmetic, payment rounded half up to cents. A mismatch lists the conventions that reproduce the claimed figure. | Level payments only. No balloon, fees in the payment or rate changes. |
| verify_loan_apr | APR by the US Regulation Z actuarial method: amount financed is principal minus prepaid finance charges; disclosed APR within 1/8 of a percentage point is within tolerance (12 CFR 1026.22(a)(2)). Flags a disclosed APR that ignores the prepaid charges. | Equal payments, regular first period, no odd days. Not the EU APRC. |
| verify_duplicates | Group case-sensitive charge IDs in one batch. Rows start at 1. For same-amount repeats, sum all occurrences beyond the first. | A conflicting group is flagged and contributes zero to possible excess. Choose an ID that should be unique per charge. No cross-request history. |

Use one two-decimal currency per request. A three-letter code is a label. All money and rates are nonnegative decimal strings. Up to two decimal places for money and six for token rates. The service uses scaled integer arithmetic and rounds half up. Limits are 32 KiB and 200 rows per request. Invalid arguments return HTTP 422 or an MCP tool error.

A match means that the arithmetic agrees with the supplied inputs. Verify the original logs, agreement and applicable tax rules separately. Never release or refuse a payment based solely on this check. This service cannot initiate payments.

## Privacy and measurement

Send only anonymous numbers and opaque IDs. The application processes request data in memory and does not write invoices, prompts, event IDs, raw IPs or request bodies to its counter. The hosting provider may process connection metadata. For sensitive work, run the pure functions in `lib/checks.mjs` locally.

The server counts completed checks by UTC day, tool, outcome, transport and self-reported application. Optional headers are `X-Gero-Client` (claude, chatgpt, codex, cursor, gemini, n8n, copilot, webmcp, other) and `X-Gero-Install` (random 32 lowercase hex characters, never a credential). For paid x402 calls it also records the paying wallet address with a count and first/last dates, to count returning customers; the address is public on-chain. The private monthly summary records a truncated hash of this optional random installation tag, first/last dates and counts for up to 2,000 tags per month. Omit it to remain untagged.

Mode headers do not unlock custom checks. Fixed examples count as demos. These are best-effort counts, including retries and possibly bots. They cannot establish unique people or verified customers. A failed counter write leaves the calculation available with `X-Gero-Counted: no`. Anonymous public statistics exclude tags and client breakdown. Free hosting quotas apply.

## Run the tests

Use Node.js 22 or later. Run `npm ci --ignore-scripts` and `npm test`. Run `node generate.mjs` after schema changes. The API handlers use Vercel Functions. For optional telemetry connect a dedicated private Blob store in production. Keep credentials outside this repository.

GERO research by Xamit Kadirbekov and Daniyal Kadirbekov. Built with AI assistance.
