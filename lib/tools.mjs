// Every tool the service exposes: the arithmetic checks plus the known-errors lookup.
// Arithmetic check results carry a signed receipt when the server holds a receipt key (lib/receipt.mjs).
import {checks,check,validate,Invalid} from './checks.mjs'
import {known} from './known.mjs'
import {signReceipt} from './receipt.mjs'
export const registry={...checks,...known}
export function call(name,input){
  if(!Object.hasOwn(known,name)){
    const result=check(name,input)
    const receipt=signReceipt(name,input,result)
    return receipt?{...result,receipt}:result
  }
  validate(input,known[name].inputSchema,'input')
  return known[name].run(input)
}
export {Invalid}
