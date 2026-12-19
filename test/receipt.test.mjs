import test from 'node:test'
import assert from 'node:assert/strict'
import {generateKeyPairSync} from 'node:crypto'
const {privateKey,publicKey}=generateKeyPairSync('ed25519')
process.env.GERO_RECEIPT_KEY=privateKey.export({type:'pkcs8',format:'pem'})
const {call,registry}=await import('../lib/tools.mjs')
const {verifyReceipt,canonical}=await import('../lib/receipt.mjs')
const jwk=publicKey.export({format:'jwk'})

test('canonical JSON sorts keys at every level',()=>assert.equal(canonical({b:1,a:[{d:2,c:3}]}),'{"a":[{"c":3,"d":2}],"b":1}'))
test('arithmetic checks return a receipt that verifies',()=>{
  for(const [name,c] of Object.entries(registry)){
    const r=call(name,c.example)
    if(name.startsWith('verify_')){
      assert.ok(r.receipt,name)
      assert.equal(r.receipt.tool,name);assert.equal(r.receipt.status,r.status)
      assert.ok(verifyReceipt(r.receipt,c.example,r,jwk),name)
    }else assert.equal(r.receipt,undefined,name)
  }
})
test('a receipt fails for other arguments, an edited result or another key',()=>{
  const ex=registry.verify_invoice.example,r=call('verify_invoice',ex)
  assert.equal(verifyReceipt(r.receipt,{...ex,billed:'150.00'},r,jwk),false)
  assert.equal(verifyReceipt(r.receipt,ex,{...r,status:'match'==r.status?'above':'match'},jwk),false)
  const other=generateKeyPairSync('ed25519').publicKey.export({format:'jwk'})
  assert.equal(verifyReceipt(r.receipt,ex,r,other),false)
  assert.equal(verifyReceipt({...r.receipt,issued_at:'2020-01-01T00:00:00Z'},ex,r,jwk),false)
})
