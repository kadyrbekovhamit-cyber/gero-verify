import {get,put,BlobPreconditionFailedError} from '@vercel/blob'
import {createHash} from 'node:crypto'
const access='private'
const clients=['claude','chatgpt','codex','cursor','gemini','n8n','copilot','webmcp','other']
export function bucket(headers){
  const kind=headers['x-gero-client']
  const tag=headers['x-gero-install']
  const install=typeof tag==='string'&&/^[a-f0-9]{32}$/.test(tag)?
    createHash('sha256').update('gero-v1:'+tag).digest('hex').slice(0,16):null
  return {client:clients.includes(kind)?kind:'unknown',install}
}
async function read(day,abortSignal){
  const file='counts/'+day.slice(0,7)+'.json'
  const item=await get(file,{access,useCache:false,abortSignal})
  const data=item?await new Response(item.stream).json():{days:{},installs:{}}
  return {file,data,etag:item?.blob.etag}
}
export function increment(data,day,key,install){
  const row=data.days[day]??={}
  row[key]=(row[key]||0)+1
  if(install&&(data.installs[install]||Object.keys(data.installs).length<2000)){
    const i=data.installs[install]??={calls:0,first:day}
    i.calls++
    i.last=day
  }
}
export async function record(headers,channel,tool,status){
  if(!process.env.BLOB_READ_WRITE_TOKEN)return false
  const day=new Date().toISOString().slice(0,10)
  const mode=['test','demo'].includes(headers['x-gero-mode'])?headers['x-gero-mode']:'live'
  const {client,install}=bucket(headers)
  const key=[mode,channel,tool,status,client].join('/')
  const signal=AbortSignal.timeout(3500)
  for(let n=0;n<5;n++){
    const {file,data,etag}=await read(day,signal)
    increment(data,day,key,mode==='live'?install:null)
    try{
      await put(file,JSON.stringify(data),{access,abortSignal:signal,contentType:'application/json',
        addRandomSuffix:false,...(etag?{allowOverwrite:true,ifMatch:etag}:{allowOverwrite:false})})
      return true
    }catch(e){
      if(etag&&!(e instanceof BlobPreconditionFailedError))throw e
      await new Promise(resolve=>setTimeout(resolve,30+Math.random()*90))
    }
  }
  return false
}
export function summarize(data){
  const out={live:0,flagged:0,demo:0,test:0,by_tool:{verify_invoice:0,verify_usage:0,verify_duplicates:0,verify_loan_payment:0,verify_loan_apr:0},by_source:{rest:0,mcp:0}}
  for(const row of Object.values(data.days))for(const [key,count] of Object.entries(row)){
    const [mode,source,tool,status]=key.split('/')
    out[mode]+=count
    if(mode!=='live')continue
    if(!['match','clear','within_tolerance'].includes(status))out.flagged+=count
    out.by_source[source]+=count
    out.by_tool[tool]+=count
  }
  return out
}
export async function report(){
  const day=new Date().toISOString().slice(0,10)
  const {data}=await read(day,AbortSignal.timeout(3000))
  return {month_utc:day.slice(0,7),...summarize(data)}
}
