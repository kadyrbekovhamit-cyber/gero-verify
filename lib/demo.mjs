// Only exact, published examples qualify. Client-controlled headers never grant access.
import {isDeepStrictEqual} from 'node:util'
import examples from '../verify/demo-inputs.json' with {type:'json'}
export function paymentRequired(name,args){
  if(Object.hasOwn(examples,name)&&examples[name].some(sample=>isDeepStrictEqual(sample,args)))return null
  const endpoint='https://www.gero.uz/api/x402/'+name
  return {status:'payment_required',error:'Only fixed examples are free. Custom inputs cost 0.01 USDC on Base. POST only the arguments to '+endpoint+' for an unsigned quote. Authorize payment separately. Invalid paid inputs may be charged.',
    endpoint,method:'POST',price:'0.01',asset:'USDC',network:'eip155:8453',examples:'https://www.gero.uz/verify/demo-inputs.json'}
}
