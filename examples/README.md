# Check a bill or reproduce a calculation error

These examples use synthetic inputs. No signup, API key, payment or scheduled job is required. The demos send only the sample arguments to GERO over HTTPS. Use opaque IDs and keep personal information out of requests.

## Try a hotel bill in n8n

[Download the workflow JSON](https://raw.githubusercontent.com/kadyrbekovhamit-cyber/gero-verify/main/examples/n8n.json) and [import the file into n8n](https://docs.n8n.io/workflows/export-import/). Run it manually. Inspect the output of each of the three HTTP nodes.

| Node | What to look for |
| --- | --- |
| Hotel invoice | Three nights at $80 plus a $20 transfer, less $15, total $245. A $265 bill is $20 high. |
| Repeated transfer | Rows 2 and 3 share an ID and amount. Check whether they refer to the same ride. |
| AI cache discount | $6.50 billed against $3.30 expected using the sample token rates. |

The first two warnings could describe the **same $20**. Count it once if confirmed. Check the original booking, refunds and any fees before contacting the supplier. Matching amounts alone do not prove a duplicate.

The workflow starts only on a manual run. It uses fixed samples, no credentials and no payment nodes. To adapt it, replace the sample body with anonymized fields from your workflow. Keep demo mode during testing. Route mismatches, missing data and timeouts to human review.

## Reproduce an error in Postman

[Download the collection](https://raw.githubusercontent.com/kadyrbekovhamit-cyber/gero-verify/main/examples/gero.postman_collection.json) and import the JSON into Postman. All seven requests use the free REST endpoint.

1. Run **Find a QuantLib interpolation bug**. Check for ID `ql-zeroinflation-lagged-interp-offset`.
2. Run **Read the reproduction and upstream fix**. Compare `wrong`, `correct` and `links.pr` with the [upstream change](https://github.com/lballabio/QuantLib/pull/3095).
3. Try the five bill and calculator requests. [Expected results](billing.json) include the exact inputs for regression tests.

## Preview a price without paying

Use x402 if your agent already purchases tools per call. The same lookup is also free over MCP and REST. The following command runs from a checkout of this repository with Node.js 20 or later.

```sh
node examples/quote.mjs
```

[Read the script](quote.mjs). It makes one unsigned request, checks the HTTP 402 offer for 0.01 USDC on Base and exits with `paid: false`. It never loads a wallet. The preview is a price check and returns no paid report.

For an authorized x402 client, first find the relevant record with free `search_known_errors`. Pass only the selected ID to the paid route.

```http
POST https://www.gero.uz/api/x402/get_known_error
Content-Type: application/json

{"id":"ql-zeroinflation-lagged-interp-offset"}
```

Validate the ID first. Even invalid arguments can be charged. Require explicit budget approval and verify the destination, token, network and amount before authorizing a payment. After a timeout, reconcile the transaction before any retry. Never include a private key in a request.
