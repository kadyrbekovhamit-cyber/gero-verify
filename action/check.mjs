#!/usr/bin/env node
// Finds dependencies with confirmed calculation errors from data/known-errors.json.
// Runs as a GitHub Action (action.yml) or from the command line: node action/check.mjs [folder] [--fail-on=affected] [--json]
import {readFileSync,readdirSync,appendFileSync} from 'node:fs'
import {join,relative,basename} from 'node:path'
import {fileURLToPath} from 'node:url'

const here=fileURLToPath(new URL('..',import.meta.url))
const RECORDS=JSON.parse(readFileSync(join(here,'data/known-errors.json'),'utf8'))
const PACKAGES=JSON.parse(readFileSync(join(here,'data/packages.json'),'utf8'))
const SKIP_DIRS=new Set(['.git','node_modules','.venv','venv','env','.tox','.nox','site-packages','dist','build','target','vendor','.next','__pycache__','.mypy_cache','Pods','.build'])
const UNFIXED=new Set(['open','issue_open']),FIXED=new Set(['merged','fixed_upstream'])

// ---------- names and versions ----------
const norm=(eco,n)=>eco==='pypi'?n.toLowerCase().replace(/[-_.]+/g,'-'):eco==='maven'||eco==='swift'||eco==='go'?n:n.toLowerCase()
const esc=s=>s.replace(/[.*+?^${}()|[\]\\]/g,'\\$&')

export function parseVersion(v){
  const s=String(v).trim().replace(/^[v=]+/i,'')
  const m=s.match(/^(\d+(?:\.\d+)*)(.*)$/)
  if(!m)return null
  const rest=m[2].toLowerCase()
  const tier=/^[-_.+]?(post|r(ev)?\d|-\d)/.test(rest)?1:/^[-_.]?(a|b|c|rc|alpha|beta|pre|preview|dev)/.test(rest)?-1:0
  return {release:m[1].split('.').map(Number),tier}
}
export function compareVersions(a,b){
  const x=parseVersion(a),y=parseVersion(b)
  if(!x||!y)return null
  for(let i=0;i<Math.max(x.release.length,y.release.length);i++){
    const d=(x.release[i]??0)-(y.release[i]??0)
    if(d)return Math.sign(d)
  }
  return Math.sign(x.tier-y.tier)
}
// What a requirement says about the version in use: exact (pinned or locked) or a lower bound.
export function bounds(spec){
  const s=String(spec??'').trim()
  if(!s||s==='*'||/^latest$/i.test(s))return {}
  if(/^\d[\w.+-]*$/.test(s)||/^v\d[\w.+-]*$/.test(s))return {exact:s.replace(/^v/,'')}
  const parts=s.split(/\s*,\s*|\s+(?=[<>=!~^])/).filter(Boolean)
  const out={}
  for(const p of parts){
    const m=p.match(/^(===|==|=|>=|~=|\^|~|>|<=|<|!=)\s*v?([\w.+*-]+)$/)
    if(!m)continue
    const [,op,ver]=m
    if(['===','==','='].includes(op)&&!ver.includes('*'))out.exact=ver
    else if(['>=','~=','^','~','>'].includes(op))out.min=ver
    else if(op==='=='&&ver.includes('*'))out.min=ver.replace(/\.?\*.*/,'')||undefined
  }
  const r=s.match(/^\[\s*([\w.+-]+)\s*,/)
  if(r)out.min=r[1]
  const pinned=s.match(/^\[\s*([\w.+-]+)\s*\]$/)
  if(pinned)out.exact=pinned[1]
  return out
}

// ---------- index of known packages ----------
function buildIndex(){
  const byKey=new Map()
  for(const [project,pkgs] of Object.entries(PACKAGES))for(const p of pkgs){
    const key=p.ecosystem+':'+norm(p.ecosystem,p.name)
    if(!byKey.has(key))byKey.set(key,{...p,projects:[]})
    byKey.get(key).projects.push(project)
  }
  const recordsByProject=new Map()
  for(const r of RECORDS){
    if(!recordsByProject.has(r.project))recordsByProject.set(r.project,[])
    recordsByProject.get(r.project).push(r)
  }
  return {byKey,recordsByProject,list:eco=>[...byKey.values()].filter(p=>p.ecosystem===eco)}
}

// ---------- parsers: each returns [{ecosystem,name,spec,line}] ----------
const lineOf=(text,idx)=>text.slice(0,idx).split('\n').length
function pyRequirementLines(text,names){
  const out=[]
  text.split('\n').forEach((raw,i)=>{
    const line=raw.replace(/\s+#.*$/,'')
    for(const n of names){
      const m=line.match(new RegExp('^\\s*(?:-\\s+)?'+n.re+'(?:\\[[^\\]]*\\])?\\s*((?:(?:===|==|>=|<=|~=|!=|=|<|>)\\s*[\\w.*+!-]+\\s*,?\\s*)*)\\s*(?:;|$)','i'))
      if(m)out.push({ecosystem:'pypi',name:n.name,spec:m[1].trim().replace(/,$/,''),line:i+1})
    }
  })
  return out
}
function pyQuoted(text,names){
  const out=[]
  for(const n of names){
    const re=new RegExp('["\']'+n.re+'(?:\\[[^\\]"\']*\\])?\\s*((?:(?:===|==|>=|<=|~=|!=|<|>)\\s*[\\w.*+!-]+\\s*,?\\s*)*)\\s*(?:;[^"\']*)?["\']','gi')
    for(const m of text.matchAll(re)){
      const before=text.slice(text.lastIndexOf('\n',m.index)+1,m.index)
      if(/^\s*(name|description|summary)\s*=/i.test(before))continue
      out.push({ecosystem:'pypi',name:n.name,spec:m[1].trim().replace(/,$/,''),line:lineOf(text,m.index)})
    }
  }
  return out
}
function tomlDependencyKeys(text,names,tablePattern){
  const out=[]
  let table=''
  text.split('\n').forEach((line,i)=>{
    const t=line.match(/^\s*\[+([^\]]+)\]+/)
    if(t){table=t[1].trim();return}
    if(!tablePattern.test(table))return
    for(const n of names){
      const m=line.match(new RegExp('^\\s*["\']?'+n.re+'["\']?\\s*=\\s*(?:\\{[^}]*?version\\s*=\\s*)?["\']([^"\']*)["\']','i'))
      if(m)out.push({ecosystem:'pypi',name:n.name,spec:m[1].replace(/^\^/,'^'),line:i+1})
      else if(new RegExp('^\\s*["\']?'+n.re+'["\']?\\s*=','i').test(line))out.push({ecosystem:'pypi',name:n.name,spec:'',line:i+1})
    }
  })
  return out
}
function tomlLockPackages(text,eco,names){
  const out=[],wanted=new Map(names.map(n=>[norm(eco,n.name),n.name]))
  const blocks=text.split(/^\[\[package\]\]\s*$/m)
  let offset=0
  for(const b of blocks){
    const name=b.match(/^name\s*=\s*"([^"]+)"/m),ver=b.match(/^version\s*=\s*"([^"]+)"/m)
    if(name&&ver&&wanted.has(norm(eco,name[1])))out.push({ecosystem:eco,name:wanted.get(norm(eco,name[1])),spec:'=='+ver[1],line:lineOf(text,offset+name.index)})
    offset+=b.length+'[[package]]'.length+1
  }
  return out
}
function condaEnv(text,names){
  const out=[]
  text.split('\n').forEach((line,i)=>{
    for(const n of names){
      const m=line.match(new RegExp('^\\s*-\\s*(?:conda-forge::)?'+n.re+'\\s*((?:==|>=|<=|=|<|>)\\s*[\\w.*+-]+)?\\s*(?:#.*)?$','i'))
      if(m)out.push({ecosystem:'pypi',name:n.name,spec:(m[1]||'').replace(/^=(?!=)/,'=='),line:i+1})
    }
  })
  return out
}
function jsonKeyLine(text,key){const i=text.indexOf(JSON.stringify(key));return i<0?1:lineOf(text,i)}
function packageJson(text,idx){
  const j=JSON.parse(text),out=[]
  for(const f of ['dependencies','devDependencies','peerDependencies','optionalDependencies'])
    for(const [name,spec] of Object.entries(j[f]||{}))
      if(idx.byKey.has('npm:'+norm('npm',name)))out.push({ecosystem:'npm',name,spec:String(spec),line:jsonKeyLine(text,name)})
  return out
}
function packageLock(text,idx){
  const j=JSON.parse(text),out=[]
  for(const [path,info] of Object.entries(j.packages||{})){
    const name=path.split('node_modules/').pop()
    if(path&&info.version&&idx.byKey.has('npm:'+norm('npm',name)))out.push({ecosystem:'npm',name,spec:info.version,line:jsonKeyLine(text,path)})
  }
  if(!j.packages)for(const [name,info] of Object.entries(j.dependencies||{}))
    if(info.version&&idx.byKey.has('npm:'+norm('npm',name)))out.push({ecosystem:'npm',name,spec:info.version,line:jsonKeyLine(text,name)})
  return out
}
function yarnLock(text,idx){
  const out=[]
  const lines=text.split('\n')
  lines.forEach((line,i)=>{
    if(/^\s/.test(line)||!line.trim()||line.startsWith('#'))return
    const first=line.replace(/^"/,'').split(/[,:]/)[0].trim().replace(/"$/,'')
    const name=first.startsWith('@')?'@'+first.slice(1).split('@')[0]:first.split('@')[0]
    if(!idx.byKey.has('npm:'+norm('npm',name)))return
    for(let k=i+1;k<lines.length&&/^\s/.test(lines[k]);k++){
      const v=lines[k].match(/^\s+version:?\s+"?([^"\s]+)"?/)
      if(v){out.push({ecosystem:'npm',name,spec:v[1],line:i+1});break}
    }
  })
  return out
}
function pnpmLock(text,idx){
  const out=[]
  text.split('\n').forEach((line,i)=>{
    const m=line.match(/^\s+'?\/?((?:@[^@\s'/]+\/)?[^@\s'/]+)[@/](\d[^\s:('"]*)'?:/)
    if(m&&idx.byKey.has('npm:'+norm('npm',m[1])))out.push({ecosystem:'npm',name:m[1],spec:m[2],line:i+1})
  })
  return out
}
function pipfileLock(text,names){
  const j=JSON.parse(text),out=[],wanted=new Map(names.map(n=>[norm('pypi',n.name),n.name]))
  for(const sec of ['default','develop'])for(const [name,info] of Object.entries(j[sec]||{}))
    if(wanted.has(norm('pypi',name))&&info.version)out.push({ecosystem:'pypi',name:wanted.get(norm('pypi',name)),spec:info.version,line:jsonKeyLine(text,name)})
  return out
}
function pom(text,idx){
  const out=[]
  for(const m of text.matchAll(/<dependency>([\s\S]*?)<\/dependency>/g)){
    const g=m[1].match(/<groupId>\s*([^<\s]+)\s*<\/groupId>/),v=m[1].match(/<version>\s*([^<\s]+)\s*<\/version>/)
    if(!g)continue
    for(const p of idx.list('maven'))if(g[1]===p.name||g[1].startsWith(p.name+'.'))
      out.push({ecosystem:'maven',name:p.name,spec:v&&!v[1].includes('$')?v[1]:'',line:lineOf(text,m.index)})
  }
  return out
}
function gradle(text,idx){
  const out=[]
  for(const p of idx.list('maven'))
    for(const m of text.matchAll(new RegExp('["\']'+esc(p.name)+'(?:\\.[\\w.-]+)?:[\\w.-]+(?::([\\w.+-]+))?["\']','g')))
      out.push({ecosystem:'maven',name:p.name,spec:m[1]||'',line:lineOf(text,m.index)})
  return out
}
function goMod(text,idx){
  const out=[]
  text.split('\n').forEach((line,i)=>{
    for(const p of idx.list('go')){
      const m=line.match(new RegExp('(?:^|\\s)'+esc(p.name)+'(?:/v\\d+)?\\s+(v[\\w.+-]+)'))
      if(m)out.push({ecosystem:'go',name:p.name,spec:m[1],line:i+1})
    }
  })
  return out
}
function composerJson(text,idx){
  const j=JSON.parse(text),out=[]
  for(const f of ['require','require-dev'])for(const [name,spec] of Object.entries(j[f]||{}))
    if(idx.byKey.has('composer:'+norm('composer',name)))out.push({ecosystem:'composer',name,spec:String(spec),line:jsonKeyLine(text,name)})
  return out
}
function composerLock(text,idx){
  const j=JSON.parse(text),out=[]
  for(const p of [...(j.packages||[]),...(j['packages-dev']||[])])
    if(idx.byKey.has('composer:'+norm('composer',p.name)))out.push({ecosystem:'composer',name:p.name,spec:String(p.version),line:jsonKeyLine(text,p.name)})
  return out
}
function swiftPackage(text,idx){
  const out=[]
  for(const p of idx.list('swift'))
    for(const m of text.matchAll(new RegExp('github\\.com/'+esc(p.name)+'(?:\\.git)?["\']\\s*,\\s*(?:from:\\s*|exact:\\s*|\\.upToNextMajor\\(from:\\s*|\\.upToNextMinor\\(from:\\s*)?(?:"([\\w.+-]+)")?','gi'))){
      const exact=/exact:/.test(m[0])
      out.push({ecosystem:'swift',name:p.name,spec:m[1]?(exact?m[1]:'>='+m[1]):'',line:lineOf(text,m.index)})
    }
  return out
}
function swiftResolved(text,idx){
  const j=JSON.parse(text),out=[]
  const pins=j.pins||j.object?.pins||[]
  for(const pin of pins){
    const loc=String(pin.location||pin.repositoryURL||'')
    for(const p of idx.list('swift'))
      if(loc.toLowerCase().includes('github.com/'+p.name.toLowerCase()))out.push({ecosystem:'swift',name:p.name,spec:pin.state?.version||'',line:jsonKeyLine(text,loc)})
  }
  return out
}
function vcpkgJson(text,idx){
  const j=JSON.parse(text),out=[]
  const deps=[...(j.dependencies||[]),...(j.overrides||[])]
  for(const d of deps){
    const name=typeof d==='string'?d:d.name
    if(!idx.byKey.has('vcpkg:'+norm('vcpkg',name)))continue
    const spec=typeof d==='string'?'':d.version?d.version:d['version>=']?'>='+d['version>=']:''
    out.push({ecosystem:'vcpkg',name,spec,line:jsonKeyLine(text,name)})
  }
  return out
}
function conan(text,idx){
  const out=[]
  for(const p of idx.list('conan'))
    for(const m of text.matchAll(new RegExp('(?:^|["\'\\s])'+esc(p.name)+'/(\\[?[\\w.+<>=, -]*?\\]?)(?=["\'@\\s#]|$)','gim'))){
      const spec=m[1].startsWith('[')?m[1].slice(1,-1):m[1]
      out.push({ecosystem:'conan',name:p.name,spec,line:lineOf(text,m.index)})
    }
  return out
}

function parseFile(file,text,idx){
  const b=basename(file).toLowerCase()
  const py=idx.list('pypi').map(p=>({name:p.name,re:esc(p.name).replace(/\\?[-_.]/g,'[-_.]')}))
  const deps=[]
  if(/^(requirements|constraints|dev-requirements|test-requirements)[\w.-]*\.(txt|in)$/.test(b)||(/requirements/.test(file)&&/\.(txt|in)$/.test(b)))deps.push(...pyRequirementLines(text,py))
  else if(b==='pyproject.toml')deps.push(...pyQuoted(text,py),...tomlDependencyKeys(text,py,/dependencies/i))
  else if(b==='setup.py')deps.push(...pyQuoted(text,py))
  else if(b==='setup.cfg')deps.push(...pyRequirementLines(text,py))
  else if(b==='pipfile')deps.push(...tomlDependencyKeys(text,py,/^(packages|dev-packages)$/))
  else if(b==='pipfile.lock')deps.push(...pipfileLock(text,py))
  else if(b==='poetry.lock'||b==='uv.lock'||b==='pdm.lock')deps.push(...tomlLockPackages(text,'pypi',py))
  else if(/^environment[\w.-]*\.ya?ml$/.test(b))deps.push(...condaEnv(text,py))
  else if(b==='package.json')deps.push(...packageJson(text,idx))
  else if(b==='package-lock.json'||b==='npm-shrinkwrap.json')deps.push(...packageLock(text,idx))
  else if(b==='yarn.lock')deps.push(...yarnLock(text,idx))
  else if(b==='pnpm-lock.yaml')deps.push(...pnpmLock(text,idx))
  else if(b==='pom.xml')deps.push(...pom(text,idx))
  else if(b==='build.gradle'||b==='build.gradle.kts'||b==='libs.versions.toml')deps.push(...gradle(text,idx))
  else if(b==='go.mod')deps.push(...goMod(text,idx))
  else if(b==='composer.json')deps.push(...composerJson(text,idx))
  else if(b==='composer.lock')deps.push(...composerLock(text,idx))
  else if(b==='package.swift')deps.push(...swiftPackage(text,idx))
  else if(b==='package.resolved')deps.push(...swiftResolved(text,idx))
  else if(b==='vcpkg.json')deps.push(...vcpkgJson(text,idx))
  else if(b==='conanfile.txt'||b==='conanfile.py')deps.push(...conan(text,idx))
  return deps.map(d=>({...d,file}))
}

function* walk(dir,depth=0){
  if(depth>8)return
  let entries
  try{entries=readdirSync(dir,{withFileTypes:true})}catch{return}
  for(const e of entries){
    if(e.isDirectory()){if(!SKIP_DIRS.has(e.name)&&!e.name.startsWith('.'))yield* walk(join(dir,e.name),depth+1)}
    else if(e.isFile())yield join(dir,e.name)
  }
}

// ---------- verdicts ----------
// affected: the version in use is older than the fix. unfixed: no fix upstream yet. unreleased: fixed on the main branch, not released.
// check: the requirement allows versions older than the fix. unknown: fixed upstream, first fixed version not determined.
export function verdict(record,pkg,dep){
  const b=bounds(dep.spec)
  if(UNFIXED.has(record.status))return {kind:'unfixed'}
  if(!FIXED.has(record.status))return {kind:'reported'}
  const fx=record.fixed_in?.version
  if(pkg.versions===false||!fx){
    if(record.fixed_in?.basis==='merged, not in a release yet')return {kind:'unreleased'}
    return {kind:'unknown'}
  }
  if(b.exact){const c=compareVersions(b.exact,fx);if(c!==null)return c<0?{kind:'affected',version:b.exact,fixed:fx}:{kind:'ok',version:b.exact,fixed:fx}}
  if(b.min){const c=compareVersions(b.min,fx);if(c!==null&&c>=0)return {kind:'ok',fixed:fx}}
  return {kind:'check',fixed:fx}
}

export function scan(folder){
  const idx=buildIndex()
  const deps=[]
  for(const file of walk(folder)){
    const b=basename(file).toLowerCase()
    if(!/(requirements|constraints)[\w.-]*\.(txt|in)$|^(pyproject\.toml|setup\.py|setup\.cfg|pipfile|pipfile\.lock|poetry\.lock|uv\.lock|pdm\.lock|package\.json|package-lock\.json|npm-shrinkwrap\.json|yarn\.lock|pnpm-lock\.yaml|pom\.xml|build\.gradle|build\.gradle\.kts|libs\.versions\.toml|go\.mod|composer\.json|composer\.lock|package\.swift|package\.resolved|vcpkg\.json|conanfile\.txt|conanfile\.py)$|^environment[\w.-]*\.ya?ml$/.test(b))continue
    let text
    try{text=readFileSync(file,'utf8')}catch{continue}
    if(text.length>20_000_000)continue
    try{deps.push(...parseFile(relative(folder,file)||basename(file),text,idx))}catch{/* unreadable manifest: skip */}
  }
  // One finding per package and file; lock files with exact versions take precedence over loose requirements.
  const seen=new Set(),findings=[]
  const exactPkgs=new Set(deps.filter(d=>bounds(d.spec).exact).map(d=>d.ecosystem+':'+norm(d.ecosystem,d.name)))
  for(const d of deps){
    const key=d.ecosystem+':'+norm(d.ecosystem,d.name)
    if(exactPkgs.has(key)&&!bounds(d.spec).exact)continue
    const id=key+'|'+d.file+'|'+d.spec
    if(seen.has(id))continue
    seen.add(id)
    const pkg=idx.byKey.get(key)
    const items=[]
    for(const project of pkg.projects)for(const r of idx.recordsByProject.get(project)||[]){
      const v=verdict(r,pkg,d)
      if(v.kind!=='ok')items.push({record:r,...v})
    }
    if(items.length)findings.push({dependency:d,package:pkg.name,ecosystem:pkg.ecosystem,items})
  }
  return {records:RECORDS.length,dependencies:deps.length,findings}
}

// ---------- output ----------
const WARN=new Set(['affected','unfixed','unreleased'])
const LABEL={affected:'your version is older than the fix',unfixed:'not fixed upstream yet',unreleased:'fixed on the main branch, not released yet',check:'your requirement allows versions older than the fix',unknown:'fixed upstream; first fixed version not determined',reported:'reported, no confirmed fix'}
const link=r=>r.links?.pr||r.links?.issue||r.links?.article||''
const cell=s=>String(s??'').replace(/\|/g,'\\|').replace(/\n/g,' ')
function counts(items){const c={};for(const i of items)c[i.kind]=(c[i.kind]||0)+1;return c}
function sentence(f){
  const c=counts(f.items),parts=[]
  for(const k of ['affected','unfixed','unreleased','check','unknown','reported'])if(c[k])parts.push(`${c[k]} ${LABEL[k]}`)
  const v=bounds(f.dependency.spec).exact
  return `${f.package}${v?' '+v:''}: ${f.items.length} known calculation error${f.items.length>1?'s':''} (${parts.join('; ')}).`
}
function maxFixed(items){return items.map(i=>i.fixed).filter(Boolean).sort((a,b)=>compareVersions(a,b)).pop()}

function summary(res){
  const L=[`## Known calculation errors in dependencies`,'']
  if(!res.findings.length){L.push(`No dependency matched the ${res.records} known calculation errors in the GERO list.`);return L.join('\n')}
  for(const f of res.findings){
    const fx=maxFixed(f.items.filter(i=>i.kind==='affected'||i.kind==='check'))
    L.push(`### ${f.package} — \`${f.dependency.file}\` line ${f.dependency.line}`,'',sentence(f)+(fx?` Version ${fx} or later has every released fix listed here.`:''),'')
    const rows=f.items.sort((a,b)=>Number(WARN.has(b.kind))-Number(WARN.has(a.kind)))
    const table=['| Error | Verdict | Fixed in | Link |','|---|---|---|---|',...rows.map(i=>`| ${cell(i.record.title)} | ${cell(LABEL[i.kind])} | ${cell(i.fixed||i.record.fixed_in?.version||'')} | ${link(i.record)} |`)]
    if(rows.length>15)L.push('<details><summary>Show all '+rows.length+'</summary>','',...table,'','</details>','')
    else L.push(...table,'')
  }
  L.push(`Data: GERO known calculation errors (${res.records} records, CC BY 4.0). Each record has a public pull request, issue or write-up; the full record, with the wrong and correct values, is \`get_known_error\` at https://www.gero.uz/api/mcp.`)
  return L.join('\n')
}
const ghEsc=s=>String(s).replace(/%/g,'%25').replace(/\r/g,'%0D').replace(/\n/g,'%0A')
const ghProp=s=>ghEsc(s).replace(/:/g,'%3A').replace(/,/g,'%2C')

function main(){
  const args=process.argv.slice(2)
  const gh=process.env.GITHUB_ACTIONS==='true'
  const folder=(gh?process.env.INPUT_PATH:args.find(a=>!a.startsWith('--')))||'.'
  const failOn=(gh?process.env['INPUT_FAIL-ON']:args.find(a=>a.startsWith('--fail-on='))?.split('=')[1])||'none'
  const res=scan(folder)
  const warned=res.findings.filter(f=>f.items.some(i=>WARN.has(i.kind)))
  if(args.includes('--json')){console.log(JSON.stringify(res,null,1))}
  else if(gh){
    for(const f of res.findings){
      const level=f.items.some(i=>WARN.has(i.kind))?'warning':'notice'
      const file=join(folder,f.dependency.file).replace(/^\.\//,'')
      console.log(`::${level} file=${ghProp(file)},line=${f.dependency.line},title=${ghProp('Known calculation errors: '+f.package)}::${ghEsc(sentence(f)+' Details in the job summary.')}`)
    }
    if(process.env.GITHUB_STEP_SUMMARY)appendFileSync(process.env.GITHUB_STEP_SUMMARY,summary(res)+'\n')
    if(process.env.GITHUB_OUTPUT)appendFileSync(process.env.GITHUB_OUTPUT,`findings=${res.findings.length}\nwarnings=${warned.length}\n`)
    console.log(`Checked ${res.dependencies} dependency entries against ${res.records} known calculation errors: ${res.findings.length} package(s) matched, ${warned.length} need attention.`)
  }else{
    console.log(summary(res).replace(/<\/?details>|<summary>[^<]*<\/summary>/g,''))
  }
  if(failOn==='affected'&&warned.length)process.exitCode=1
}
if(process.argv[1]&&fileURLToPath(import.meta.url)===process.argv[1])main()
