const test = require('node:test')
const assert = require('node:assert/strict')
const fs = require('node:fs')
const path = require('node:path')
const {execFileSync} = require('node:child_process')
const {lookup,check,match,catalog,excerpt} = require('./lookup.cjs')

function recordReads(...args) {
  const read = fs.readFileSync
  const seen = []
  try {
    fs.readFileSync = function(file, ...rest) {
      seen.push(path.basename(file))
      return read.call(fs,file,...rest)
    }
    return {text:lookup(args),seen}
  } finally {fs.readFileSync=read}
}

test('项目以外目录启动也只读一张卡',()=>{
  const r=recordReads()
  assert.deepEqual(r.seen,['AI.md'])
  assert.ok([...r.text].length<=180)
  assert.doesNotMatch(r.text,/雾汀|酒馆|Cloudfall|EmberInn|LoRA/i)
  const other=execFileSync(process.execPath,[path.join(__dirname,'lookup.cjs')],{cwd:require('node:os').tmpdir(),encoding:'utf8'})
  assert.equal(other.trim(), r.text)
})
test('通用方法不读历史、文章、HTML 或工程，不回显查询',()=>{
  const answer=recordReads('Unity','碰撞')
  assert.deepEqual(answer.seen,['methods.tsv'])
  assert.match(answer.text,/前进.*障碍/)
  assert.doesNotMatch(answer.text,/酒馆|雾汀/)
  for(const word of ['无关财务表单','雾汀','EmberInn','community','../PROFILE.md']){
    const r=recordReads(word)
    assert.deepEqual(r.seen,['methods.tsv'])
    assert.equal(r.text,'没有匹配的通用方法。以当前任务为准。')
  }
})
test('只有用户选择的历史章节进入上下文',()=>{
  const a=recordReads('--detail','Cloudfall')
  assert.deepEqual(a.seen,['history.tsv','2026-12-3d.md'])
  assert.match(a.text,/插画.*午睡者/s)
  assert.doesNotMatch(a.text,/步速|酒馆|下次值得沿用/)
  const b=lookup(['--detail','当初为什么从选图转向看实机'])
  assert.match(b,/14 张.*实机的这种游戏图/s)
  assert.doesNotMatch(b,/## 哪些有证据/)
  assert.match(lookup(['--detail','协作偏好']),/人和 AI 分开读/)
})
test('有歧义先返回两个选择，没有依据不编造',()=>{
  const r=recordReads('--detail','酒馆')
  assert.deepEqual(r.seen,['history.tsv'])
  assert.match(r.text,/像素酒馆/)
  assert.match(r.text,/第一人称酒馆/)
  assert.ok(!r.text.includes('\n##'))
  assert.match(lookup(['--detail','3D 酒馆']),/2\.35 米/)
  assert.match(lookup(['--detail','在南极开发水族馆']),/没有匹配/)
  assert.throws(()=>excerpt('../README.md'))
  assert.throws(()=>excerpt('projects/../../PROFILE.md'))
})
test('只有主动回忆才会按正文定位没收进索引的词',()=>{
  assert.deepEqual(recordReads('晶果派').seen,['methods.tsv'])
  const r=recordReads('--detail','晶果派')
  assert.match(r.text,/卖出第一份晶果派/)
  assert.doesNotMatch(r.text,/让我的?挑图|LoRA|雾汀/)
  assert.ok(r.seen.every(s=>s==='history.tsv'||s.endsWith('.md')))
  assert.match(lookup(['--detail','为什么当初想试3D']),/换个时间/)
  assert.match(lookup(['--detail','之前做过哪些项目']),/第一人称酒馆.*雾汀/s)
})
test('增长与失效索引检查',()=>{
  assert.equal(check(),'OK')
  const rows=catalog(Array.from({length:10000},(_,i)=>'实验'+i+'\t摘要\tPROFILE.md').join('\n'))
  assert.equal(match('实验9999',rows)[0].label,'实验9999')
  assert.throws(()=>catalog('无效条目'))
  assert.throws(()=>excerpt('PROFILE.md#不存在的章节'))
})
