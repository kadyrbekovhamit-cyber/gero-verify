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
