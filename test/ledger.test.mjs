// Paid-call bookkeeping: every settled payment gets its own ledger file, failures are logged rather than
// hidden, and the Bazaar catalog text describes the endpoint instead of instructing an agent.
// Vercel Blob and the x402 packages are replaced with in-memory fakes; nothing leaves the machine.
import {test} from 'node:test'
import assert from 'node:assert/strict'
import {registerHooks} from 'node:module'

const fakes=new Map([
  ['@vercel/blob',`export class BlobPreconditionFailedError extends Error {}
    const store=globalThis.blobStore??=new Map()
    export const get=async(k)=>store.has(k)?{stream:new Blob([store.get(k)]).stream(),blob:{etag:'e'+store.get(k).length}}:null
    export const put=async(k,s,o)=>{
      if(globalThis.failWrites?.(k))throw Error('offline')
      if(store.has(k)&&o.allowOverwrite===false)throw Error('exists')
      store.set(k,s)}
    export const list=async({prefix})=>({blobs:[...store.keys()].filter(k=>k.startsWith(prefix)).map(pathname=>({pathname})),hasMore:false})`],
  ['@x402/core/http',`export class HTTPFacilitatorClient {}
    export const prepareHttpServer=()=>({init:async()=>{}})
    export class x402HTTPResourceServer {
      async processHTTPRequest(){return {type:'payment-verified',paymentPayload:{payload:{authorization:{from:'0x'+'A'.repeat(40)}}}}}
      async processSettlement(){return {success:true,headers:{},network:'eip155:8453',transaction:'0x'+(globalThis.txDigit??'1').repeat(64),
        extensionResponses:{bazaar:{status:'rejected',rejectedReason:'metadata reads as an instruction'}}}}
    }`],
  ['@x402/core/server','export class x402ResourceServer {register(){return this} registerExtension(){return this}}'],
  ['@x402/evm/exact/server','export class ExactEvmScheme {}'],
  ['@coinbase/x402','export const createFacilitatorConfig=()=>({})'],
  ['@x402/extensions/bazaar','export const declareDiscoveryExtension=()=>({}); export const bazaarResourceServerExtension={}']
])
registerHooks({resolve(name,context,next){
  if(fakes.has(name))return {url:'data:text/javascript,'+encodeURIComponent(fakes.get(name)),shortCircuit:true}
  return next(name,context)}})
process.env.BLOB_READ_WRITE_TOKEN='fake'
delete process.env.GERO_RECEIPT_KEY

const {paid,routes,CATALOG,PAID,bazaarOutcome}=await import('../lib/paid.mjs')
const {report,parseLedger}=await import('../lib/meter.mjs')
const {registry}=await import('../lib/tools.mjs')

async function pay(tool){
  const res={headers:{},setHeader(k,v){this.headers[k]=v},end(buf){this.body=JSON.parse(buf)}}
  await paid(tool)({headers:{},method:'POST',body:registry[tool].example},res)
  return res
}
const ledgerFiles=()=>[...globalThis.blobStore.keys()].filter(k=>k.startsWith('payments/'))

test('each settled payment is booked with its transaction and the Bazaar verdict',async()=>{
  globalThis.blobStore.clear();globalThis.failWrites=null;globalThis.txDigit='1'
  const res=await pay('verify_duplicates')
  assert.equal(res.statusCode,200)
  const files=ledgerFiles()
  assert.equal(files.length,1)
  const entry=JSON.parse(globalThis.blobStore.get(files[0]))
  assert.equal(entry.tool,'verify_duplicates')
  assert.equal(entry.tx,'0x'+'1'.repeat(64))
  assert.equal(entry.payer,'0x'+'a'.repeat(40))
  assert.equal(entry.mode,'live')
  assert.deepEqual(entry.bazaar,{status:'rejected',rejectedReason:'metadata reads as an instruction'})
  const stats=await report()
  assert.equal(stats.paid,1)
  assert.equal(stats.ledger.payments,1)
  assert.deepEqual(stats.ledger.transactions,['0x'+'1'.repeat(64)])
})

test('a failed counter write still books the payment and is logged, not hidden',async()=>{
  globalThis.blobStore.clear();globalThis.txDigit='2'
  globalThis.failWrites=k=>k.startsWith('counts/')
  const logged=[];const original=console.error;console.error=(...a)=>logged.push(a.join(' '))
  try{
    const res=await pay('verify_loan_apr')
    assert.equal(res.statusCode,200)
  }finally{console.error=original}
  assert.equal(ledgerFiles().length,1)
  assert.ok(logged.some(l=>l.includes('counter write failed')&&l.includes('0x'+'2'.repeat(64))))
  globalThis.failWrites=null
})

test('a failed ledger write is logged with the transaction hash',async()=>{
  globalThis.blobStore.clear();globalThis.txDigit='3'
  globalThis.failWrites=k=>k.startsWith('payments/')
  const logged=[];const original=console.error;console.error=(...a)=>logged.push(a.join(' '))
  try{await pay('verify_invoice')}finally{console.error=original}
  assert.ok(logged.some(l=>l.includes('ledger write failed')&&l.includes('0x'+'3'.repeat(64))))
  globalThis.failWrites=null
})

test('ledger file names parse back, tool names with underscores included',()=>{
  const tx='0x'+'f'.repeat(64)
  assert.deepEqual(parseLedger(['payments/2026-12/2026-12-20T10-00-00-000Z_verify_loan_payment_'+tx+'.json','counts/2026-12.json']),
    [{at:'2026-12-20T10-00-00-000Z',tool:'verify_loan_payment',tx}])
})

test('Bazaar catalog text covers every paid route and reads as a description',()=>{
  for(const name of PAID){
    assert.ok(CATALOG[name],name)
    const route=routes['POST /api/x402/'+name]
    assert.ok(route.description.startsWith('GERO Verify '+name+': '),name)
    assert.doesNotMatch(route.description,/\b(use (before|after|when)|you should|always|never|ignore|must)\b/i,name)
    assert.ok(route.tags.length>=5&&route.tags.every(t=>typeof t==='string'&&t===t.toLowerCase()),name)
  }
})

test('bazaarOutcome keeps only the allowlisted fields',()=>{
  assert.equal(bazaarOutcome(undefined),null)
  assert.deepEqual(bazaarOutcome({bazaar:{status:'success',secret:'x'}}),{status:'success'})
})
