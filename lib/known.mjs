// Known calculation errors: confirmed bugs in public code, each with a public pull request, issue or write-up.
// search_known_errors is free everywhere; get_known_error returns the full record (paid over x402, free over MCP).
import data from '../data/known-errors.json' with {type:'json'}
import {object,Invalid} from './checks.mjs'

export const AREAS=['finance','pricing','risk','tax','public-budget','statistics','ml-numerics','numerics','gambling','other']
const byId=new Map(data.map(r=>[r.id,r]))
const lower=s=>String(s??'').toLowerCase()
const brief=r=>({id:r.id,title:r.title,project:r.project,publisher:r.publisher,area:r.area,component:r.component,upstream_status:r.status})
const haystack=new Map(data.map(r=>[r.id,lower([r.title,r.project,r.publisher,r.area,r.component,r.impact,r.wrong].join(' '))]))
const sample=data[0]?.id??'none'

export const known={
  search_known_errors:{
    title:'Search known calculation errors',
    description:'Use before relying on results from a finance, pricing, risk, tax or numerics library, or when asked to find published bugs in such code. Search confirmed calculation errors in public code: finance, pricing, risk, tax, public budget and numerics libraries (for example Goldman Sachs gs-quant, Google tf-quant-finance, ISDA CDM, QuantLib, FinancePy, PolicyEngine US tax and benefit rules). Each record has a public pull request, issue or write-up. Free. Returns ids and one-line titles; get_known_error gives the wrong and correct values, the reproducing input and the fix.',
    inputSchema:object({
      query:{type:'string',pattern:'^[^\\u0000-\\u001f]{0,200}$',description:'Words to match: library, function, formula or symptom, e.g. "beta benchmark" or "30E/360".'},
      project:{type:'string',pattern:'^[A-Za-z0-9_.-]{1,100}(/[A-Za-z0-9_.-]{1,100})?$',description:'owner/repo or repo name.'},
      area:{type:'string',pattern:'^('+AREAS.join('|')+')$',description:'One of: '+AREAS.join(', ')+'.'},
      limit:{type:'integer',minimum:1,maximum:50}
    },[]),
    example:{query:'beta benchmark'},
    run({query='',project,area,limit=20}){
      const words=lower(query).split(/\s+/).filter(Boolean)
      const p=lower(project)
      const hits=[]
      for(const r of data){
        if(p&&lower(r.project)!==p&&lower(r.project).split('/')[1]!==p)continue
        if(area&&r.area!==area)continue
        const h=haystack.get(r.id),score=words.filter(w=>h.includes(w)).length
        if(words.length&&!score)continue
        hits.push([score,r])
      }
      hits.sort((a,b)=>b[0]-a[0]||String(b[1].filed).localeCompare(String(a[1].filed)))
      return {status:hits.length?'found':'none',count:hits.length,results:hits.slice(0,limit).map(([,r])=>brief(r)),
        total_records:data.length,next:'Call get_known_error with an id for the wrong and correct values, the reproducing input and the fix.'}
    }
  },
  get_known_error:{
    title:'Get a known calculation error',
    description:'Use after search_known_errors, when a listed error may affect your result. Return one confirmed calculation error by id: the wrong result, the correct result, a minimal reproducing input, the impact, the fix, its status upstream and public links.',
    inputSchema:object({id:{type:'string',pattern:'^[a-z0-9][a-z0-9-]{0,99}$'}}),
    example:{id:sample},
    run({id}){
      const r=byId.get(id)
      if(!r)throw new Invalid('Unknown id. Find ids with search_known_errors')
      const {status,...rest}=r
      return {status:'found',...rest,upstream_status:status}
    }
  }
}
