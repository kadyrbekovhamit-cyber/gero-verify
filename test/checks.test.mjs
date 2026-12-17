import {test} from 'node:test'
import assert from 'node:assert/strict'
import {check,checks,Invalid} from '../lib/checks.mjs'
import {bucket,increment,summarize} from '../lib/meter.mjs'
const inv=x=>check('verify_invoice',{...checks.verify_invoice.example,...x})
const usage=x=>check('verify_usage',{...checks.verify_usage.example,...x})
const dupe=events=>check('verify_duplicates',{currency:'USD',events})
test('invoice with discount',()=>assert.equal(inv().billed_minus_expected,'4.50'))
test('invoice half cent after aggregation',()=>assert.equal(inv({discount:'0',tax_bps:500,lines:[{qty:1,unit_price:'0.05'},{qty:1,unit_price:'0.05'}]}).expected,'0.11'))
test('large amounts stay exact',()=>assert.equal(inv({tax_bps:0,discount:'0.01',lines:[{qty:1000000000,unit_price:'999999999999.99'}]}).expected,'999999999999989999999.99'))
test('cache already in total',()=>assert.equal(usage().expected,'3.30'))
test('round only once',()=>assert.equal(usage({input_tokens:500,cached_tokens:0,output_tokens:100,input_per_million:'5',output_per_million:'25',billed:'0.01'}).status,'match'))
test('micro rate',()=>assert.equal(usage({input_tokens:1,cached_tokens:0,output_tokens:0,input_per_million:'0.000001'}).exact_cost,'0.000000000001'))
test('different IDs equal prices',()=>assert.equal(dupe([{id:'a',amount:'3'},{id:'b',amount:'3'}]).status,'clear'))
test('conflicts never counted as excess',()=>{
 const d=dupe(['3','3.00','4'].map(amount=>({id:'a',amount})))
 assert.equal(d.flags[0].kind,'conflicting_amounts')
 assert.equal(d.possible_excess_excluding_conflicts,'0.00')
})
test('three charges',()=>assert.equal(dupe(['1','1.0','1.00'].map(amount=>({id:'__proto__',amount}))).possible_excess_excluding_conflicts,'2.00'))
test('reject guesses and invalid values',()=>{
 for(const x of [{discount:'151'},{tax_bps:0.5},{lines:[]},{extra:'hi'},{billed:'-1'},{billed:'1.001'},{billed:1},{billed:'1e2'},{currency:'us'}])assert.throws(()=>inv(x),Invalid)
 assert.throws(()=>usage({cached_tokens:1000001}),Invalid)
 assert.throws(()=>dupe([]),Invalid)
 assert.throws(()=>check('constructor',{}),Invalid)
})
test('separate tests from live, never surface client ID',()=>{
 const db={days:{},installs:{}}
 const id=bucket({'x-gero-install':'a'.repeat(32)}).install
 for(const m of ['test','live','live','demo']) increment(db,'2026-01-01',m+'/mcp/verify_usage/above/codex',m==='live'?id:null)
 assert.equal(db.installs[id].calls,2)
 assert.equal(summarize(db).live,2)
 assert.equal(summarize(db).flagged,2)
 assert.equal(JSON.stringify(summarize(db)).includes(id),false)
})

const loan=x=>check('verify_loan_payment',{currency:'USD',principal:'120000.00',annual_rate_percent:'3.5',periods_per_year:12,periods:360,claimed_payment:'538.85',...x})
const apr=x=>check('verify_loan_apr',{currency:'USD',principal:'200000.00',prepaid_finance_charges:'0',payment:'1000.00',periods_per_year:12,periods:360,claimed_apr_percent:'4.3871',...x})
test('loan payment control',()=>{
 assert.equal(loan().status,'match')
 assert.equal(loan().exact_payment,'538.8536253706')
})
test('zero rate pays principal over n (FinancePy 1.1.2 raised ZeroDivisionError)',()=>assert.equal(loan({annual_rate_percent:'0',claimed_payment:'333.33'}).status,'match'))
test('tiny rate stays exact (FinancePy 1.1.2 returned 333.60 at 1e-12)',()=>{
 const r=loan({annual_rate_percent:'0.0000000001',claimed_payment:'333.60'})
 assert.equal(r.expected,'333.33')
 assert.equal(r.exact_payment,'333.3333333383')
 assert.equal(r.status,'above')
})
test('loan conventions explain a mismatch',()=>{
 const small={principal:'10000.00',annual_rate_percent:'12',periods:12}
 assert.equal(loan({...small,claimed_payment:'888.49'}).status,'match')
 assert.equal(loan({...small,claimed_payment:'933.33'}).consistent_with[0].convention,'flat_add_on_interest')
 assert.equal(loan({...small,claimed_payment:'879.69'}).consistent_with[0].convention,'payments_at_period_start')
 assert.equal(loan({claimed_payment:'350.00'}).consistent_with[0].convention,'interest_only')
 assert.equal(loan({...small,claimed_payment:'1614.37'}).consistent_with[0].convention,'annual_rate_applied_each_period')
 assert.equal(loan({...small,claimed_payment:'833.33'}).consistent_with[0].convention,'interest_ignored')
 assert.equal(loan({...small,claimed_payment:'700.00'}).consistent_with,'no listed convention; check the inputs')
})
test('APR by actuarial method (PyXIRR 0.10.8 returned 13.5844% a month for this loan)',()=>{
 assert.equal(apr().status,'within_tolerance')
 assert.equal(apr().apr_percent,'4.3871')
 assert.equal(apr({claimed_apr_percent:'163.0128'}).status,'above')
})
test('APR tolerance is 1/8 point',()=>{
 assert.equal(apr({claimed_apr_percent:'4.5121'}).status,'within_tolerance')
 assert.equal(apr({claimed_apr_percent:'4.5122'}).status,'above')
 assert.equal(apr({claimed_apr_percent:'4.2622'}).status,'within_tolerance')
 assert.equal(apr({claimed_apr_percent:'4.2621'}).status,'below')
})
test('APR that ignores prepaid finance charges',()=>{
 const r=apr({prepaid_finance_charges:'4000.00'})
 assert.equal(r.status,'below')
 assert.equal(r.apr_percent,'4.5591')
 assert.equal(r.consistent_with[0].convention,'prepaid_finance_charges_ignored')
})
test('APR zero interest and invalid loans',()=>{
 assert.equal(apr({payment:'1000.00',periods:200,claimed_apr_percent:'0'}).status,'within_tolerance')
 assert.throws(()=>apr({payment:'100.00'}),Invalid)
 assert.throws(()=>apr({prepaid_finance_charges:'200000.00'}),Invalid)
 assert.throws(()=>loan({periods_per_year:5}),Invalid)
 assert.throws(()=>loan({periods:1201}),Invalid)
 assert.throws(()=>loan({principal:'0'}),Invalid)
})
test('long loans stay fast',()=>{
 const t=Date.now()
 loan({periods:1200,periods_per_year:52,annual_rate_percent:'999.9999999999'})
 apr({periods:1200,payment:'5000.00',claimed_apr_percent:'30'})
 assert.ok(Date.now()-t<2000)
})

test('invalid field names the sample value',()=>{
 assert.throws(()=>check('verify_loan_apr',{...checks.verify_loan_apr.example,principal:'-5'}),e=>e instanceof Invalid&&/input\.principal.*Example value: "200000\.00"/.test(e.message))
})
