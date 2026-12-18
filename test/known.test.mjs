import test from 'node:test'
import assert from 'node:assert/strict'
import {call,registry,Invalid} from '../lib/tools.mjs'
import data from '../data/known-errors.json' with {type:'json'}
import {a2a} from '../lib/a2a.mjs'

test('every record is complete and ids are unique',()=>{
 const ids=new Set()
 for(const r of data){
  assert.match(r.id,/^[a-z0-9][a-z0-9-]{0,99}$/);assert.ok(!ids.has(r.id));ids.add(r.id)
  assert.ok(r.title&&r.project&&r.wrong,r.id)
  assert.ok(Object.values(r.links).some(u=>typeof u==='string'&&u.startsWith('https://')),r.id)
 }
})
test('search finds by words and filters, get returns the record',()=>{
 const r=data[0],word=r.project.split('/')[1]
 const s=call('search_known_errors',{query:word})
 assert.equal(s.status,'found');assert.ok(s.results.some(x=>x.id===r.id));assert.equal(s.results[0].wrong,undefined)
 assert.equal(call('search_known_errors',{query:'zzzz-no-such-thing'}).status,'none')
 assert.ok(call('search_known_errors',{project:r.project}).results.every(x=>x.project===r.project))
 const g=call('get_known_error',{id:r.id});assert.equal(g.status,'found');assert.equal(g.upstream_status,r.status);assert.equal(g.wrong,r.wrong)
 assert.throws(()=>call('get_known_error',{id:'no-such-id'}),Invalid)
 assert.throws(()=>call('search_known_errors',{query:'x',extra:1}),Invalid)
 assert.throws(()=>call('search_known_errors',{area:'cooking'}),Invalid)
 for(const [n,c] of Object.entries(registry))call(n,c.example)
})
async function post(body){
 const req={method:'POST',headers:{},body:JSON.stringify(body)};let out
 const res={setHeader(){},end(s){out=JSON.parse(s)}};await a2a(req,res);return out
}
test('a2a answers v1.0 and v0.3',async()=>{
 const ex=registry.verify_invoice.example
 const v1=await post({jsonrpc:'2.0',id:1,method:'SendMessage',params:{message:{role:'ROLE_USER',messageId:'m',parts:[{data:{skill:'verify_invoice',arguments:ex}}]}}})
 assert.equal(v1.result.message.role,'ROLE_AGENT');assert.deepEqual(v1.result.message.parts[0].data,call('verify_invoice',ex))
 const v0=await post({jsonrpc:'2.0',id:2,method:'message/send',params:{message:{role:'user',messageId:'m',parts:[{kind:'text',text:JSON.stringify({skill:'search_known_errors',arguments:{query:'gs-quant'}})}]}}})
 assert.equal(v0.result.kind,'message');assert.equal(v0.result.parts[0].kind,'data')
 const h=await post({jsonrpc:'2.0',id:3,method:'SendMessage',params:{message:{role:'ROLE_USER',messageId:'m',parts:[{text:'hello'}]}}})
 assert.equal(h.result.message.parts[0].data.status,'help')
 assert.equal((await post({jsonrpc:'2.0',id:4,method:'tasks/get',params:{}})).error.code,-32601)
})
