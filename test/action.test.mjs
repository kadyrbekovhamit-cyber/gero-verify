import test from 'node:test'
import assert from 'node:assert/strict'
import {readFileSync} from 'node:fs'
import {scan,compareVersions,bounds,verdict} from '../action/check.mjs'

const res=scan(new URL('./fixtures/ghcheck',import.meta.url).pathname)
const find=(pkg,file)=>res.findings.find(f=>f.package===pkg&&(!file||f.dependency.file===file))
const kinds=f=>f.items.reduce((c,i)=>(c[i.kind]=(c[i.kind]||0)+1,c),{})

test('versions compare numerically, pre-releases before releases',()=>{
  assert.equal(compareVersions('1.10','1.9'),1)
  assert.equal(compareVersions('1.36','1.36.0'),0)
  assert.equal(compareVersions('1.24.0rc2','1.24.0'),-1)
  assert.equal(compareVersions('v2.0.0','1.99'),1)
})
test('requirement bounds',()=>{
  assert.deepEqual(bounds('==1.30'),{exact:'1.30'})
  assert.deepEqual(bounds('>=1.2,<2'),{min:'1.2'})
  assert.deepEqual(bounds('^3.0.0'),{min:'3.0.0'})
  assert.deepEqual(bounds('10.4.0'),{exact:'10.4.0'})
  assert.deepEqual(bounds(''),{})
})
test('pinned old QuantLib: errors fixed after 1.30 are flagged, older fixes are not',()=>{
  const f=find('QuantLib','py/requirements.txt'),k=kinds(f)
  assert.ok(k.affected>0)
  for(const i of f.items.filter(i=>i.kind==='affected'))assert.equal(compareVersions('1.30',i.fixed),-1)
  const old=JSON.parse(readFileSync(new URL('../data/known-errors.json',import.meta.url))).filter(r=>r.project==='lballabio/QuantLib'&&r.fixed_in?.version&&compareVersions(r.fixed_in.version,'1.30')<=0)
  assert.ok(old.length>0)
  for(const r of old)assert.ok(!f.items.some(i=>i.record.id===r.id),r.id)
})
test('unfixed errors are flagged whatever the version',()=>{
  assert.equal(kinds(find('gs-quant')).unfixed,6)
  assert.ok(kinds(find('luxon')).unfixed>0)
  assert.ok(kinds(find('github.com/razorpay/go-financial')).unfixed>0)
  assert.ok(kinds(find('com.opengamma.strata')).unfixed>0)
})
test('a lower bound at or past every fix leaves nothing but unreleased fixes',()=>{
  const f=find('policyengine-us')
  assert.ok(!f||f.items.every(i=>['unreleased','unknown','unfixed','reported'].includes(i.kind)))
})
test('lock file versions are used',()=>assert.ok(kinds(find('onnx','lock/poetry.lock')).affected>0))
test('project names and descriptions in pyproject are not dependencies',()=>{
  assert.ok(!res.findings.some(f=>f.dependency.file==='py/pyproject.toml'&&['bt','toad'].includes(f.package)))
  assert.ok(find('bt','py/requirements.txt'))
})
test('unrelated packages are ignored',()=>assert.ok(!res.findings.some(f=>['numpy','left-pad','requests'].includes(f.package))))
test('verdicts',()=>{
  const pkg={name:'x'},fixed={status:'fixed_upstream',fixed_in:{version:'2.0',basis:'first release tag containing the fix'}}
  assert.equal(verdict(fixed,pkg,{spec:'==1.9'}).kind,'affected')
  assert.equal(verdict(fixed,pkg,{spec:'==2.0'}).kind,'ok')
  assert.equal(verdict(fixed,pkg,{spec:'>=2.1'}).kind,'ok')
  assert.equal(verdict(fixed,pkg,{spec:'>=1.0'}).kind,'check')
  assert.equal(verdict(fixed,{name:'x',versions:false},{spec:'==1.0'}).kind,'unknown')
  assert.equal(verdict({status:'open'},pkg,{spec:'==9'}).kind,'unfixed')
  assert.equal(verdict({status:'merged',fixed_in:{version:null,basis:'merged, not in a release yet'}},pkg,{spec:''}).kind,'unreleased')
})
test('every fixed record carries fixed_in, every mapped project is in the data',()=>{
  const recs=JSON.parse(readFileSync(new URL('../data/known-errors.json',import.meta.url)))
  for(const r of recs)if(['merged','fixed_upstream'].includes(r.status))assert.ok(r.fixed_in&&'version' in r.fixed_in&&r.fixed_in.basis,r.id)
  const pk=JSON.parse(readFileSync(new URL('../data/packages.json',import.meta.url)))
  const projects=new Set(recs.map(r=>r.project))
  for(const p of Object.keys(pk))assert.ok(projects.has(p),p)
})
