import {get,put,list,BlobPreconditionFailedError} from '@vercel/blob'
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
export function increment(data,day,key,install,payer){
  const row=data.days[day]??={}
  row[key]=(row[key]||0)+1
  if(payer&&(data.payers??={})&&(data.payers[payer]||Object.keys(data.payers).length<2000)){
    const p=data.payers[payer]??={calls:0,first:day}
    p.calls++
    p.last=day
  }
  if(install&&(data.installs[install]||Object.keys(data.installs).length<2000)){
    const i=data.installs[install]??={calls:0,first:day}
    i.calls++
    i.last=day
  }
}
export async function record(headers,channel,tool,status,payer){
  if(!process.env.BLOB_READ_WRITE_TOKEN)return false
  const day=new Date().toISOString().slice(0,10)
  const mode=['test','demo'].includes(headers['x-gero-mode'])?headers['x-gero-mode']:'live'
  const {client,install}=bucket(headers)
  const key=[mode,channel,tool,status,client].join('/')
  const signal=AbortSignal.timeout(3500)
  for(let n=0;n<5;n++){
    const {file,data,etag}=await read(day,signal)
    increment(data,day,key,mode==='live'?install:null,mode==='live'?payer:null)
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
// One private file per settled payment, never rewritten: payments/<YYYY-MM>/<UTC time>_<tool>_<tx>.json.
// Concurrent payments cannot overwrite each other here, unlike the monthly counter file above.
export async function ledger(headers,entry){
  if(!process.env.BLOB_READ_WRITE_TOKEN)return false
  const at=new Date().toISOString()
  const mode=['test','demo'].includes(headers['x-gero-mode'])?headers['x-gero-mode']:'live'
  const tx=/^0x[0-9a-fA-F]{64}$/.test(entry.tx||'')?entry.tx.toLowerCase():'notx-'+Math.random().toString(36).slice(2,10)
  const file='payments/'+at.slice(0,7)+'/'+at.replace(/[:.]/g,'-')+'_'+entry.tool+'_'+tx+'.json'
  await put(file,JSON.stringify({at,mode,client:bucket(headers).client,...entry}),{access,contentType:'application/json',
    addRandomSuffix:false,allowOverwrite:false,abortSignal:AbortSignal.timeout(3500)})
  return true
}
// Payments booked this month, read from the file names alone (time, tool, transaction hash).
export function parseLedger(pathnames){
  return pathnames.map(p=>/^payments\/\d{4}-\d{2}\/([^_]+)_([a-z_]+?)_(0x[0-9a-f]{64}|notx-[a-z0-9]+)\.json$/.exec(p))
    .filter(Boolean).map(([,at,tool,tx])=>({at,tool,tx}))
}
async function ledgerMonth(month,abortSignal){
  const names=[];let cursor
  do{const r=await list({prefix:'payments/'+month+'/',cursor,limit:1000,abortSignal});names.push(...r.blobs.map(b=>b.pathname));cursor=r.hasMore?r.cursor:undefined}
  while(cursor)
  return parseLedger(names)
}
export function summarize(data){
  const out={live:0,flagged:0,demo:0,test:0,by_tool:{verify_invoice:0,verify_usage:0,verify_duplicates:0,verify_loan_payment:0,verify_loan_apr:0,search_known_errors:0,get_known_error:0},by_source:{rest:0,mcp:0,x402:0,a2a:0},paid:0,paying_wallets:Object.keys(data.payers||{}).length,repeat_paying_wallets:Object.values(data.payers||{}).filter(p=>p.calls>1).length}
  for(const row of Object.values(data.days))for(const [key,count] of Object.entries(row)){
    const [mode,source,tool,status]=key.split('/')
    out[mode]+=count
    if(mode!=='live')continue
    if(!['match','clear','within_tolerance','found','none'].includes(status))out.flagged+=count
    out.by_source[source]=(out.by_source[source]||0)+count
    out.by_tool[tool]=(out.by_tool[tool]||0)+count
    if(source==='x402')out.paid+=count
  }
  return out
}
export async function report(){
  const day=new Date().toISOString().slice(0,10)
  const signal=AbortSignal.timeout(3000)
  const [{data},booked]=await Promise.all([read(day,signal),ledgerMonth(day.slice(0,7),signal).catch(()=>null)])
  return {month_utc:day.slice(0,7),...summarize(data),
    ledger:booked&&{payments:booked.length,transactions:booked.map(b=>b.tx).filter(t=>t.startsWith('0x'))}}
}
