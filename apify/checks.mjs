// One currency per request. All monetary arithmetic uses scaled integers.
const money={type:'string',pattern:'^(0|[1-9][0-9]{0,11})([.][0-9]{1,2})?$'}
const rate={...money,pattern:money.pattern.replace('1,2','1,6')}
const count={type:'integer',minimum:0,maximum:1000000000}
const object=(properties,required=Object.keys(properties))=>({type:'object',additionalProperties:false,properties,required})
const batch=items=>({type:'array',items,minItems:1,maxItems:200})
const fields={currency:{type:'string',pattern:'^[A-Z]{3}$'},billed:money}
const scaled=(s,d=2)=>{
  const [a,b='']=s.split('.')
  return BigInt(a+b.padEnd(d,'0'))
}
const rounded=(a,b)=>(a+b/2n)/b
function format(n,d=2){
  const v=(n<0n?-n:n).toString().padStart(d+1,'0')
  return (n<0n?'-':'')+v.slice(0,-d)+'.'+v.slice(-d)
}
function compare({currency,billed},expected,details){
  const diff=scaled(billed)-expected
  return {status:diff===0n?'match':diff>0n?'above':'below',currency,billed:format(scaled(billed)),
    expected:format(expected),billed_minus_expected:format(diff),...details}
}
export class Invalid extends Error {}
function validate(v,s,path){
  const fail=()=>{throw new Invalid('Invalid or missing '+path+' (see input schema)')}
  switch(s.type){
    case 'object':
      if(!v || typeof v!=='object'||Array.isArray(v)) fail()
      if(Object.keys(v).some(k=>!Object.hasOwn(s.properties,k))) fail()
      for(const [k,child] of Object.entries(s.properties))
        if(Object.hasOwn(v,k)||s.required.includes(k)) validate(v[k],child,path+'.'+k)
      break
    case 'array':
      if(!Array.isArray(v)||v.length<s.minItems||v.length>s.maxItems) fail()
      v.forEach((x,i)=>validate(x,s.items,path+'['+i+']'))
      break
    case 'integer':
      if(!Number.isSafeInteger(v)||v<s.minimum||v>s.maximum) fail()
      break
    case 'string':
      if(typeof v!=='string'||!new RegExp(s.pattern).test(v)) fail()
      break
    default: fail()
  }
}
export const checks={
  verify_invoice:{
    description:'Recompute a two-decimal invoice. Integer quantities, tax-exclusive unit prices, fixed discount before tax. One tax rate in basis points, rounded half up on the net subtotal.',
    inputSchema:object({...fields,lines:batch(object({qty:{...count,minimum:1},unit_price:money})),discount:money,tax_bps:{...count,maximum:10000}}),
    example:{currency:'USD',lines:[{qty:3,unit_price:'40.00'},{qty:2,unit_price:'15.00'}],discount:'10.00',tax_bps:750,billed:'155.00'},
    run(x){
      const subtotal=x.lines.reduce((a,l)=>a+BigInt(l.qty)*scaled(l.unit_price),0n)
      const net=subtotal-scaled(x.discount)
      if(net<0n) throw new Invalid('Discount exceeds subtotal')
      const tax=rounded(net*BigInt(x.tax_bps),10000n)
      return compare(x,net+tax,{subtotal:format(subtotal),net:format(net),tax:format(tax)})
    }
  },
  verify_usage:{
    description:'Check an AI bill against supplied rates per million tokens. Input includes cached tokens, output is separate. Flat rates, no tax or minimum. Round only the final sum half up to cents.',
    inputSchema:object({...fields,input_tokens:count,cached_tokens:count,output_tokens:count,input_per_million:rate,cached_per_million:rate,output_per_million:rate}),
    example:{currency:'USD',input_tokens:1000000,cached_tokens:800000,output_tokens:100000,input_per_million:'5',cached_per_million:'1',output_per_million:'15',billed:'6.50'},
    run(x){
      if(x.cached_tokens>x.input_tokens) throw new Invalid('Cached tokens exceed total input')
      const fresh=x.input_tokens-x.cached_tokens
      const a=BigInt(fresh)*scaled(x.input_per_million,6)
      const b=BigInt(x.cached_tokens)*scaled(x.cached_per_million,6)
      const c=BigInt(x.output_tokens)*scaled(x.output_per_million,6)
      return compare(x,rounded(a+b+c,10000000000n),{uncached_tokens:fresh,exact_cost:format(a+b+c,12)})
    }
  },
  verify_duplicates:{
    description:'Find repeated billing IDs within this one batch. Use opaque case-sensitive IDs unique per expected charge. Different amounts under one ID need review. Returned row numbers start at 1.',
    inputSchema:object({currency:fields.currency,events:batch(object({id:{type:'string',pattern:'^[A-Za-z0-9_.:-]{1,64}$'},amount:money}))}),
    example:{currency:'USD',events:[{id:'job-1',amount:'14.50'},{id:'job-2',amount:'8.00'},{id:'job-1',amount:'14.50'}]},
    run(x){
      const groups=new Map(),flags=[]
      let excess=0n
      x.events.forEach(({id,amount},i)=>{
        if(!groups.has(id))groups.set(id,[])
        groups.get(id).push({row:i+1,value:scaled(amount)})
      })
      for(const group of groups.values()){
        if(group.length===1)continue
        const conflict=group.some(g=>g.value!==group[0].value)
        if(!conflict)excess+=BigInt(group.length-1)*group[0].value
        flags.push({kind:conflict?'conflicting_amounts':'repeat',rows:group.map(g=>g.row)})
      }
      return {status:flags.length?'review':'clear',currency:x.currency,flags,possible_excess_excluding_conflicts:format(excess)}
    }
  }
}
export function check(name,input){
  if(!Object.hasOwn(checks,name))throw new Invalid('Unknown check')
  validate(input,checks[name].inputSchema,'input')
  return checks[name].run(input)
}
