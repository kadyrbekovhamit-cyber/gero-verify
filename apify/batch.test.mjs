import assert from 'node:assert/strict'
import test from 'node:test'
import fs from 'node:fs'
import {run,compute} from './batch.mjs'
const checks=JSON.parse(fs.readFileSync('.actor/input_schema.json')).properties.checks.prefill
test('sample produces three rows without charge IDs',async()=>{
 let writes=0
 await run({getInput:async()=>({checks}),pushData:async rows=>{
   writes++
   assert.equal(rows.length,3)
   assert.equal(rows[0].expected,'150.50')
   assert.equal(rows[1].billed_minus_expected,'3.20')
   assert.equal(rows[2].possible_excess_excluding_conflicts,'14.50')
   assert.ok(!JSON.stringify(rows).includes('job-1'))
 }})
 assert.equal(writes,1)
})
test('invalid last check produces no dataset write',async()=>{
 let writes=0
 await assert.rejects(run({getInput:async()=>({checks:[...checks,{}]}),pushData:()=>writes++}),/Check 4/)
 assert.equal(writes,0)
})
test('100 checks produce 100 results and 101 are rejected',()=>{
 assert.equal(compute({checks:Array(100).fill(checks[1])}).length,100)
 assert.throws(()=>compute({checks:Array(101).fill(checks[1])}))
})
