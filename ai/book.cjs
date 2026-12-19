// Catalogs hold only abstracts. No prose, HTML or project file is opened on import.
'use strict'
const path=require('node:path'), fs=require('node:fs')
const root=path.resolve(__dirname,'..')
const load=name=>JSON.parse(fs.readFileSync(path.join(root,name),'utf8').replace(/^\uFEFF/,''))
const book=()=>load('book/catalog.json')
const skills=()=>load('skills/catalog.json')
const levels=['通用','领域','具体']
const stages=['研究中','实验中','已验证','稳定','已淘汰']
const clean=s=>String(s).normalize('NFKC').toLowerCase().replace(/[\s-]/gu,'')
const len=s=>[...s].length
const sections=b=>b.chapters.flatMap(c=>c.sections.map(s=>({...s,chapter:c.id,source:c.source+'#'+s.heading})))
function key(s){
  const m=/^(\d{1,6})(?:[.．](\d{1,6}))?$/.exec(s.trim())
  return m?m.slice(1).filter(Boolean).map(k=>String(Number(k)).padStart(2,'0')).join('.'):''
}
function pick(query,items) {
  const q=clean(query)
  if(!q) return items
  const ranked=items.map(item=>{
    const score=Math.max(0,...item.tags.map(clean).filter(Boolean).map(t=>t===q?10000:
      q.includes(t)&&(/[\u3400-\u9fff]/.test(t)||t.length>=3||q.startsWith(t))?t.length:0))
    return {item,score}
  })
  const high=ranked.reduce((acc,r)=>Math.max(acc,r.score),0)
  return ranked.filter(x=>x.score&&x.score===high).map(x=>x.item)
}
function page(lines,i,flag,max=10) {
  const start=(i-1)*max
  if(start>=lines.length)return '本页没有条目。'
  const result=lines.slice(start,start+max)
  if(start+max<lines.length)result.push('还有 '+(lines.length-start-max)+' 条，继续用 '+flag+' --page '+(i+1))
  return result.join('\n')
}
function argsPage(args){
  const where=args.indexOf('--page')
  if (where<0) return {i:1,query:args.join(' ').trim()}
  if(where!==args.length-2 || !/^[1-9]\d{0,5}$/.test(args[where+1]))throw Error('页码应为正整数，放在最后')
  return {i:Number(args[where+1]),query:args.slice(0,where).join(' ').trim()}
}
function summaries(args) {
  const [flag,...rest]=args
  const {i,query}=argsPage(rest)
  if(flag==='--skills'){
    const rows=skills().map(s=>({...s,tags:[s.id,s.title,s.level,s.status,...s.tags]}))
    const hits=pick(query,rows)
    if(!hits.length)return '没有匹配的技能。'
    return page(hits.map(s=>s.level+' · '+s.status+' · '+s.title+(s.source.endsWith('/SKILL.md')?'':'（仅笔记）')+'　'+s.note+'  ['+s.source+']'),i,flag+(query?' '+query:''),8)
  }
  const b=book()
  if(flag==='--overview') {
    if(query) throw Error('总览无需关键词。按主题请用 --topic 词')
    const rows=b.chapters.slice().reverse().map(c=>c.id+' '+c.title+' · '+c.summary)
    return b.summary+'\n\n'+page(rows,i,flag,8)+'\n\n按主题用 --topic，按章用 --chapter 02。'
  }
  const line=s=>s.id+' '+s.heading+' · '+s.note
  if(flag==='--chapter') {
    const c=b.chapters.find(ch=>ch.id===key(query))
    if(!c)return '没有这个章号。先用 --overview 看总览。'
    return c.id+' '+c.title+'　'+c.date+'\n'+c.summary+'\n\n'+page(c.sections.map(line),i,flag+' '+c.id)+'\n按需用 --detail 节号读一节。'
  }
  if(flag==='--topic') {
    const rows=Object.entries(b.topics).map(([label,a])=>({label,tags:[label,...a]}))
    if(!query)return page(rows.map(x=>x.label),i,flag,20)
    const labels=pick(query,rows).map(t=>t.label)
    if(!labels.length)return '没有该主题。用 --topic 查看主题，或用 --detail 加明确的历史关键词。'
    const hits=sections(b).filter(s=>labels.some(k=>s.topics.includes(k)))
    return labels.join('、')+' · '+hits.length+' 节\n'+page(hits.map(line),i,flag+' '+labels[0])+'\n按需用 --detail 节号读一节。'
  }
  throw Error('未知查询方式')
}
function findSection(id) {
  return sections(book()).find(s=>s.id===key(id))
}
function validate(b,list,excerpt,exists=file=>fs.existsSync(path.join(root,file))){
  const ids=new Set(), sources=new Set(), topics=new Set(Object.keys(b.topics))
  const assert=(ok,why)=>{if(!ok)throw Error('索引检查未通过 · '+why)}
  const short=(s,max)=>typeof s==='string'&&s.trim()!==''&&!/[\r\n]/.test(s)&&len(s)<=max
  assert(short(b.summary,180)&&b.chapters.length>0,'全书导读')
  const alias=new Set()
  for(const [name,tags] of Object.entries(b.topics)){
    for(const t of [name,...tags]){
      assert(short(t,35)&&!alias.has(clean(t)),'主题别名 '+t)
      alias.add(clean(t))
    }
  }
  for(const c of b.chapters){
    assert(key(c.id)===c.id&&!c.id.includes('.')&&Number(c.id)>0&&!ids.has(c.id),'章号 '+c.id)
    ids.add(c.id)
    assert(short(c.title,42)&&short(c.summary,100)&&short(c.date,32)&&c.sections.length>0,'章摘 '+c.id)
    assert(/^journal\/[a-z0-9-]+\.md$/.test(c.source)&&exists(c.source),'正文 '+c.source)
    assert(/^projects\/[\w./-]+\.(png|jpg|webp)$/.test(c.cover)&&!c.cover.includes('..')&&exists(c.cover),'封面 '+c.cover)
    for(const s of c.sections){
      assert(key(s.id)===s.id&&s.id.startsWith(c.id+'.')&&Number(s.id.split('.')[1])>0&&!ids.has(s.id),'节号 '+s.id)
      ids.add(s.id)
      assert(short(s.heading,56)&&!s.heading.includes('#')&&short(s.note,85),'小节 '+s.id)
      assert(s.topics.length&&new Set(s.topics).size===s.topics.length&&s.topics.every(t=>topics.has(t)),'主题 '+s.id)
      const source=c.source+'#'+s.heading
      assert(!sources.has(source)&&excerpt(source).split('\n').length>1,'来源 '+source)
      sources.add(source)
    }
  }
  for(const t of topics)assert(sections(b).some(s=>s.topics.includes(t)),'无内容的主题 '+t)
  const names=new Set()
  for(const r of list){
    assert(!names.has(r.id)&&/^[a-z0-9-]+$/.test(r.id),'工作流编号 '+r.id)
    names.add(r.id)
    assert(levels.includes(r.level)&&stages.includes(r.status)&&r.tags.length&&r.tags.every(t=>short(t,30)),'状态或标签 '+r.id)
    assert(short(r.note,64)&&short(r.limit,80)&&short(r.title,32),'工作流摘要 '+r.id)
    assert(r.evidence.includes('.')&&ids.has(r.evidence),'工作流依据 '+r.evidence)
    assert(excerpt(r.source).length>0,'工作流文件 '+r.source)
    if(r.source.endsWith('/SKILL.md')){
      assert(r.source.endsWith('/'+r.id+'/SKILL.md')&&excerpt(r.source).split('\n').includes('name: '+r.id),'技能名称 '+r.id)
      assert(!['研究中','已淘汰'].includes(r.status),'候选或淘汰方法应移出技能入口 '+r.id)
    }
  }
  return true
}

// The two small indexes remain readable without Node or the HTML viewer.
function indexFiles(b,list) {
  const ss=sections(b)
  const out=['# 共同经历 · 章节与主题','',b.summary,'','## 从一次经历读起','']
  for(const c of b.chapters){
    out.push('### ['+c.id+'　'+c.title+'](../'+c.source+')','','**'+c.date+'**　'+c.summary,'')
    for(const s of c.sections)out.push('- ['+s.id+'　'+s.heading+'](../'+c.source+'#'+s.heading.replaceAll(' ','-').toLowerCase()+')　'+s.note)
    out.push('')
  }
  out.push('## 按主题找节号','','| 主题 | 相关小节 |','| --- | --- |')
  for(const t of Object.keys(b.topics))out.push('| '+t+' | '+ss.filter(s=>s.topics.includes(t)).map(s=>s.id).join(' · ')+' |')
  out.push('','[我的使用习惯](../PROFILE.md) · [工作方法](../skills/README.md) · [工程档案](../projects/README.md) · [首页](../README.md)','')
  const guide=['# 给 AI 复用的工作方法','','先看要解决什么问题，再挑一份合适的工作流。点击名称看做法，点节号看它从哪件事来。','']
  for(const level of levels){
    guide.push('## '+({通用:'通用 · 怎样研究和交付',领域:'领域 · 在什么任务里用',具体:'具体 · 怎样完成一步'})[level],'')
    for(const row of list.filter(s=>s.level===level)){
      const section=ss.find(s=>s.id===row.evidence)
      const label=row.source.startsWith('methods/')?'方法笔记':'`$'+row.id+'`'
      guide.push('**['+row.title+'](../'+row.source+')**　'+row.status+' · '+label,'',
        row.note+row.limit+' [回看 '+section.id+'](../'+section.source.replaceAll(' ','-').replace(/#.*$/,s=>s.toLowerCase())+')','')
    }
  }
  guide.push('## 读懂这里的标记','',
     '研究中只留方案。实验中已有做法，还需复测。已验证只对写明的范围有效。多次独立使用、结果可靠后再标稳定。失效的方法标已淘汰并退出使用入口。','',
     '库内技能放在 .agents/skills 里，每个入口叫 SKILL.md。其他项目可按需读取。游戏技能只有[存档](game-dev-loop/SKILL.md)，本机另有正在使用的版本。复制笔记不会自动安装技能。','',
     '[游戏流程](game-dev-loop/references/workflow.md) · [工作脚本](game-dev-loop/scripts/flow.mjs) · [原始技能包](../projects/3d/outputs/DevLoop/game-dev-loop.zip) · [选样方法](../methods/compare-examples.md) · [验收方法](../methods/verify-results.md) · [章节目录](../book/SUMMARY.md)','')
  return {'book/SUMMARY.md':out.join('\n'),'skills/README.md':guide.join('\n')}
}
module.exports={book,skills,sections,summaries,findSection,key,pick,validate,indexFiles}
