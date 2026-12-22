// Minimal A2A server over JSON-RPC: answers each message at once with one Message (no tasks, no streaming).
// Speaks v1.0 (method SendMessage) and v0.3 (method message/send). Fixed demos only.
// The request is a data part {"skill":"<tool>","arguments":{...}}, or the same JSON as a text part.
import {randomUUID} from 'node:crypto'
import {registry,call,Invalid} from './tools.mjs'
import {send} from './transport.mjs'
import {paymentRequired} from './demo.mjs'
import {record} from './meter.mjs'

const object=x=>x!==null&&typeof x==='object'&&!Array.isArray(x)
const skills=Object.keys(registry)
const help={status:'help',message:'Fixed examples only. Custom checks cost 0.01 USDC via x402. Send a data part {"skill":"<id>","arguments":{...}}. Skills: '+skills.join(', ')+'.',
  example:{skill:'verify_invoice',arguments:registry.verify_invoice.example}}

function request(parts,v1){
  for(const p of parts){
    if(!object(p))continue
    if(object(p.data)&&(v1||p.kind==='data'||p.kind===undefined))return p.data
    if(typeof p.text==='string'){try{const j=JSON.parse(p.text);if(object(j))return j}catch{}}
  }
  return null
}

export async function a2a(req,res){
  if(req.method!=='POST'){res.setHeader('Allow','POST');return send(res,405,{error:'POST required'})}
  const h=req.headers
  if(h.origin&&!['https://www.gero.uz','https://gero.uz'].includes(h.origin))return send(res,403,{error:'Origin denied'})
  let body
  try{
    let raw=req.body
    if(raw===undefined){const c=[];let n=0;for await(const x of req){if((n+=x.length)>32768)return send(res,413,{error:'32 KiB limit'});c.push(x)};raw=Buffer.concat(c)}
    if(Buffer.isBuffer(raw))raw=raw.toString('utf8')
    if(typeof raw==='string'&&Buffer.byteLength(raw)>32768)return send(res,413,{error:'32 KiB limit'})
    body=typeof raw==='string'?JSON.parse(raw):raw
  }catch{return send(res,200,{jsonrpc:'2.0',id:null,error:{code:-32700,message:'Parse error'}})}
  const id=typeof body?.id==='string'||Number.isSafeInteger(body?.id)?body.id:null
  const fail=(code,message)=>send(res,200,{jsonrpc:'2.0',id,error:{code,message}})
  if(!object(body)||body.jsonrpc!=='2.0'||typeof body.method!=='string')return fail(-32600,'Invalid request')
  const v1=body.method==='SendMessage'
  if(!v1&&body.method!=='message/send')return fail(-32601,'Method not found: this agent answers SendMessage (v1.0) and message/send (v0.3)')
  const msg=body.params?.message
  if(!object(msg)||!Array.isArray(msg.parts))return fail(-32602,'params.message.parts required')
  const ask=request(msg.parts,v1)
  const name=ask?.skill??ask?.name
  let out
  if(typeof name!=='string')out=help
  else{
    try{
      out=Object.hasOwn(registry,name)?paymentRequired(name,ask.arguments):null
      if(!out){
        out=call(name,ask.arguments)
        await record({...h,'x-gero-mode':'demo'},'a2a',name,out.status).catch(()=>false)
      }
    }catch(e){
      if(!(e instanceof Invalid))throw e
      out={status:'invalid_input',error:e.message,...(Object.hasOwn(registry,name)?{example_arguments:registry[name].example}:{skills})}
    }
  }
  const ctx=typeof msg.contextId==='string'?{contextId:msg.contextId}:{}
  const result=v1?{message:{messageId:randomUUID(),role:'ROLE_AGENT',parts:[{data:out,mediaType:'application/json'}],...ctx}}
    :{kind:'message',messageId:randomUUID(),role:'agent',parts:[{kind:'data',data:out}],...ctx}
  return send(res,200,{jsonrpc:'2.0',id,result})
}
