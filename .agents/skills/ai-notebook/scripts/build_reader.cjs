// Build the local reading copy. No network is needed, including when opened via file://.
const fs = require('node:fs'), path = require('node:path')
const {marked} = require('marked')
const root = path.resolve(__dirname, '../../../..')
const files = {
  profile: 'PROFILE.md', pixel:'journal/2026-12-tavern.md', valley:'journal/2026-12-3d.md',
  origin:'journal/2026-12-notebook.md', skills:'skills/README.md', compare:'methods/compare-examples.md',
  projects:'projects/README.md', game:'skills/game-dev-loop/SKILL.md',
  archive:'.agents/skills/ai-notebook/SKILL.md', guide:'projects/3d/outputs/Cloudfall/README.md',
  tests:'projects/3d/outputs/Cloudfall/PROGRESS.md', history:'projects/3d/outputs/AI游戏开发实验复盘.md',
  workflow:'skills/game-dev-loop/references/workflow.md', lessons:'projects/3d/outputs/DevLoop/使用指南.md',
  maintain:'MAINTENANCE.md', quick:'AI.md'
}
const extras = ['journal','methods'].flatMap(d=>fs.readdirSync(path.join(root,d)).filter(n=>n.endsWith('.md')).map(n=>d+'/'+n))
for (const file of extras) if (!Object.values(files).includes(file)) files['note-'+Buffer.from(file).toString('hex')]=file
const pages = new Map(Object.entries(files).map(([k,v])=>[v,k]))
pages.set('README.md','home')
const esc = s=>s.replaceAll('&','&amp;').replaceAll('<','&lt;').replaceAll('>','&gt;').replaceAll('"','&quot;')
function target(file,url) {
  if (/^https?:\/\//.test(url)) return url
  if (/^([a-z]+:|[\\/])/i.test(url)) throw Error('Unexpected URL: '+url)
  const [local,fragment]=url.split('#')
  const rel=path.posix.normalize(path.posix.join(path.posix.dirname(file),decodeURIComponent(local)))
  if(rel==='..'||rel.startsWith('../')||!fs.existsSync(path.join(root,rel))) throw Error(file+' => '+rel)
  if (pages.has(rel)) return '#'+pages.get(rel)
  if (rel==='打开笔记.html') return '#home'
  return rel+(fragment?'#'+fragment:'')
}
const content = []
const renderer = new marked.Renderer()
renderer.html=({text})=>esc(text)
for (const [id,file] of Object.entries(files)) {
  const md = fs.readFileSync(path.join(root,file),'utf8').replace(/^\uFEFF/,'').replace(/^---\r?\n[\s\S]*?\r?\n---\r?\n/,'')
  const title=md.match(/^# (.+)$/m)?.[1]?.trim()||path.basename(file)
  const body=marked.parse(md,{renderer,gfm:true})
    .replace(/ (href|src)="([^"]+)"/g,(_,attr,url)=>' '+attr+'="'+esc(target(file,url.replaceAll('&amp;','&')))+'"')
    .replaceAll('<table>','<div class="tableWrap"><table>').replaceAll('</table>','</table></div>')
    .replaceAll('<img ','<img loading="eager" decoding="async" ')
  content.push('<template data-page="'+id+'" data-title="'+esc(title)+'" data-file="'+esc(file)+'">'+body+'</template>')
}
const html=fs.readFileSync(path.join(__dirname,'../assets/reader.html'),'utf8').replace('<!--PAGES-->',()=>content.join('\n'))
const out=path.join(root,'打开笔记.html')
if (process.argv.includes('--check')) {
  if (fs.readFileSync(out,'utf8').replaceAll('\r\n','\n')!==html.replaceAll('\r\n','\n')) throw Error('Reader needs rebuilding')
} else fs.writeFileSync(out,html)
console.log('Pages:', content.length)
