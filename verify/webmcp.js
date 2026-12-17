// Browser-side discovery is progressive. The page and native MCP work without it.
const context=document.modelContext ?? navigator.modelContext
if(context?.registerTool) install().catch(()=>console.warn('GERO browser tools unavailable'))
async function install(){
  const spec=await fetch('/verify/openapi.json').then(r=>r.json())
  const entries=spec.paths['/api/verify'].post.requestBody.content['application/json'].schema.oneOf
  for(const entry of entries){
    const name=entry.properties.name.const
    await context.registerTool({
      name,
      description:entry.description+' Sends anonymous numbers and opaque IDs to GERO for one calculation. No private data or payment instructions.',
      inputSchema:entry.properties.arguments,
      annotations:{readOnlyHint:true},
      async execute(args){
        const response=await fetch('/api/verify',{method:'POST',
          headers:{'Content-Type':'application/json','X-Gero-Client':'webmcp'},
          body:JSON.stringify({name,arguments:args})})
        const value=await response.json()
        if(!response.ok)throw Error(value.error||'Calculation failed')
        return JSON.stringify(value)
      }
    })
  }
}
