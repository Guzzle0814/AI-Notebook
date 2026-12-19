// Build local reading copies. The reader runs from file:// without a server.
const fs = require('node:fs'), path = require('node:path')
const {marked} = require('marked')
const root = path.resolve(__dirname, '../../../..')
const shelf = require(path.join(root,'ai/book.cjs'))
const b = shelf.book(), skills=shelf.skills()
require(path.join(root,'ai/lookup.cjs')).check()
function emit(file,body){
  const out=path.join(root,file)
  if (process.argv.includes('--check')) {
    if (fs.readFileSync(out,'utf8').replaceAll('\r\n','\n')!==body.replaceAll('\r\n','\n')) throw Error(file+' needs rebuilding')
  } else if(!fs.existsSync(out)||fs.readFileSync(out,'utf8')!==body)fs.writeFileSync(out,body)
}
for(const [name,body] of Object.entries(shelf.indexFiles(b,skills)))emit(name,body)
const files = {
  profile:'PROFILE.md', book:'book/SUMMARY.md', pixel:'journal/2026-12-tavern.md', lab:'journal/2026-12-pixel-lab.md', valley:'journal/2026-12-3d.md',
  team:'journal/2026-12-collaboration.md', origin:'journal/2026-12-notebook.md', skills:'skills/README.md', compare:'methods/compare-examples.md',
  projects:'projects/README.md', plates:'projects/pixel-lab.md', design:'projects/early/Design.md', game:'skills/game-dev-loop/SKILL.md',
  archive:'.agents/skills/ai-notebook/SKILL.md', guide:'projects/3d/outputs/Cloudfall/README.md',
  tests:'projects/3d/outputs/Cloudfall/PROGRESS.md', history:'projects/3d/outputs/AI游戏开发实验复盘.md',
  workflow:'skills/game-dev-loop/references/workflow.md', lessons:'projects/3d/outputs/DevLoop/使用指南.md',
  verify:'methods/verify-results.md', maintain:'MAINTENANCE.md', quick:'AI.md'
}
for(const s of skills)if(!Object.values(files).includes(s.source))files[s.id]=s.source
const extras = ['journal','methods'].flatMap(d=>fs.readdirSync(path.join(root,d)).filter(n=>n.endsWith('.md')).map(n=>d+'/'+n))
for(const file of extras) if(!Object.values(files).includes(file)) files['note-'+Buffer.from(file).toString('hex')]=file
const pages = new Map(Object.entries(files).map(([k,v])=>[v,k]))
pages.set('README.md','home')
const esc = s=>s.replaceAll('&','&amp;').replaceAll('<','&lt;').replaceAll('>','&gt;').replaceAll('"','&quot;')
const norm = s=>s.replace(/[\s-]/g,'').toLowerCase()
const sec=shelf.sections(b)
function target(file,url) {
  if (/^https?:\/\//.test(url)) return url
  if (/^([a-z]+:|[\\/])/i.test(url)) throw Error('Unexpected URL: '+url)
  const [local,fragment]=url.split('#')
  const rel=local?path.posix.normalize(path.posix.join(path.posix.dirname(file),decodeURIComponent(local))):file
  if(rel==='..'||rel.startsWith('../')||!fs.existsSync(path.join(root,rel))) throw Error(file+' => '+rel)
  if (pages.has(rel)) {
    if(fragment && rel.startsWith('journal/')){
      const s=sec.find(s=>s.source.split('#')[0]===rel&&norm(s.heading)===norm(decodeURIComponent(fragment)))
      if(!s)throw Error(file+' => unknown section '+url)
      return '#'+pages.get(rel)+'/'+s.id
    }
    return '#'+pages.get(rel)
  }
  if (rel==='打开笔记.html') return '#home'
  return rel+(fragment?'#'+fragment:'')
}
function chapterIndex(){
  const tags=Object.keys(b.topics)
  const buttons=['全部',...tags].map((t,i)=>'<a data-filter="'+i+'" href="#book'+(i?'/'+i:'')+'">'+esc(t)+'</a>').join('')
  let out='<div class="eyebrow">共同经历　 /　'+b.chapters.length+' 章　'+sec.length+' 节</div><h1>从哪里翻起</h1><p class="lead">'+esc(b.summary)+'</p><div class="topics" aria-label="按主题查看">'+buttons+'</div><p id="count" aria-live="polite"></p>'
  for(const c of b.chapters){
    const slug=pages.get(c.source)
    out+='<section class="chapter"><div class="chHead"><img width="152" height="99" src="'+esc(c.cover)+'" alt="第 '+c.id+' 章代表画面"><div><small>第 '+c.id+' 章　·　'+esc(c.date)+'</small><h2><a href="#'+slug+'">'+esc(c.title)+'</a></h2><p>'+esc(c.summary)+'</p></div></div><details><summary>查看本章 '+c.sections.length+' 节</summary>'
    for(const s of c.sections){
      const attrs=s.topics.map(t=>tags.indexOf(t)+1).join(' ')
      out+='<a class="sub" data-tags="'+attrs+'" href="#'+slug+'/'+s.id+'"><span>'+s.id+'</span><div><strong>'+esc(s.heading)+'</strong><small>'+esc(s.note)+'</small></div></a>'
    }
    out+='</details></section>'
  }
  return out
}
const content = []
const renderer = new marked.Renderer()
renderer.html=({text})=>esc(text)
for (const [id,file] of Object.entries(files)) {
  const md=fs.readFileSync(path.join(root,file),'utf8').replace(/^\uFEFF/,'').replace(/^---\r?\n[\s\S]*?\r?\n---\r?\n/,'')
  const title=md.match(/^# (.+)$/m)?.[1]?.trim()||path.basename(file)
  const ch=b.chapters.find(ch=>ch.source===file)
  let body=id==='book'?chapterIndex():marked.parse(md,{renderer,gfm:true})
    .replace(/ (href|src)="([^"]+)"/g,(_,attr,url)=>' '+attr+'="'+esc(target(file,url.replaceAll('&amp;','&')))+'"')
    .replaceAll('<table>','<div class="tableWrap"><table>').replaceAll('</table>','</table></div>')
    .replaceAll('<img ','<img loading="eager" decoding="async" ')
  if(ch){
    const index=b.chapters.indexOf(ch)
    const next=b.chapters[index+1]
    body='<div class="trail"><a href="#book">共同经历</a>　/　第 '+ch.id+' 章</div>'+body.replace(/<h([23])>(.*?)<\/h\1>/g,(whole,n,value)=>{
      const entry=ch.sections.find(s=>s.heading===value)
      return !entry?whole:'<h'+n+' data-section="'+entry.id+'"><a href="#'+id+'/'+entry.id+'" class="sectionId" aria-label="定位到第 '+entry.id+' 节">'+entry.id+'</a>'+value+'</h'+n+'>'
    })
    for(const s of ch.sections)if(!body.includes('data-section="'+s.id+'"'))throw Error('Missing chapter link '+s.id)
    body+='<div class="next"><a href="#book">← 章节目录</a>'+(next?'<a href="#'+pages.get(next.source)+'">下一章　'+esc(next.title)+' →</a>':'<a href="#skills">下一步　看工作方法 →</a>')+'</div>'
  }
  const skill=skills.find(s=>s.source===file)
  if(skill){
    const s=sec.find(s=>s.id===skill.evidence)
    const route=pages.get(s.source.split('#')[0])+'/'+s.id
    body='<div class="trail"><a href="#skills">'+skill.level+'工作流</a>　/　'+skill.status+'　·　<a href="#'+route+'">回看 '+s.id+'</a></div>'+body
  }
  content.push('<template data-page="'+id+'" data-title="'+esc(title)+'" data-file="'+esc(file)+'">'+body+'</template>')
}
const html=fs.readFileSync(path.join(__dirname,'../assets/reader.html'),'utf8').replace('<!--PAGES-->',()=>content.join('\n'))
emit('打开笔记.html',html)
console.log('Pages:',content.length,'Chapters:',b.chapters.length,'Sections:',sec.length)
