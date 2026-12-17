import {checks} from './lib/checks.mjs'
import {writeFileSync} from 'node:fs'
const entries=Object.entries(checks)
const save=(path,x)=>writeFileSync('verify/'+path,JSON.stringify(x,null,2)+'\n')
save('examples.json',Object.fromEntries(entries.map(([name,{example}])=>[name,example])))
save('openapi.json',{openapi:'3.1.0',info:{title:'GERO Verify',version:'1.0.0'},servers:[{url:'https://www.gero.uz'}],paths:{
 '/api/verify':{post:{operationId:'verify',summary:'Check arithmetic or duplicate IDs in one batch',requestBody:{required:true,content:{'application/json':{
 schema:{oneOf:entries.map(([name,c])=>({type:'object',description:c.description,additionalProperties:false,properties:{name:{type:'string',const:name},arguments:c.inputSchema},required:['name','arguments']}))},
 examples:Object.fromEntries(entries.map(([name,c])=>[name,{value:{name,arguments:c.example}}]))}}},
 responses:{200:{description:'Computation result. Review discrepancies before acting.',content:{'application/json':{schema:{type:'object',required:['status'],properties:{status:{type:'string',enum:['above','below','match','review','clear','within_tolerance']}}}}}},400:{description:'Bad envelope'},422:{description:'Invalid arguments'}}}},
 '/api/verify-stats':{get:{operationId:'stats',summary:'Aggregate check counts this UTC month',responses:{200:{description:'Monthly counts'},503:{description:'Unavailable'}}}}
}})
