import test from 'node:test'
import assert from 'node:assert/strict'
import {serve} from '../lib/transport.mjs'
import a2a from '../api/a2a.mjs'
import {registry} from '../lib/tools.mjs'
import samples from '../verify/demo-inputs.json' with {type:'json'}
import flow from '../examples/n8n.json' with {type:'json'}
import collection from '../examples/gero.postman_collection.json' with {type:'json'}
async function run(body,mode='rest',header='demo'){
 const req={method:'POST',headers:{'content-type':'application/json','x-gero-mode':header},body}
 let data
 const res={setHeader(){},end(s){data=JSON.parse(s)}}
 if(mode==='a2a')await a2a(req,res)
 else await serve(req,res,mode==='mcp')
 return [res.statusCode,data]
}
test('only published examples are served, regardless of headers or key order',async()=>{
 assert.deepEqual(Object.keys(samples).sort(),Object.keys(registry).sort())
 for(const [name,list] of Object.entries(samples)){
  for(const args of list){
   assert.equal((await run({name,arguments:Object.fromEntries(Object.entries(args).reverse())}))[0],200)
  }
  for(const args of [{},null,{...list[0],extra:true}]){
   const [code,body]=await run({name,arguments:args},'rest','test')
   assert.equal(code,402)
   assert.equal(body.endpoint,'https://www.gero.uz/api/x402/'+name)
   assert.equal(body.receipt,undefined)
  }
 }
 for(const body of [...flow.nodes.slice(1).map(n=>n.parameters.jsonBody),...collection.item.map(i=>i.request.body.raw)])
  assert.equal((await run(JSON.parse(body)))[0],200)
})
test('a changed invoice is blocked before execution on REST, MCP and both A2A versions',async()=>{
 const args=structuredClone(samples.verify_invoice[0])
 args.lines[0].qty++
 const ask={name:'verify_invoice',arguments:args}
 for(const h of ['live','test','demo'])assert.equal((await run(ask,'rest',h))[0],402)
 const rpc={id:1,jsonrpc:'2.0'}
 const [,m]=await run({...rpc,method:'tools/call',params:ask},'mcp')
 assert.ok(m.result.isError)
 assert.equal(JSON.parse(m.result.content[0].text).status,'payment_required')
 for(const method of ['SendMessage','message/send']){
  const [,v]=await run({...rpc,method,params:{message:{parts:[{kind:'data',data:ask}]}}},'a2a')
  assert.equal((v.result.message??v.result).parts[0].data.status,'payment_required')
 }
})
