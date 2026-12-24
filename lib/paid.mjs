// Paid access over x402: five US cents per check, USDC on Base. Other transports serve fixed demos only.
// Flow: no payment header -> 402 with the terms in PAYMENT-REQUIRED and in the body, plus input_error when the arguments
// sent would fail. With a payment: the arguments are checked first, and a bad request gets 400, 413 or 422 without
// touching the payment. Then the facilitator verifies the payment and it is settled.
import {HTTPFacilitatorClient,x402HTTPResourceServer,prepareHttpServer} from '@x402/core/http'
import {x402ResourceServer} from '@x402/core/server'
import {ExactEvmScheme} from '@x402/evm/exact/server'
import {createFacilitatorConfig} from '@coinbase/x402'
import {declareDiscoveryExtension,bazaarResourceServerExtension} from '@x402/extensions/bazaar'
import {registry,call,Invalid} from './tools.mjs'
import {send} from './transport.mjs'
import {record,ledger} from './meter.mjs'

export const PAY_TO='0x4B9b5493Dc97F0D2aBDCD1F5F1eAf65404c7e669'
export const PRICE='$0.05'
// With a CDP key the Coinbase facilitator settles payments, which also lists the routes in the x402 Bazaar.
// Without one, PayAI (no key) is used.
const CDP=process.env.CDP_API_KEY_ID&&process.env.CDP_API_KEY_SECRET
const FACILITATOR=CDP?createFacilitatorConfig(process.env.CDP_API_KEY_ID,process.env.CDP_API_KEY_SECRET)
  :{url:process.env.X402_FACILITATOR_URL||'https://facilitator.payai.network'}
export const facilitatorName=CDP?'coinbase-cdp':'payai'
// Production takes real USDC on Base only. Previews and local runs also take Base Sepolia test USDC.
const NETWORKS=process.env.VERCEL_ENV==='production'?['eip155:8453']:['eip155:8453','eip155:84532']
// Paid routes: all hosted checks and lookups.
export const PAID=Object.keys(registry)

// Catalog text for the x402 Bazaar. The CDP content policy drops metadata that reads as an instruction
// to an agent, so these describe the endpoint in the third person (the MCP descriptions keep their
// "Use before ..." hints). Tags carry the words buyers search for.
export const CATALOG={
  search_known_errors:{text:'Calculation error search. Searches documented bugs by library, formula or symptom and returns matching record IDs and titles.',tags:['calculation errors','finance','library','bug search','numerics']},
  verify_invoice:{text:'Invoice total checker. Recomputes a two-decimal invoice from integer quantities, tax-exclusive unit prices, a fixed discount before tax and one tax rate in basis points, rounded half up on the net subtotal, and reports whether the stated total matches, with the correct amount.',
    tags:['invoice','invoice check','invoice total','tax','billing','accounts payable','finance']},
  verify_usage:{text:'AI and LLM API bill checker. Recomputes the cost of token usage from supplied rates per million tokens (inclusive or separate cached input, output separate, flat rates, final sum rounded half up to cents) and reports whether the billed amount matches.',
    tags:['ai bill','llm cost','token usage','api billing','invoice','finance']},
  verify_duplicates:{text:'Duplicate charge detector. Finds billing IDs that repeat within one batch of charges, payouts or invoices and flags repeated IDs with different amounts for review; row numbers start at 1.',
    tags:['duplicate charge','double billing','duplicate payment','invoice','payouts','accounts payable','finance']},
  verify_loan_payment:{text:'Loan and mortgage payment checker. Recomputes the level payment of a fully amortizing loan (nominal annual rate divided by periods per year, payments at period end, rounded half up to cents) and, when a claimed payment differs, names the common convention that reproduces it.',
    tags:['loan','loan payment','mortgage','amortization','monthly payment','finance']},
  verify_loan_apr:{text:'Loan APR checker. Recomputes the annual percentage rate of a closed-end loan with equal payments and regular periods by the US Regulation Z actuarial method and reports whether a disclosed APR is within the 1/8 percentage point tolerance of 12 CFR 1026.22(a)(2).',
    tags:['apr','loan','annual percentage rate','regulation z','truth in lending','mortgage','finance']},
  get_known_error:{text:'Known calculation error record. Returns one confirmed bug in a public finance, pricing, risk, tax or numerics library by id: wrong and correct results, a minimal reproducing input, impact, fix, upstream status and public links.',
    tags:['known errors','bugs','finance library','numerics','quantlib','verification']}
}

export const routes=Object.fromEntries(PAID.map(name=>[name,registry[name]]).map(([name,c])=>['POST /api/x402/'+name,{
  accepts:NETWORKS.map(network=>({scheme:'exact',network,payTo:PAY_TO,price:PRICE})),
  description:'GERO Verify '+name+': '+(CATALOG[name]?.text??c.description),mimeType:'application/json',serviceName:'GERO Verify',
  tags:CATALOG[name]?.tags??['finance','verification','arithmetic'],
  extensions:declareDiscoveryExtension({bodyType:'json',input:c.example,inputSchema:c.inputSchema,
    output:{example:call(name,c.example)}})}]))

const resourceServer=new x402ResourceServer(new HTTPFacilitatorClient(FACILITATOR)).register('eip155:*',new ExactEvmScheme())
  .registerExtension(bazaarResourceServerExtension)
const http=new x402HTTPResourceServer(resourceServer,routes)
const prepared=prepareHttpServer(http,undefined,true)
// The facilitator's /supported call occasionally fails on a cold start; a failed init resets, so retry briefly.
async function init(){
  for(let i=0;;i++){
    try{return await prepared.init()}
    catch(e){if(i>=2)throw e;await new Promise(r=>setTimeout(r,500*(i+1)))}
  }
}

class Adapter{
  constructor(req,path){this.req=req;this.path=path}
  getHeader(n){const v=this.req.headers[n.toLowerCase()];return Array.isArray(v)?v[0]:v}
  getMethod(){return this.req.method}
  getPath(){return this.path}
  getUrl(){return 'https://'+(this.req.headers.host||'www.gero.uz')+this.path}
  getAcceptHeader(){return this.getHeader('accept')||''}
  getUserAgent(){return this.getHeader('user-agent')||''}
}

async function readJson(req){
  let raw
  // On Vercel, reading req.body itself throws when the JSON is malformed.
  try{raw=req.body}catch{throw new Invalid('Malformed JSON',400)}
  if(raw===undefined){
    const chunks=[];let size=0
    for await(const c of req){if((size+=c.length)>32768)throw new Invalid('32 KiB limit',413);chunks.push(c)}
    raw=Buffer.concat(chunks)
  }
  if(Buffer.isBuffer(raw))raw=raw.toString('utf8')
  if(Buffer.byteLength(typeof raw==='string'?raw:JSON.stringify(raw)??'')>32768)throw new Invalid('32 KiB limit',413)
  try{return typeof raw==='string'?JSON.parse(raw):raw}catch{throw new Invalid('Malformed JSON',400)}
}

// The x402 v2 terms travel in a header; repeat them in the body for clients that read only the body.
function terms(headers){
  const h=Object.entries(headers||{}).find(([k])=>k.toLowerCase()==='payment-required')?.[1]
  try{return h?JSON.parse(Buffer.from(h,'base64').toString('utf8')):{}}catch{return {}}
}

function apply(res,status,headers,body){
  for(const [k,v] of Object.entries(headers||{}))res.setHeader(k,String(v))
  send(res,status,body)
}

export function paid(name){
  return async(req,res)=>{
    if(req.method!=='POST'){res.setHeader('Allow','POST');return send(res,405,{error:'POST required'})}
    const path='/api/x402/'+name
    const adapter=new Adapter(req,path)
    const context={adapter,path,decodedPath:path,method:'POST',paymentHeader:adapter.getHeader('payment-signature')||adapter.getHeader('x-payment')}
    // Check the arguments before looking at the payment, so a bad request is never charged.
    let output,bad
    try{output=call(name,await readJson(req))}
    catch(e){
      if(!(e instanceof Invalid)){console.error(e);return send(res,500,{error:'Check failed. Not charged.'})}
      bad=e
    }
    if(bad&&context.paymentHeader)return send(res,bad.http,{status:'invalid_input',error:bad.message,charged:false,
      example_arguments:registry[name].example,note:'Not charged: the payment was not used. Fix the input and call again.'})
    let result
    try{await init();result=await http.processHTTPRequest(context)}
    catch(e){console.error(e);return send(res,502,{error:'Payment facilitator unavailable'})}
    if(result.type==='payment-error'){
      const r=result.response
      if(r.status!==402)return apply(res,r.status,r.headers,r.body)
      return apply(res,402,r.headers,{...terms(r.headers),...r.body,...(bad?{input_error:bad.message,example_arguments:registry[name].example}:{})})
    }
    if(result.type!=='payment-verified')return send(res,500,{error:'Route is not priced'})
    const body=JSON.stringify(output)
    const settled=await http.processSettlement(result.paymentPayload,result.paymentRequirements,result.declaredExtensions,
      {request:context,responseBody:Buffer.from(body),responseHeaders:{'content-type':'application/json'}},undefined,result.beforeHandlerSettlement)
      .catch(e=>{console.error(e);return null})
    if(!settled)return send(res,402,{error:'settlement_failed'})
    if(!settled.success){const r=settled.response;return apply(res,r.status,r.headers,r.body)}
    // Count the call and keep one ledger entry per settled payment (transaction hash, tool, and what the
    // facilitator said about the Bazaar listing). Failures are logged, never hidden; the reply still goes out.
    const payer=payerOf(result.paymentPayload)
    const [counted,booked]=await Promise.allSettled([
      record(req.headers,'x402',name,output.status,payer),
      ledger(req.headers,{tool:name,status:output.status,payer,tx:settled.transaction||null,network:settled.network||null,
        bazaar:bazaarOutcome(settled.extensionResponses)})])
    if(counted.status==='rejected'||counted.value===false)console.error('[gero] counter write failed',name,settled.transaction,counted.reason??'')
    if(booked.status==='rejected'||booked.value===false)console.error('[gero] ledger write failed',name,settled.transaction,booked.reason??'')
    return apply(res,200,{...settled.headers,'Cache-Control':'private, no-store'},output)
  }
}

export const tools=PAID
// The paying wallet of an exact EVM payment (EIP-3009 authorization), lower-cased; null when absent.
// The facilitator's verdict on the Bazaar metadata (success, processing or rejected, with its reason).
export function bazaarOutcome(responses){
  const b=responses?.bazaar
  if(!b||typeof b!=='object')return null
  const out={}
  for(const k of ['status','rejectedReason','reason','code'])if(typeof b[k]==='string')out[k]=b[k].slice(0,300)
  return out
}
function payerOf(p){const f=p?.payload?.authorization?.from;return typeof f==='string'&&/^0x[0-9a-fA-F]{40}$/.test(f)?f.toLowerCase():null}
