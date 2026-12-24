import {checks} from './lib/checks.mjs'
import {registry} from './lib/tools.mjs'
import {mkdirSync} from 'node:fs'
import {writeFileSync} from 'node:fs'
const entries=Object.entries(checks)
const save=(path,x)=>writeFileSync('verify/'+path,JSON.stringify(x,null,2)+'\n')
save('examples.json',Object.fromEntries(entries.map(([name,{example}])=>[name,example])))
const all=Object.entries(registry)
const demos=Object.fromEntries(all.map(([name,c])=>[name,[c.example]]))
const {default:postman}=await import('./examples/gero.postman_collection.json',{with:{type:'json'}})
for(const item of postman.item){
 const {name,arguments:args}=JSON.parse(item.request.body.raw)
 if(!demos[name].some(x=>JSON.stringify(x)===JSON.stringify(args)))demos[name].push(args)
}
demos.verify_usage.push({...checks.verify_usage.example,input_mode:'inclusive'},
  {...checks.verify_usage.example,input_tokens:200000,input_mode:'separate'})
save('demo-inputs.json',demos)
const access='Fixed examples only. Other inputs cost 0.05 USDC over x402. See https://www.gero.uz/openapi.json. '

save('openapi.json',{openapi:'3.1.0',info:{title:'GERO Verify',version:'1.3.1'},servers:[{url:'https://www.gero.uz'}],paths:{
 '/api/verify':{post:{operationId:'verify',summary:'Run a fixed GERO example. Custom inputs require x402.',requestBody:{required:true,content:{'application/json':{
 schema:{oneOf:all.map(([name,c])=>({type:'object',description:access+c.description,additionalProperties:false,properties:{name:{type:'string',const:name},arguments:c.inputSchema},required:['name','arguments']}))},
 examples:Object.fromEntries(all.map(([name,c])=>[name,{value:{name,arguments:c.example}}]))}}},
 responses:{200:{description:'Computation result. Review discrepancies before acting.',content:{'application/json':{schema:{type:'object',required:['status'],properties:{status:{type:'string',enum:['above','below','match','review','clear','within_tolerance','found','none']},receipt:{type:'object',description:'Arithmetic checks only: Ed25519 signature over the tool, verdict, time and SHA-256 hashes of the canonical JSON arguments and result. Public key: https://www.gero.uz/.well-known/gero-receipt-keys.json'}}}}}},402:{description:'Payment required for custom arguments. No charge here.'},400:{description:'Bad envelope'},422:{description:'Invalid arguments'}}}},
 '/api/verify-stats':{get:{operationId:'stats',summary:'Aggregate check counts this UTC month',responses:{200:{description:'Monthly counts'},503:{description:'Unavailable'}}}}
}})
// A2A agent card (v1.0), served at https://www.gero.uz/.well-known/agent-card.json
const keywords={
 verify_invoice:['check invoice totals','sales tax','discount','accounts payable'],
 verify_usage:['verify AI token bill','LLM cost','cached tokens','API billing'],
 verify_duplicates:['duplicate charge detector','double billing','duplicate payments','billing IDs'],
 verify_loan_payment:['loan payment','mortgage','fixed rate'],
 verify_loan_apr:['annual percentage rate','APR','Regulation Z'],
 get_known_error:['calculation error','bug lookup'],
 search_known_errors:['calculation errors','dependency search']
}
mkdirSync('.well-known',{recursive:true})
writeFileSync('.well-known/agent-card.json',JSON.stringify({
 name:'GERO Verify',
 description:'Exact checks of money arithmetic for agents: invoice totals, AI token bills, duplicate charges, loan payments and APR under US Regulation Z, plus a searchable list of confirmed calculation errors in public finance and numerics code. Fixed demos over A2A and MCP. Custom requests cost five US cents per call over x402 (USDC on Base) at https://www.gero.uz/api/x402/<skill>.',
 supportedInterfaces:[{url:'https://www.gero.uz/api/a2a',protocolBinding:'JSONRPC',protocolVersion:'1.0'},{url:'https://www.gero.uz/api/a2a',protocolBinding:'JSONRPC',protocolVersion:'0.3'}],
 provider:{organization:'GERO',url:'https://www.gero.uz/'},
 version:'1.3.1',
 documentationUrl:'https://www.gero.uz/verify/',
 iconUrl:'https://www.gero.uz/verify/icon-512.png',
 capabilities:{streaming:false,pushNotifications:false},
 defaultInputModes:['application/json','text/plain'],
 defaultOutputModes:['application/json'],
 skills:Object.entries(registry).map(([id,c])=>({id,name:c.title,description:access+c.description,
  tags:[...(id.includes('known')?['known-errors','finance','numerics']:['finance','verification','arithmetic']),...keywords[id]],
  examples:[JSON.stringify({skill:id,arguments:c.example})],inputModes:['application/json'],outputModes:['application/json']}))
},null,2)+'\n')
