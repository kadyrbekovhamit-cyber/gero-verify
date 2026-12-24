// The paid route end to end: the real x402 server code against a local stand-in for the facilitator.
import {test,before,after} from 'node:test'
import assert from 'node:assert/strict'
import {createServer} from 'node:http'
import {readFileSync} from 'node:fs'
const calls=[]
const read=async req=>{let s='';for await(const c of req)s+=c;return s}
const facilitator=createServer(async(req,res)=>{
  const path=req.url.split('/').pop();await read(req);calls.push(path)
  res.setHeader('content-type','application/json')
  res.end(JSON.stringify(path==='supported'
    ?{kinds:['eip155:8453','eip155:84532'].map(network=>({x402Version:2,scheme:'exact',network})),extensions:[],signers:{}}
    :path==='verify'?{isValid:true,payer:'0x'+'a'.repeat(40)}
    :{success:true,payer:'0x'+'a'.repeat(40),transaction:'0x'+'1'.repeat(64),network:'eip155:8453'}))
})
let server,base,registry,PRICE,PAY_TO
before(async()=>{
  await new Promise(r=>facilitator.listen(0,'127.0.0.1',r))
  for(const k of ['CDP_API_KEY_ID','CDP_API_KEY_SECRET','BLOB_READ_WRITE_TOKEN','VERCEL_ENV'])delete process.env[k]
  process.env.X402_FACILITATOR_URL='http://127.0.0.1:'+facilitator.address().port
  const m=await import('../lib/paid.mjs');({PRICE,PAY_TO}=m);({registry}=await import('../lib/tools.mjs'))
  server=createServer((req,res)=>{
    // Vercel's req.body getter throws on malformed JSON.
    if(req.headers['x-throwing-body'])Object.defineProperty(req,'body',{get(){throw Error('Invalid JSON')}})
    return m.paid(req.url.split('/').pop())(req,res)
  })
  await new Promise(r=>server.listen(0,'127.0.0.1',r));base='http://127.0.0.1:'+server.address().port+'/api/x402/'
})
after(()=>{server.close();facilitator.close()})
const post=async(tool,body,headers={})=>{
  calls.length=0
  const r=await fetch(base+tool,{method:'POST',headers:{'content-type':'application/json',...headers},body:typeof body==='string'?body:JSON.stringify(body)})
  return {status:r.status,headers:r.headers,body:await r.json(),money:calls.filter(c=>c!=='supported')}
}
const sign=quote=>({'payment-signature':Buffer.from(JSON.stringify({x402Version:2,resource:quote.resource,accepted:quote.accepts[0],extensions:quote.extensions,
  payload:{signature:'0x'+'0'.repeat(130),authorization:{from:'0x'+'a'.repeat(40),to:PAY_TO,value:quote.accepts[0].amount,validAfter:'0',validBefore:'9999999999',nonce:'0x'+'0'.repeat(64)}}})).toString('base64')})

test('an unsigned request gets the five-cent terms in the header and the body',async()=>{
  const r=await post('verify_invoice',registry.verify_invoice.example)
  assert.equal(r.status,402)
  const header=JSON.parse(Buffer.from(r.headers.get('payment-required'),'base64'))
  assert.deepEqual(r.body,header)
  assert.equal(PRICE,'$0.05')
  assert.ok(header.accepts.every(a=>a.amount==='50000'&&a.payTo===PAY_TO))
  assert.deepEqual(r.money,[])
})
test('an unsigned request with bad arguments is still quoted and warned before paying',async()=>{
  for(const body of ['{}','{bad_json']){
    const r=await post('verify_invoice',body)
    assert.equal(r.status,402);assert.ok(r.headers.get('payment-required'))
    assert.ok(r.body.input_error);assert.ok(r.body.accepts.length)
    assert.deepEqual(r.body.example_arguments,registry.verify_invoice.example)
  }
})
test('a valid paid request is verified, settled and answered',async()=>{
  const q=await post('verify_invoice',registry.verify_invoice.example)
  const r=await post('verify_invoice',registry.verify_invoice.example,sign(q.body))
  assert.equal(r.status,200);assert.equal(r.body.expected,'150.50')
  assert.deepEqual(r.money,['verify','settle'])
})
test('a paid request with bad input never reaches the facilitator',async()=>{
  const pay=sign((await post('verify_invoice',registry.verify_invoice.example)).body)
  for(const [body,status,extra] of [['{bad_json',400],['{bad_json',400,{'x-throwing-body':'1'}],['{}',422],
    ['{"currency":"INVALID","billed":"-1","lines":[]}',422],['"'+'x'.repeat(40000)+'"',413]]){
    const r=await post('verify_invoice',body,{...pay,...extra})
    assert.equal(r.status,status,body.slice(0,30))
    assert.equal(r.body.charged,false);assert.equal(r.body.status,'invalid_input')
    assert.deepEqual(r.money,[])
  }
})
test('an unknown record id is not charged',async()=>{
  const pay=sign((await post('get_known_error',registry.get_known_error.example)).body)
  const r=await post('get_known_error',{id:'no-such-record'},pay)
  assert.equal(r.status,422);assert.deepEqual(r.money,[])
})
test('x402.json and openapi.json quote the same terms as the live routes',async()=>{
  const load=p=>JSON.parse(readFileSync(new URL('../'+p,import.meta.url)))
  const m=load('.well-known/x402.json'),spec=load('openapi.json')
  assert.deepEqual(m.resources.map(r=>r.url).sort(),load('.well-known/x402').resources.slice().sort())
  for(const r of m.resources){
    const live=(await post(r.url.split('/').pop(),'{}')).body
    assert.deepEqual(r.accepts,live.accepts.filter(a=>a.network==='eip155:8453'))
    assert.equal(r.description,live.resource.description)
  }
  for(const p of Object.values(spec.paths)){
    assert.deepEqual(p.post.security,[{x402:[]}])
    for(const s of [200,400,402,405,413,422,502])assert.ok(p.post.responses[s],String(s))
  }
})
