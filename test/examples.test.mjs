import test from 'node:test'
import assert from 'node:assert/strict'
import {readFileSync} from 'node:fs'
import {call} from '../lib/tools.mjs'
import {check} from '../lib/checks.mjs'

const load = name => JSON.parse(readFileSync(new URL('../examples/' + name, import.meta.url)))
const bills = load('billing.json')
const endpoint = 'https://www.gero.uz/api/verify'

test('billing examples reproduce the documented amounts and clear on correction', () => {
  assert.equal(bills.length, 5)
  for (const row of bills) {
    const args = structuredClone(row.arguments)
    assert.deepEqual(check(row.name, args), row.result)
    if (args.events) args.events.pop()
    else args['claimed_payment' in args ? 'claimed_payment' : 'billed'] = row.result.expected
    assert.equal(check(row.name, args).status, args.events ? 'clear' : 'match')
  }
})

test('manual n8n workflow sends only demo samples to free REST', () => {
  const flow = load('n8n.json')
  assert.equal(flow.active, false)
  const [start, ...nodes] = flow.nodes
  assert.equal(start.type, 'n8n-nodes-base.manualTrigger')
  assert.deepEqual(flow.connections[start.name].main[0].map(edge => edge.node), nodes.map(n => n.name))
  assert.equal(nodes.length, 3)
  for (const [i, n] of nodes.entries()) {
    assert.equal(n.type, 'n8n-nodes-base.httpRequest')
    assert.equal(n.credentials, undefined)
    const p = n.parameters
    assert.equal(p.url, endpoint)
    assert.equal(p.method, 'POST')
    assert.ok(p.headerParameters.parameters.some(h => h.name === 'X-Gero-Mode' && h.value === 'demo'))
    const {name, arguments: args} = JSON.parse(p.jsonBody)
    assert.deepEqual(check(name, args), bills[[0, 1, 3][i]].result)
  }
})

test('Postman demo covers search, record and five free checks', () => {
  const collection = load('gero.postman_collection.json')
  assert.equal(collection.auth.type, 'noauth')
  const out = collection.item.map(({request: r}) => {
    assert.equal(r.url, endpoint)
    assert.equal(r.method, 'POST')
    assert.ok(r.header.some(h => h.key === 'X-Gero-Mode' && h.value === 'demo'))
    const {name, arguments: args} = JSON.parse(r.body.raw)
    if (name.startsWith('verify_')) return check(name, args)
    return call(name, args)
  })
  assert.equal(out[1].id, 'ql-zeroinflation-lagged-interp-offset')
  assert.ok(out[0].results.some(r => r.id === out[1].id))
  assert.deepEqual(out.slice(2), bills.map(b => b.result))
})
