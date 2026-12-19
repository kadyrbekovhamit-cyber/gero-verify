// Signed receipts for arithmetic checks: an Ed25519 signature over what was checked and what was found,
// so a second party (another agent, a marketplace, an auditor) can confirm the verdict came from GERO.
// The public key is published at https://www.gero.uz/.well-known/gero-receipt-keys.json.
// Without GERO_RECEIPT_KEY (local runs, tests) results carry no receipt.
import {createHash,createPrivateKey,createPublicKey,sign,verify} from 'node:crypto'

export const ISSUER='https://www.gero.uz'
export const KEY_ID='gero-2026-12'

// Canonical JSON: object keys sorted at every level, no whitespace.
export function canonical(v){
  if(Array.isArray(v))return '['+v.map(canonical).join(',')+']'
  if(v&&typeof v==='object')return '{'+Object.keys(v).sort().map(k=>JSON.stringify(k)+':'+canonical(v[k])).join(',')+'}'
  return JSON.stringify(v)
}
const sha256=s=>createHash('sha256').update(s).digest('hex')

let key
function privateKey(){
  if(key!==undefined)return key
  const pem=process.env.GERO_RECEIPT_KEY
  key=pem?createPrivateKey(pem.includes('BEGIN')?pem:Buffer.from(pem,'base64').toString('utf8')):null
  return key
}

export function signReceipt(tool,input,result){
  const k=privateKey()
  if(!k)return null
  const body={version:1,issuer:ISSUER,key_id:KEY_ID,tool,status:result.status,
    issued_at:new Date().toISOString().replace(/\.\d+Z$/,'Z'),
    input_sha256:sha256(canonical(input??{})),result_sha256:sha256(canonical(result))}
  return {...body,signature:sign(null,Buffer.from(canonical(body)),k).toString('base64url')}
}

// Checks a receipt against the arguments that were sent and the result that came back (without its receipt).
export function verifyReceipt(receipt,input,result,publicJwk){
  const {signature,...body}=receipt||{}
  if(!signature)return false
  const {receipt:_,...bare}=result||{}
  if(body.input_sha256!==sha256(canonical(input??{}))||body.result_sha256!==sha256(canonical(bare)))return false
  return verify(null,Buffer.from(canonical(body)),createPublicKey({key:publicJwk,format:'jwk'}),Buffer.from(signature,'base64url'))
}
