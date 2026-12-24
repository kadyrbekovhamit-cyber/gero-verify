import {test} from 'node:test'
import assert from 'node:assert/strict'
import {check,Invalid} from '../lib/checks.mjs'
import {serve} from '../lib/transport.mjs'
import demos from '../verify/demo-inputs.json' with {type:'json'}
import manifest from '../.well-known/poppy.json' with {type:'json'}
const args=demos.verify_usage[0]
const usage=o=>check('verify_usage',{...args,...o})
async function rpc(method,params={}){
  const req={method:'POST',headers:{'content-type':'application/json','poppy-session':'ignored-demo'},body:{id:4,method,params,jsonrpc:'2.0'}}
  let msg
  const res={setHeader(){},end(s){assert(!s.includes('ignored-demo'));msg=JSON.parse(s)}}
  await serve(req,res,true)
  assert.equal(res.statusCode,200)
  assert(!msg.error)
  return msg.result
}
test('Poppy discovery leads to a signed-out MCP session with usable examples',async()=>{
  assert.equal(manifest.protocol_version,'1.0')
  assert.equal(manifest.organization.domain,'www.gero.uz')
  assert.equal(manifest.apis[0].url,'https://www.gero.uz/api/mcp')
  assert.equal(manifest.apis[0].type,'mcp')
  const version='2025-06-18'
  assert.equal((await rpc('initialize',{protocolVersion:version})).protocolVersion,version)
  const {tools}=await rpc('tools/list')
  for(const t of tools)assert.deepEqual(t.inputSchema.examples,demos[t.name])
  const invoke=arguments_=>rpc('tools/call',{name:'verify_usage',arguments:arguments_})
  for(const input of demos.verify_usage){
    const r=await invoke(input)
    assert.equal(r.isError,false)
    assert.equal(r.structuredContent.expected,'3.30')
    assert.equal(r.structuredContent.consistent_with[0].convention,'cache_at_fresh_rate')
  }
  const changed=await invoke({...args,billed:'6.51'})
  assert.equal(changed.isError,true)
  assert.equal(JSON.parse(changed.content[0].text).price,'0.05')
  assert.equal(changed.structuredContent,undefined)
})
test('check both log formats and return a repeatable fixture without guessing',()=>{
  for(const input of demos.verify_usage){
    const v=usage(input)
    assert.equal(v.mapping.total_input,1000000)
    assert.equal(v.mapping.fresh_input,200000)
    assert.deepEqual(v.breakdown,{fresh:'1.000000000000',cached:'0.800000000000',output:'1.500000000000'})
    assert.deepEqual(usage(v.regression_test.arguments),v)
    assert.equal(usage({...input,billed:v.expected}).status,'match')
  }
  for(const input_mode of ['unknown','',null,{},false])assert.throws(()=>usage({input_mode}),Invalid)
  assert.throws(()=>usage({input_tokens:1}),Invalid)
  assert.equal(usage({input_tokens:0,input_mode:'separate'}).expected,'2.30')
})
test('hypotheses are evidence gated, including ambiguous and unknown causes',()=>{
  assert.equal(usage({billed:'2.50'}).consistent_with[0].convention,'cached_input_omitted')
  assert.equal(usage({billed:'7.30'}).consistent_with[0].convention,'cache_counted_twice')
  assert.equal(usage({billed:'6.51'}).consistent_with,undefined)
  assert.equal(usage({billed:'3.30'}).consistent_with,undefined)
  assert.equal(usage({cached_per_million:'0'}).consistent_with.length,2)
})
test('vary input volume and rates across 200 equivalent representations',()=>{
  for(let i=0;i<200;i++){
    const fresh=5*i,cached=i*3501,base={cached_tokens:cached,input_per_million:String(i+1),cached_per_million:'0.123456'}
    const a=usage({...base,input_tokens:fresh+cached}),b=usage({...base,input_tokens:fresh,input_mode:'separate'})
    for(const key of ['expected','billed_minus_expected','exact_cost','breakdown','consistent_with'])assert.deepEqual(a[key],b[key])
  }
})
