import test from 'node:test'
import assert from 'node:assert/strict'
import {readFile} from 'node:fs/promises'
import vm from 'node:vm'
import {registry as checks,call as check} from '../lib/tools.mjs'
const code=await readFile('verify/webmcp.js','utf8')
const spec=JSON.parse(await readFile('verify/openapi.json','utf8'))
test('no WebMCP support leaves the page usable',()=>{
 vm.runInNewContext(code,{document:{},navigator:{}})
})
test('registers all tools and posts only passed arguments',async()=>{
 const tools=[]
 const document={modelContext:{registerTool:tool=>tools.push(tool)}}
 async function fetch(path,options){
   if(path==='/verify/openapi.json')return {json:async()=>spec}
   assert.equal(path,'/api/verify')
   assert.equal(options.headers['X-Gero-Client'],'webmcp')
   const data=JSON.parse(options.body)
   assert.deepEqual(Object.keys(data),['name','arguments'])
   return {ok:true,json:async()=>check(data.name,data.arguments)}
 }
 await vm.runInNewContext(code,{document,fetch,console})
 assert.deepEqual(tools.map(t=>t.name),Object.keys(checks))
 for(const t of tools){
   const sample=checks[t.name].example
   assert.deepEqual(t.inputSchema,checks[t.name].inputSchema)
   assert.deepEqual(JSON.parse(await t.execute(sample)),check(t.name,sample))
 }
})
