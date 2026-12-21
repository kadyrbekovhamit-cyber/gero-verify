// Node 20+. Request a price only. Never load a wallet, sign or retry.
import {Buffer} from 'node:buffer'
const url = 'https://www.gero.uz/api/x402/get_known_error'
const id = 'ql-zeroinflation-lagged-interp-offset'
const response = await fetch(url, {
  method: 'POST', redirect: 'error', signal: AbortSignal.timeout(30000),
  headers: {'Content-Type': 'application/json', 'X-Gero-Mode': 'demo'},
  body: JSON.stringify({id})
})
const header = response.headers.get('payment-required')
if (response.status !== 402 || !header) throw Error('Expected a 402 quote with PAYMENT-REQUIRED')
const quote = JSON.parse(Buffer.from(header, 'base64').toString('utf8'))
const offer = quote.accepts?.find(a =>
  a.scheme === 'exact' && a.network === 'eip155:8453' && a.amount === '10000' &&
  a.asset?.toLowerCase() === '0x833589fcd6edb6e08f4c7c32d4f71b54bda02913' &&
  a.payTo?.toLowerCase() === '0x4b9b5493dc97f0d2abdcd1f5f1eaf65404c7e669')
if (quote.x402Version !== 2 || !offer || quote.resource?.url !== url) {
  throw Error('Unexpected payment terms. Review manually.')
}
console.log(JSON.stringify({id, url, network: offer.network, price: '0.01 USDC', paid: false}))
