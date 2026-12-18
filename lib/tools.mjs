// Every tool the service exposes: the arithmetic checks plus the known-errors lookup.
import {checks,check,validate,Invalid} from './checks.mjs'
import {known} from './known.mjs'
export const registry={...checks,...known}
export function call(name,input){
  if(!Object.hasOwn(known,name))return check(name,input)
  validate(input,known[name].inputSchema,'input')
  return known[name].run(input)
}
export {Invalid}
