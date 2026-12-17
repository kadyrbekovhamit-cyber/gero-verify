import {check,Invalid} from './checks.mjs'
export function compute(input){
 if(!Array.isArray(input?.checks)||input.checks.length<1||input.checks.length>100||Object.keys(input).length!==1)throw new Invalid('Provide an array of 1–100 checks')
 return input.checks.map((item,i)=>{
   try{
     if(typeof item?.name!=='string'||Object.keys(item).length!==2||Buffer.byteLength(JSON.stringify(item))>32768)throw new Invalid('Invalid envelope or size')
     return {row:i+1,tool:item.name,...check(item.name,item.arguments)}
   }catch(e){
     if(e instanceof Invalid)throw new Invalid('Check '+(i+1)+': '+e.message)
     throw e
   }
 })
}
export async function run(actor){
 const results=compute(await actor.getInput())
 // One dataset write. Apify pricing is configured separately in Console.
 await actor.pushData(results)
}
