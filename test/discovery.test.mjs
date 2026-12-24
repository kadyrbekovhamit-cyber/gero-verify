import test from 'node:test'
import assert from 'node:assert/strict'
import fs from 'node:fs'
import {registry,call} from '../lib/tools.mjs'
const load=path=>JSON.parse(fs.readFileSync(new URL('../'+path,import.meta.url)))
test('discovery lists each paid POST route and accepts all published examples',()=>{
  const spec=load('openapi.json'), manifest=load('.well-known/x402')
  const routes=fs.readdirSync(new URL('../api/x402/',import.meta.url))
    .filter(n=>n.endsWith('.mjs')).map(n=>'/api/x402/'+n.slice(0,-4)).sort()
  assert.deepEqual(Object.keys(spec.paths).sort(),routes)
  assert.deepEqual(manifest.resources.slice().sort(),routes.map(r=>spec.servers[0].url+r))
  for(const route of routes){
    const op=spec.paths[route].post, name=route.split('/').pop()
    assert.equal(op.operationId,name)
    const body=op.requestBody.content['application/json']
    assert.deepEqual(body.schema,registry[name].inputSchema)
    assert.ok(call(name,body.example).status)
    assert.ok(op.responses[402])
    assert.equal(op['x-payment-info'].price.amount,'0.050000')
    assert.equal(op['x-payment-info'].price.currency,'USD')
  }
})

test('public service manifest quotes the production invoice route and price',async()=>{
  const {PAY_TO,PRICE}=await import('../lib/paid.mjs')
  const service=load('.well-known/x402-service.json')
  assert.equal(service.endpoint,'https://www.gero.uz/api/x402/verify_invoice')
  assert.ok(load('.well-known/x402').resources.includes(service.endpoint))
  assert.equal(service.payment.address,PAY_TO)
  assert.equal(service.payment.chain,'base')
  assert.equal(service.pricing.currency,'USDC')
  assert.equal('$'+service.pricing.base,PRICE)
})
test('A2A skills and x402 summaries describe the same billing tasks',()=>{
  const {skills}=load('.well-known/agent-card.json')
  const {paths}=load('openapi.json')
  for(const [id,phrase] of Object.entries({verify_invoice:'check invoice totals',verify_usage:'verify AI token bill',verify_duplicates:'duplicate charge detector'})){
    assert.ok(skills.find(s=>s.id===id).tags.includes(phrase))
    assert.ok(paths['/api/x402/'+id].post.summary.toLowerCase().includes(phrase.toLowerCase()))
  }
})
