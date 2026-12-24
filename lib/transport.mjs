import {registry,call,Invalid} from './tools.mjs'
import {paymentRequired} from './demo.mjs'
import demos from '../verify/demo-inputs.json' with {type:'json'}
import {record} from './meter.mjs'
const versions=['2025-11-25','2025-06-18','2025-03-26']
const tools=Object.entries(registry).map(([name,{title,description,inputSchema}])=>({name,title,description:'Fixed examples only. Custom requests cost 0.05 USDC via x402. '+description,inputSchema:{...inputSchema,examples:demos[name]},
  annotations:{title,readOnlyHint:true,destructiveHint:false,idempotentHint:true,openWorldHint:false}}))
export function send(res,status,data){
  res.statusCode=status
  res.setHeader('Content-Type','application/json; charset=utf-8')
  res.setHeader('Cache-Control','no-store')
  res.end(data===undefined?undefined:JSON.stringify(data))
}
const object=x=>x!==null&&typeof x==='object'&&!Array.isArray(x)
export async function serve(req,res,mcp){
  const h=req.headers
  if(req.method!=='POST'){res.setHeader('Allow','POST');return send(res,405,{error:'POST required'})}
  if(h.origin&&!['https://www.gero.uz','https://gero.uz'].includes(h.origin)&&
     !(process.env.VERCEL_URL&&h.origin==='https://'+process.env.VERCEL_URL))
    return send(res,403,{error:'Origin denied'})
  if(!/^application\/json(?:\s*;|$)/i.test(h['content-type']||''))return send(res,415,{error:'Expected application/json'})
  if(mcp&&h['mcp-protocol-version']&&!versions.includes(h['mcp-protocol-version']))return send(res,400,{error:'Unsupported MCP version'})
  let body
  try{
    if(Number(h['content-length'])>32768)return send(res,413,{error:'32 KiB limit'})
    let raw=req.body
    if(raw===undefined){
      const chunks=[]
      let size=0
      for await(const chunk of req){
        if((size+=chunk.length)>32768)return send(res,413,{error:'32 KiB limit'})
        chunks.push(chunk)
      }
      raw=Buffer.concat(chunks)
    }
    if(Buffer.isBuffer(raw))raw=raw.toString('utf8')
    if(Buffer.byteLength(typeof raw==='string'?raw:JSON.stringify(raw))>32768)return send(res,413,{error:'32 KiB limit'})
    body=typeof raw==='string'?JSON.parse(raw):raw
  }catch{return send(res,400,mcp?{jsonrpc:'2.0',id:null,error:{code:-32700,message:'Parse error'}}:{error:'Malformed JSON'})}
  const id=typeof body?.id==='string'||Number.isSafeInteger(body?.id)?body.id:null
  const rpc=result=>send(res,200,{jsonrpc:'2.0',id,result})
  const fail=(code,message)=>send(res,200,{jsonrpc:'2.0',id,error:{code,message}})
  let name=body?.name,args=body?.arguments
  if(mcp){
    if(!object(body)||body.jsonrpc!=='2.0'||typeof body.method!=='string')return fail(-32600,'Invalid request')
    if(body.id===undefined&&body.method.startsWith('notifications/'))return send(res,202)
    if(id===null)return fail(-32600,'Invalid id')
    const p=body.params
    switch(body.method){
      case 'initialize':
        if(typeof p?.protocolVersion!=='string')return fail(-32602,'Missing protocolVersion')
        return rpc({protocolVersion:versions.includes(p.protocolVersion)?p.protocolVersion:versions[0],
          serverInfo:{name:'gero-verify',title:'GERO Verify',version:'1.3.1',websiteUrl:'https://www.gero.uz/verify/',
            icons:[{src:'https://www.gero.uz/verify/icon-512.png',mimeType:'image/png',sizes:['512x512']},{src:'https://www.gero.uz/verify/icon.svg',mimeType:'image/svg+xml',sizes:['any']}]},capabilities:{tools:{listChanged:false}}})
      case 'ping':return rpc({})
      case 'tools/list':return rpc({tools})
      case 'tools/call':name=p?.name;args=p?.arguments;break
      default:return fail(-32601,'Method not found')
    }
  }else if(!object(body)||Object.keys(body).some(k=>!['name','arguments'].includes(k)))return send(res,400,{error:'Expected name and arguments'})
  if(typeof name!=='string'||!Object.hasOwn(registry,name))return mcp?fail(-32602,'Unknown tool'):send(res,400,{error:'Unknown tool'})
  const blocked=paymentRequired(name,args)
  if(blocked)return mcp?rpc({content:[{type:'text',text:JSON.stringify(blocked)}],isError:true}):send(res,402,blocked)
  let result
  try{result=call(name,args)}catch(e){
    if(!(e instanceof Invalid))throw e
    return mcp?rpc({content:[{type:'text',text:e.message}],isError:true}):send(res,422,{error:e.message})
  }
  const counted=await record({...h,'x-gero-mode':'demo'},mcp?'mcp':'rest',name,result.status).catch(()=>false)
  res.setHeader('X-Gero-Counted',counted?'yes':'no')
  if(!counted&&process.env.VERCEL_ENV==='production')console.warn('GERO counter unavailable')
  return mcp?rpc({content:[{type:'text',text:JSON.stringify(result)}],structuredContent:result,isError:false}):send(res,200,result)
}
