import test from 'node:test'
import assert from 'node:assert/strict'
import {readFileSync} from 'node:fs'
const j=p=>JSON.parse(readFileSync(new URL('../'+p,import.meta.url)))
const t=p=>readFileSync(new URL('../'+p,import.meta.url),'utf8')
const MCP='https://www.gero.uz/api/mcp'

test('plugin manifests share one version with server.json',()=>{
  const v=j('server.json').version
  for(const p of ['plugins/gero-verify/.claude-plugin/plugin.json','plugins/gero-verify/.codex-plugin/plugin.json','gemini-extension.json'])assert.equal(j(p).version,v,p)
})

test('every install path points at the live MCP endpoint',()=>{
  assert.equal(j('plugins/gero-verify/.mcp.json').mcpServers['gero-verify'].url,MCP)
  assert.equal(j('gemini-extension.json').mcpServers['gero-verify'].httpUrl,MCP)
  assert.equal(j('.claude-plugin/marketplace.json').plugins[0].source,'./plugins/gero-verify')
  assert.equal(j('.agents/plugins/marketplace.json').plugins[0].source.path,'./plugins/gero-verify')
})

test('skill copies stay identical',()=>{
  const s=t('skills/gero-verify/SKILL.md')
  assert.equal(t('plugins/gero-verify/skills/gero-verify/SKILL.md'),s)
  assert.equal(t('plugins/gero-verify/skills/gero-verify/agents/openai.yaml'),t('skills/gero-verify/agents/openai.yaml'))
  assert.equal(t('GEMINI.md'),s.replace(/^---\n[\s\S]*?\n---\n+/,''))
})
