// Offline, read-only retrieval. Only --detail or the maintenance check opens source notes.
const fs = require('node:fs')
const path = require('node:path')
const shelf = require('./book.cjs')
const root = path.resolve(__dirname, '..')
const read = file => fs.readFileSync(path.join(root, file), 'utf8').replace(/^\uFEFF/, '').replace(/\r\n/g, '\n').trim()
const norm = s => s.normalize('NFKC').toLowerCase().trim().replace(/\s+/gu, ' ')
function capped(text, max) {
  return [...text].length <= max ? text : [...text].slice(0, max-1).join('') + '…'
}
function catalog(data) {
  return data.split('\n').filter(s=>s.trim()&&!s.startsWith('#')).map((line,i)=>{
    const [names, note, source, extra] = line.split('\t')
    if (!names || !note || !source || extra !== undefined) throw Error('索引格式错误，第 '+(i+1)+' 行')
    const tags=names.split('|').map(norm)
    if(tags.some(t=>!t)) throw Error('空关键词，第 '+(i+1)+' 行')
    return {label:names.split('|')[0], tags, note, source}
  })
}
function match(query, rows) {
  const q=norm(query)
  const compact=q.replace(/\s+/g,'')
  const words=new Set(q.split(/[^a-z0-9-]+/))
  // Exact topics outrank aliases. Mixed Chinese/English terms may be separated by spaces.
  function rank(t) {
    if (q===t) return 10000
    if (/[\u3400-\u9fff]/.test(t) && compact.includes(t.replace(/\s+/g,''))) return 100+t.length
    if ((t.includes(' ') ? (' '+q+' ').includes(' '+t+' ') : words.has(t))) return 50+t.length
    return 0
  }
  return rows.map(row=>({...row,score:Math.max(...row.tags.map(rank))}))
    .filter(row=>row.score>0).sort((a,b)=>b.score-a.score)
}
function resolveSource(source) {
  const [file,title]=source.split('#')
  if (!/^(?:(?:skills|projects|journal|methods|\.agents\/skills)\/[^:\\]+|PROFILE\.md)$/.test(file) ||
      !file.endsWith('.md') || file.split('/').includes('..')) throw Error('仅支持本库笔记')
  const absolute=fs.realpathSync(path.join(root,file))
  const rel=path.relative(root,absolute)
  if (rel.startsWith('..') || path.isAbsolute(rel)) throw Error('资料超出笔记范围')
  return {file,title}
}
function excerpt(source) {
  const {file,title}=resolveSource(source)
  const text=read(file)
  if (!title) return text
  const lines=text.split('\n')
  const first=lines.findIndex(line=>/^#{1,6} /.test(line)&&line.replace(/^#+ /,'')===title)
  if(first<0) throw Error('章节不存在 '+source)
  const depth=lines[first].indexOf(' ')
  let end=first+1
  while (end<lines.length && !(/^#{1,6} /.test(lines[end])&&lines[end].indexOf(' ')<=depth)) end++
  return lines.slice(first,end).join('\n').trim()
}
const brief=row=>row.label+' · '+row.note+'  ['+row.source+']'
// Optional recall only: search an untagged literal in journal prose, never in project files.
function journalMatches(query) {
  const needle=norm(query).replace(/\s+/gu,'')
  if (needle.length<2 || needle.length>60 || !/[\p{L}\p{N}]/u.test(needle)) return []
  const results=[]
  for (const entry of fs.readdirSync(path.join(root,'journal'),{withFileTypes:true}).reverse()) {
    if (!entry.isFile() || !entry.name.endsWith('.md')) continue
    const rel='journal/'+entry.name
    const doc=read(resolveSource(rel).file)
    let heading='', inCode=false
    for (const line of doc.split('\n')) {
      if (/^\s*(?:`{3}|~{3})/.test(line)) {inCode=!inCode;continue}
      if (inCode) continue
      if (/^#{1,6} /.test(line)) heading=line.replace(/^#+ /,'')
      const words=line.replace(/\]\([^)]+\)/g,']')
      if (!norm(words).replace(/\s+/gu,'').includes(needle)) continue
      const source=rel+(heading?'#'+heading:'')
      if (!results.some(x=>x.source===source)) results.push({label:heading||entry.name,note:'匹配正文',source,score:1})
      if (results.length===2) return results
    }
  }
  return results
}
function check() {
  const intro=read('AI.md')
  if([...intro].length>180) throw Error('AI.md 超过 180 字符，请提炼')
  for (const kind of ['methods','history']) {
    const rows=catalog(read('ai/'+kind+'.tsv'))
    if (!rows.length) throw Error('缺少索引 '+kind)
    for (const item of rows) {
      if (match(item.label,rows).filter(x=>x.score===10000).length!==1) throw Error('主词不唯一 '+item.label)
      if ([...brief(item)].length>120) throw Error('摘要过长 '+item.label)
      if (!excerpt(item.source)) throw Error('缺少来源 '+item.source)
    }
  }
  shelf.validate(shelf.book(),shelf.skills(),excerpt)
  return 'OK'
}
function lookup(args) {
  if(args[0]==='--check') return check()
  const detail=args[0]==='--detail'
  if(args.length===0) return capped(read('AI.md'),180)
  if(['--overview','--topic','--chapter','--skills'].includes(args[0]))return shelf.summaries(args)
  if(!detail && args[0].startsWith('--')) throw Error('用法 node ai/lookup.cjs [--skills|--overview|--topic|--chapter|--detail] 主题词或编号')
  const query=args.slice(detail?1:0).join(' ').trim()
  if(!query) return '请指定主题，如“选图”或“雾汀”。'
  if(detail && /^[\d.．]+$/.test(query)) {
    if(!/[.．]/.test(query))return shelf.summaries(['--chapter',query])
    const s=shelf.findSection(query)
    return s?'历史资料，仅供回顾。'+s.id+' · '+s.source+'\n\n'+excerpt(s.source):'没有该节号。请用 --chapter 查看章内目录。'
  }
  const rows=catalog(read(detail?'ai/history.tsv':'ai/methods.tsv'))
  let hits=match(query,rows)
  if(detail && !hits.length) hits=journalMatches(query)
  if(!hits.length) return detail?'没有匹配的历史主题。请换用项目名或事件关键词。':'没有匹配的通用方法。以当前任务为准。'
  // Don't mix weaker signals with the best result. For ties, show choices, not two chapters.
  const top=hits.filter(r=>r.score===hits[0].score)
  if(detail && top.length===1) {
    const row=top[0]
    return '历史资料，仅供回顾。来源 '+row.source+'\n\n'+excerpt(row.source)
  }
  return (detail?'有多个主题，请指定其中一个。\n':'')+
    top.slice(0,2).map(r=>capped(brief(r),120)).join('\n')
}
module.exports={catalog,match,excerpt,lookup,check}
if(require.main===module){
  try { console.log(lookup(process.argv.slice(2))) }
  catch(e) {console.error(e.message);process.exitCode=1}
}
