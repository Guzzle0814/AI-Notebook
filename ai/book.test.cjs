const test=require('node:test')
const assert=require('node:assert/strict')
const path=require('node:path'), fs=require('node:fs')
const {lookup,excerpt}=require('./lookup.cjs')
const {book,skills,sections,validate,summaries,indexFiles}=require('./book.cjs')
const root=path.join(__dirname,'..')
function inspect(args){
  const original=fs.readFileSync, seen=[]
  try{
    fs.readFileSync=function(name,...rest){
      seen.push(path.relative(root,name).replaceAll('\\','/'))
      return original.call(fs,name,...rest)
    }
    return {answer:lookup(args),seen}
  }finally{fs.readFileSync=original}
}
test('默认只读速记，普通像素查询只给方法',()=>{
  const fast=inspect([]), method=inspect(['像素美术'])
  assert.deepEqual(fast.seen,['AI.md'])
  assert.ok([...fast.answer].length<=180)
  assert.match(method.answer,/尺寸/)
  assert.doesNotMatch(method.answer,/客人|酒馆|灯笼|LoRA/)
  assert.deepEqual(method.seen,['ai/methods.tsv'])
})
test('主题跨章，按名称、别名或章节看摘要均不打开原文',()=>{
  for(const args of [['--overview'],['--topic'],['--topic','pixel art'],['--chapter','2'],['--detail','02']]){
    const a=inspect(args)
    assert.deepEqual(a.seen,['book/catalog.json'])
    assert.doesNotMatch(a.answer,/^##|^> /m)
  }
  const a=lookup(['--topic','像素美术'])
  assert.match(a,/01\.04.*02\.02.*04\.03/s)
  assert.doesNotMatch(a,/走进入口|八版|第八版|05\.05/)
  assert.equal(a,lookup(['--topic','pixel art']))
  assert.equal(lookup(['--chapter','02']),lookup(['--detail','2']))
  assert.match(lookup(['--topic','太空种草']),/没有该主题/)
})
test('从书中按节号只取对应文件的目标段落，所有节号可追溯',()=>{
  for(const s of sections(book())){
    const a=inspect(['--detail',s.id])
    assert.deepEqual(a.seen,['book/catalog.json',s.source.split('#')[0]])
    assert.equal(a.answer.split('\n\n').slice(1).join('\n\n'),excerpt(s.source))
  }
  const a=lookup(['--detail','1.4'])
  assert.match(a,/实机的这种游戏图/)
  assert.doesNotMatch(a,/两次微调|暂停开发|先让我挑图|晶果派/)
  assert.match(lookup(['--detail','99.99']),/没有该节号/)
})
test('工作流与历史隔离，研究设想不会被列为正式技能',()=>{
  const a=inspect(['--skills','像素美术'])
  assert.deepEqual(a.seen,['skills/catalog.json'])
  assert.match(a.answer,/视觉样本对照/)
  assert.match(a.answer,/研究中.*仅笔记/)
  assert.doesNotMatch(a.answer,/酒馆|雾汀|02\.01/)
  assert.match(lookup(['--skills','自主学习']),/research-and-verify/)
  assert.match(lookup(['--skills','领域']),/game-dev-loop[\s\S]*ai-notebook/)
})
test('失效节号、引用、未登记主题、过长摘要必须拒绝',()=>{
  for(const change of [
    b=>b.chapters[0].sections[0].id='02.01',
    b=>b.chapters[0].sections[0].heading='已经移动到别处',
    b=>b.chapters[0].sections[0].topics.push('未知的关键词'),
    b=>b.chapters[0].summary='长'.repeat(101),
    b=>b.chapters[0].cover='../outside.png'
  ]){
    const b=book();change(b);assert.throws(()=>validate(b,skills(),excerpt))
  }
  const rows=skills();rows[0].evidence='55.55'
  assert.throws(()=>validate(book(),rows,excerpt))
})
test('章节增加时输出分页，常用查询不会随书无限增长',()=>{
  const fsRead=fs.readFileSync
  const b=book(), c=b.chapters[0]
  b.chapters=Array.from({length:500},(_,i)=>({...c,id:String(i+1).padStart(2,'0')}))
  const large=JSON.stringify(b)
  try{
    fs.readFileSync=()=>large
    const a=summaries(['--overview'])
    assert.equal(a.split('\n').filter(l=>/^\d+ /.test(l)).length,8)
    assert.match(a,/--page 2/)
    assert.match(summaries(['--overview','--page','2']),/492 /)
    assert.throws(()=>summaries(['--topic','--page','0']))
    assert.ok(summaries(['--topic','像素']).length<1200)
  }finally{fs.readFileSync=fsRead}
})
test('无网页环境也能阅读的目录与正文一致',()=>{
  for(const [file,text] of Object.entries(indexFiles(book(),skills()))){
    assert.equal(fs.readFileSync(path.join(root,file),'utf8').replaceAll('\r\n','\n'),text)
  }
})
