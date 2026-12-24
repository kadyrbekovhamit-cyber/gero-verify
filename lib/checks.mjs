// One currency per request. All monetary arithmetic uses scaled integers.
const money={type:'string',pattern:'^(0|[1-9][0-9]{0,11})([.][0-9]{1,2})?$'}
const rate={...money,pattern:money.pattern.replace('1,2','1,6')}
const count={type:'integer',minimum:0,maximum:1000000000}
export const object=(properties,required=Object.keys(properties))=>({type:'object',additionalProperties:false,properties,required})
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
export class Invalid extends Error {constructor(message,http=422){super(message);this.http=http}}

// Loans: exact rational arithmetic. A rate is a percentage with up to 10 decimals, scaled by 1e10.
const percent={type:'string',pattern:'^(0|[1-9][0-9]{0,2})([.][0-9]{1,10})?$'}
const perYear={type:'integer',minimum:1,maximum:52,enum:[1,2,4,12,24,26,52]}
const periods={type:'integer',minimum:1,maximum:1200}
const P=10n**12n // 100% scaled by 1e10
const half=(num,den)=>(2n*num+den)/(2n*den) // round half up, num>=0
const dec=(num,den,d)=>{ // signed num/den to d decimals, half away from zero
  const neg=(num<0n)!==(den<0n),a=num<0n?-num:num,b=den<0n?-den:den,v=half(a*10n**BigInt(d),b)
  return format(neg&&v>0n?-v:v,d)
}
// Payment in cents as num/den for principal L (cents), annual rate A (scaled), m periods a year, n periods.
function annuity(L,A,m,n,due=false){
  if(A===0n) return [L,BigInt(n)]
  const D=P*BigInt(m),X=(D+A)**BigInt(n),Y=D**BigInt(n)
  return due?[L*A*X,(X-Y)*(D+A)]:[L*A*X,D*(X-Y)]
}
// Sign of PV(payments at per-period rate k/S) minus amount financed.
function excessPV(pay,af,n,k,S){
  const X=(S+k)**BigInt(n),Y=S**BigInt(n)
  return k===0n?pay*BigInt(n)-af:S*pay*(X-Y)-af*k*X
}
// Per-period rate as k/S with S=1e14: the largest k whose present value still covers the amount financed.
function periodicRate(pay,af,n){
  const S=10n**14n
  if(pay*BigInt(n)<af) throw new Invalid('Payments do not repay the amount financed')
  let lo=0n,hi=S
  while(excessPV(pay,af,n,hi,S)>0n) hi*=2n
  while(hi-lo>1n){const mid=(lo+hi)/2n;excessPV(pay,af,n,mid,S)>0n?lo=mid:hi=mid}
  return [lo,S]
}
export function validate(v,s,path){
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
      if(!Number.isSafeInteger(v)||v<s.minimum||v>s.maximum||(s.enum&&!s.enum.includes(v))) fail()
      break
    case 'string':
      if(typeof v!=='string'||!new RegExp(s.pattern).test(v)) fail()
      break
    default: fail()
  }
}
export const checks={
  verify_invoice:{
    title:'Check an invoice total',
    description:'Use before paying, approving or sending an invoice, or when asked to double-check an invoice total. Recompute a two-decimal invoice. Integer quantities, tax-exclusive unit prices, fixed discount before tax. One tax rate in basis points, rounded half up on the net subtotal.',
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
    title:'Check an AI token bill',
    description:'Check a token bill at flat per-million rates. input_mode defaults to inclusive (input_tokens includes cached_tokens). For fresh input counted separately, use separate. Confirm the convention first. Returns normalized counts, a replay test and possible causes of a discrepancy. Round the final sum half up to cents. Excludes tax and minimums.',
    inputSchema:object({...fields,input_tokens:count,cached_tokens:count,output_tokens:count,input_per_million:rate,cached_per_million:rate,output_per_million:rate,
      input_mode:{type:'string',pattern:'^(inclusive|separate)$',enum:['inclusive','separate'],default:'inclusive',description:'inclusive counts cache hits within input_tokens. separate means input_tokens counts fresh tokens only.'}},
      [...Object.keys(fields),'input_tokens','cached_tokens','output_tokens','input_per_million','cached_per_million','output_per_million']),
    example:{currency:'USD',input_tokens:1000000,cached_tokens:800000,output_tokens:100000,input_per_million:'5',cached_per_million:'1',output_per_million:'15',billed:'6.50'},
    run(x){
      const mode=x.input_mode??'inclusive'
      const cached=x.cached_tokens
      const fresh=mode==='separate'?x.input_tokens:x.input_tokens-cached
      if(fresh<0) throw new Invalid('Cached tokens exceed total input. Check the input convention.')
      const total=fresh+cached
      const freshRate=scaled(x.input_per_million,6),cacheRate=scaled(x.cached_per_million,6)
      const output=BigInt(x.output_tokens)*scaled(x.output_per_million,6)
      const raw=BigInt(fresh)*freshRate+BigInt(cached)*cacheRate+output
      const cents=v=>rounded(v,10000000000n)
      const result=compare(x,cents(raw),{
        uncached_tokens:fresh,exact_cost:format(raw,12),input_mode:mode,
        mapping:{total_input:total,fresh_input:fresh,cached_input:cached,
          rule:mode==='separate'?'Use input_tokens as fresh. Add cached_tokens once for total input.':'Subtract cached_tokens once from input_tokens to get fresh input.'},
        breakdown:{fresh:format(BigInt(fresh)*freshRate,12),cached:format(BigInt(cached)*cacheRate,12),output:format(output,12)}
      })
      // Test alternative billing rules against the invoice without changing the supplied convention.
      if(result.status!=='match'&&cached>0){
        const alternatives=[
          ['cache_at_fresh_rate',BigInt(total)*freshRate+output,'Check the cache rate before charging the cached portion as fresh.'],
          ['cached_input_omitted',BigInt(fresh)*freshRate+output,'Check whether cached input was left out of the bill.'],
          ['cache_counted_twice',raw+BigInt(cached)*freshRate,'Check whether cache hits were counted as both fresh and cached.']
        ]
        const hits=alternatives.filter(([,cost])=>cents(cost)===scaled(x.billed))
        if(hits.length)result.consistent_with=hits.map(([convention,cost,review])=>({convention,amount:format(cents(cost)),review}))
      }
      // Keep the replay within the schema even for very large charges.
      result.regression_test={arguments:{...x,input_mode:mode},expected:result.expected,expected_status:result.status}
      return result
    }
  },
  verify_duplicates:{
    title:'Find duplicate charges',
    description:'Use before paying a batch of charges, payouts or invoices, to catch the same charge billed twice. Find repeated billing IDs within this one batch. Use opaque case-sensitive IDs unique per expected charge. Different amounts under one ID need review. Returned row numbers start at 1.',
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
  },
  verify_loan_payment:{
    title:'Check a loan payment',
    description:'Use before quoting, accepting or disputing a monthly loan or mortgage payment. Recompute the level payment of a fully amortizing loan: nominal annual rate divided by periods per year, payments at period end, payment rounded half up to cents. If the claimed payment differs, report which common convention reproduces it.',
    inputSchema:object({currency:fields.currency,principal:money,annual_rate_percent:percent,periods_per_year:perYear,periods,claimed_payment:money}),
    example:{currency:'USD',principal:'120000.00',annual_rate_percent:'3.5',periods_per_year:12,periods:360,claimed_payment:'350.00'},
    run(x){
      const L=scaled(x.principal),A=scaled(x.annual_rate_percent,10),m=x.periods_per_year,n=x.periods
      if(L===0n) throw new Invalid('Principal must be positive')
      const [num,den]=annuity(L,A,m,n),expected=half(num,den),claimed=scaled(x.claimed_payment)
      const alternatives={
        annual_rate_applied_each_period:A===0n?null:annuity(L,A,1,n),
        payments_at_period_start:A===0n?null:annuity(L,A,m,n,true),
        flat_add_on_interest:[L*(P*BigInt(m)+A*BigInt(n)),P*BigInt(m)*BigInt(n)],
        interest_ignored:[L,BigInt(n)],
        interest_only:A===0n?null:[L*A,P*BigInt(m)]
      }
      const matches=Object.entries(alternatives).filter(([,v])=>v&&v[1]!==0n&&(c=>c-claimed<=1n&&claimed-c<=1n)(half(...v)))
        .map(([k,v])=>({convention:k,payment:format(half(...v))}))
      const result=compare({currency:x.currency,billed:x.claimed_payment},expected,{
        periodic_rate_percent:dec(A,BigInt(m)*10n**10n,14),exact_payment:dec(num,den*100n,10),
        total_of_payments_at_rounded_payment:format(expected*BigInt(n))})
      const {billed,billed_minus_expected,...rest}=result
      return {...rest,claimed:billed,claimed_minus_expected:billed_minus_expected,
        ...(result.status==='match'?{}:{consistent_with:matches.length?matches:'no listed convention; check the inputs'})}
    }
  },
  verify_loan_apr:{
    title:'Check a loan APR',
    description:'Use before quoting, accepting or disclosing a loan APR. Check a disclosed APR for a closed-end loan with equal payments and regular periods, by the US Regulation Z actuarial method. Amount financed = principal minus prepaid finance charges. Within 1/8 of a percentage point counts as accurate for a regular transaction (12 CFR 1026.22(a)(2)).',
    inputSchema:object({currency:fields.currency,principal:money,prepaid_finance_charges:money,payment:money,periods_per_year:perYear,periods,claimed_apr_percent:percent}),
    example:{currency:'USD',principal:'200000.00',prepaid_finance_charges:'4000.00',payment:'1000.00',periods_per_year:12,periods:360,claimed_apr_percent:'4.3871'},
    run(x){
      const L=scaled(x.principal),F=scaled(x.prepaid_finance_charges),pay=scaled(x.payment),m=BigInt(x.periods_per_year),n=x.periods
      if(F>=L) throw new Invalid('Prepaid finance charges must be below the principal')
      if(pay===0n) throw new Invalid('Payment must be positive')
      const apr=af=>{const [k,S]=periodicRate(pay,af,n);return [k*m*100n,S]} // APR percent as num/den
      const [num,den]=apr(L-F),[num0,den0]=apr(L)
      const claimed=scaled(x.claimed_apr_percent,10)*den // claimed percent * den / 1e10
      const actual=num*10n**10n,tol=den*10n**10n/8n
      const diff=claimed-actual
      const status=(diff<=tol&&-diff<=tol)?'within_tolerance':diff>0n?'above':'below'
      const ignored=scaled(x.claimed_apr_percent,10)*den0-num0*10n**10n
      return {status,currency:x.currency,claimed_apr_percent:x.claimed_apr_percent,
        apr_percent:dec(num,den,4),claimed_minus_apr_points:dec(diff,den*10n**10n,4),
        amount_financed:format(L-F),apr_without_prepaid_charges_percent:dec(num0,den0,4),
        ...(status!=='within_tolerance'&&F>0n&&(ignored<=tol&&-ignored<=tol)?{consistent_with:[{convention:'prepaid_finance_charges_ignored',apr_percent:dec(num0,den0,4)}]}:{}),
        scope:'Equal payments, regular first period, no odd days. Not the EU APRC.'}
    }
  }
}
export function check(name,input){
  if(!Object.hasOwn(checks,name))throw new Invalid('Unknown check')
  try{validate(input,checks[name].inputSchema,'input')}
  catch(e){
    // Name the field and show the value the sample uses, so a caller can fix the request in one step.
    const field=/input\.([A-Za-z_]+)/.exec(e.message)?.[1],sample=checks[name].example[field]
    if(sample!==undefined&&typeof sample!=='object')e.message+='. Example value: '+JSON.stringify(sample)
    throw e
  }
  return checks[name].run(input)
}
