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
    assert.equal(op['x-payment-info'].price.amount,'0.010000')
    assert.equal(op['x-payment-info'].price.currency,'USD')
  }
})
