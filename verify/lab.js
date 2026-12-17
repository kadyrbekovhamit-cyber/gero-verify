const el=id=>document.getElementById(id)
const tabs=[...document.querySelectorAll('.tabs button')]
const samples=await fetch('/verify/examples.json').then(r=>r.json())
const guides=['Use pre-tax unit prices and a fixed discount. Tax is in basis points (750 means 7.5%).','Input includes cached tokens. Use your agreed rates per million tokens, before taxes.','Use a unique ID per expected charge. Conflicting amounts are flagged separately.']
let active=0,revision=0
function clear(){
  revision++
  el('amount').textContent='—'
  el('caption').textContent='Ready to check'
  el('note').textContent='Run the check to see the result.'
  el('amount').parentElement.dataset.flag='no'
  el('output').textContent=''
  el('run').disabled=false
}
function select(i){
  active=i
  tabs.forEach((t,j)=>t.setAttribute('aria-pressed',String(i===j)))
  el('guide').textContent=guides[i]
  el('input').value=JSON.stringify(Object.values(samples)[i],null,2)
  clear()
}
const anchors=['#invoice','#usage','#duplicates']
function openExample(i){
  history.replaceState(null,'',anchors[i])
  select(i)
}
tabs.forEach((t,i)=>t.onclick=()=>openExample(i))
el('try-cache').onclick=e=>{
  e.preventDefault()
  openExample(1)
  el('input').scrollIntoView({block:'center'})
}
window.addEventListener('hashchange',()=>select(Math.max(0,anchors.indexOf(location.hash))))
el('input').oninput=clear
el('reset').onclick=()=>select(active)
el('run').onclick=async()=>{
  clear()
  const seq=revision
  el('run').disabled=true
  el('caption').textContent='Checking…'
  try{
    const body={name:Object.keys(samples)[active],arguments:JSON.parse(el('input').value)}
    const r=await fetch('/api/verify',{method:'POST',headers:{'Content-Type':'application/json','X-Gero-Mode':'demo'},body:JSON.stringify(body)})
    const v=await r.json()
    if(seq!==revision)return
    if(!r.ok)throw new Error(v.error||'Request failed')
    const dup=active===2
    const flagged=!['match','clear'].includes(v.status)
    el('amount').parentElement.dataset.flag=flagged?'yes':'no'
    el('caption').textContent=dup?'Possible excess, excluding conflicts':'Billed minus expected'
    el('amount').textContent=v.currency+' '+(dup?v.possible_excess_excluding_conflicts:v.billed_minus_expected)
    el('note').textContent=dup?(flagged?'Review the flagged rows below, numbered from 1.':'No repeated IDs in this batch.'):
      'Expected '+v.expected+' · Billed '+v.billed+' · '+(flagged?'Check the difference.':'Totals agree.')
    el('output').textContent=JSON.stringify(v,null,2)
    if(matchMedia('(max-width:700px)').matches)el('amount').parentElement.scrollIntoView({block:'nearest'})
  }catch(e){
    if(seq!==revision)return
    el('caption').textContent='Check failed'
    el('note').textContent=e instanceof SyntaxError?'Check your JSON and try again.':e.message
  }finally{if(seq===revision)el('run').disabled=false}
}
el('copy').onclick=async()=>{await navigator.clipboard.writeText('https://www.gero.uz/api/mcp');el('copy').textContent='Copied'}
select(Math.max(0,anchors.indexOf(location.hash)))
fetch('/api/verify-stats').then(r=>r.ok?r.json():null).then(v=>{
  if(v)el('stats').textContent=v.live+' API and MCP checks · '+v.demo+' web demos · UTC'
}).catch(()=>{})
