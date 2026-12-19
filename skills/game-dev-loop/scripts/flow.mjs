// Node 22+. Game development journal. Restoration never overwrites the working tree.
import fs from 'node:fs'
import path from 'node:path'
import os from 'node:os'
import {createHash,randomUUID} from 'node:crypto'
import {parseArgs} from 'node:util'
const join=path.join, dir=p=>fs.mkdirSync(p,{recursive:true}), load=p=>JSON.parse(fs.readFileSync(p,'utf8'))
function check(v,m){if(!v)throw Error(m)}
function text(v){check(typeof v==='string'&&v.trim().length&&v.length<=3000,'需要非空短文本');return v.trim()}
function store(p,d){
 dir(path.dirname(p))
 const t=p+'.'+randomUUID()+'.tmp'
 fs.writeFileSync(t,JSON.stringify(d,null,2),{flag:'wx'})
 fs.linkSync(t,p);fs.unlinkSync(t)
}
const digest=b=>createHash('sha256').update(b).digest('hex')
function fileHash(p){
 const fd=fs.openSync(p,'r'),b=Buffer.allocUnsafe(1024*1024),h=createHash('sha256')
 try{let n;while((n=fs.readSync(fd,b))>0)h.update(b.subarray(0,n));return h.digest('hex')}
 finally{fs.closeSync(fd)}
}
function safe(s){
 check(typeof s==='string'&&s.length>0&&!s.includes('\\')&&s.split('/').every(t=>t&&t!=='.'&&t!=='..'&&!/[<>:"|?*\x00-\x1f]|[ .]$/.test(t)),'非法相对路径 '+s)
 check(!/(^|\/)(\.git|\.ssh|\.env[^/]*|node_modules|credentials?(\.\w+)?|secrets?(\.\w+)?|id_rsa|[^/]*\.(pfx|key|pem|keystore|p12|jks))($|\/)/i.test(s),'请缩小范围 '+s)
 return s
}
function inside(root,p){let r=path.relative(root,p);return !path.isAbsolute(r)&&r!=='..'&&!r.startsWith('..'+path.sep)}
function regular(p){let s=fs.lstatSync(p);check(!s.isSymbolicLink()&&(s.isDirectory()||s.isFile()),'不追踪链接 '+p);return s}
function scan(root,paths,objects,save){
 const files=[]
 function visit(rel){
  const p=join(root,safe(rel)),st=regular(p)
  check(inside(root,fs.realpathSync(p)),'路径越界')
  if(st.isDirectory()){files.push({path:rel,dir:true});for(const f of fs.readdirSync(p).sort())visit(rel+'/'+f);return}
  const sha=fileHash(p),blob=join(objects,sha)
  if(save){
   if(!fs.existsSync(blob))fs.copyFileSync(p,blob,fs.constants.COPYFILE_EXCL)
   check(regular(blob).isFile()&&fileHash(blob)===sha,'源发生变化或快照损坏 '+rel)
  }
  files.push({path:rel,sha,size:st.size})
 }
 for(const r of paths){
  safe(r);let p=root
  for(const k of r.split('/')){p=join(p,k);if(fs.existsSync(p))regular(p)}
  if(fs.existsSync(p))visit(r)
 }
 return {files,hash:digest(JSON.stringify(files))}
}
function num(x){const n=Number(x);check(String(x).trim()&&Number.isFinite(n)&&n>=0,'时间参数错误');return n}
export function budget(state,need=0,now=Date.now()){
 let remaining=state.until===null?null:Math.floor((state.until-now)/1000)
 const phase=state.closed?'closed':remaining===null?'open':remaining<=0?'expired':remaining<=state.reserve?'finish':'improve'
 return {phase,remainingSeconds:remaining,reservedSeconds:state.reserve,canStart:['open','improve'].includes(phase)&&(remaining===null||remaining-state.reserve>num(need)),deadlineUTC:state.until===null?null:new Date(state.until).toISOString()}
}
const cliOptions=Object.fromEntries('root run goal scope checks minutes until reserve need label from out version file query summary'.split(' ').map(k=>[k,{type:'string'}]))
function main(){
 const {positionals,values:o}=parseArgs({options:cliOptions,allowPositionals:true})
 const cmd=positionals[0]
 check(positionals.length===1,'命令 start | status | list | save | review | restore | verify | close | learn | recall')
 const root=fs.realpathSync(o.root||'.'),key=digest(process.platform==='win32'?root.toLowerCase():root).slice(0,20)
 const home=path.resolve(process.env.GAMEDEV_HOME||join(os.homedir(),'Documents','Codex','GameDev-Knowledge'))
 check(!inside(root,home)&&!inside(home,root),'项目与知识库须分开')
 const project=join(home,'projects',key),runs=join(project,'runs'),objects=join(project,'objects')
 const entries=p=>fs.existsSync(p)?fs.readdirSync(p).sort():[]
 const now=Date.now(),iso=new Date(now).toISOString()
 if(cmd==='recall'||cmd==='learn'){
  const shared=join(home,'lessons'),privateDir=join(project,'lessons')
  if(cmd==='recall'){
   const terms=(o.query||'').toLowerCase().split(/\s+/)
   return [privateDir,shared].flatMap(d=>entries(d).filter(n=>n.endsWith('.json')).map(n=>load(join(d,n))))
    .filter(item=>terms.some(q=>JSON.stringify(item).toLowerCase().includes(q))).sort((a,b)=>b.date.localeCompare(a.date)).slice(0,20)
  }
  const a=load(text(o.file)),item={date:iso}
  for(const k of ['scope','status','topic','context','source','experiment','result','limit','next'])item[k]=text(a[k])
  check(['project','general'].includes(item.scope)&&['verified','failed','retired'].includes(item.status),'记录类型无效')
  const general=item.scope==='general'
  check(!general||item.status!=='failed','失败案例留在项目内')
  check(!/(\b[A-Z]:[\\/]|file:\/\/|\/Users\/|\/home\/|Bearer\s|api[_ -]?key\s*[:=]|password\s*[:=]|sk-[a-z0-9_-]{16})/i.test(Object.values(item).join(' ')),'请先去掉私有路径、凭据')
  const dest=join(general?shared:privateDir,now+'-'+randomUUID().slice(0,8)+'.json')
  store(dest,item);return {saved:dest}
 }
 function last(d){const seq=entries(d).filter(x=>/^\d{6}\.json$/.test(x));return seq.length?load(join(d,seq.at(-1))):null}
 if(cmd==='list')return entries(runs).map(d=>last(join(runs,d))).filter(Boolean).map(s=>({run:s.id,goal:s.goal,best:s.best,phase:budget(s).phase}))
 const id=cmd==='start'?now+'-'+randomUUID().slice(0,8):text(o.run)
 check(/^\d{13}-[a-f0-9]{8}$/.test(id),'请指定正确的 --run')
 const folder=join(runs,id)
 let state=last(folder)
 function commit(){
  state.seq++;state.updated=new Date().toISOString()
  store(join(folder,String(state.seq).padStart(6,'0')+'.json'),state)
 }
 if(cmd==='start'){
  const paths=(o.scope?o.scope.split(','):fs.existsSync(join(root,'ProjectSettings','ProjectVersion.txt'))?['Assets','Packages','ProjectSettings']:[]).map(s=>safe(s.trim()))
  check(paths.length,'非 Unity 项目请用 --scope 指定源文件或目录，以逗号分隔')
  for(let i=0;i<paths.length;i++)for(let a of paths.slice(i+1))check(!inside(paths[i],a)&&!inside(a,paths[i]),'范围重复')
  const checks=[...new Set(text(o.checks).split(',').map(text))]
  check(!(o.until&&o.minutes),'限时与截止点二选一')
  if(o.until)check(/T.+(Z|[+-]\d\d:\d\d)$/i.test(o.until),'请注明时区')
  const until=o.until?Date.parse(o.until):o.minutes?now+num(o.minutes)*60000:null
  check(until===null||Number.isFinite(until)&&until>now&&until<8.64e15,'截止时间无效')
  const reserve=o.reserve!==undefined?num(o.reserve):until===null?0:Math.min(900,Math.ceil((until-now)*.00015))
  check(until===null?reserve===0:reserve*1000<(until-now),'预留时间超出预算')
  state={seq:0,id,key,goal:text(o.goal),checks,paths,started:iso,until,reserve,versions:[],reviews:[],best:null,copies:[]}
  dir(objects)
 }else check(state&&state.key===key&&state.id===id,'项目或任务不匹配，先用 list 查找')
 function status(){return {run:id,goal:state.goal,...budget(state,o.need??0),checks:state.checks,scope:state.paths,best:state.best,latest:state.versions.at(-1),review:state.reviews.at(-1),summary:state.closed,folder}}
 if(cmd==='status')return status()
 const copy=o.from?fs.realpathSync(o.from):root
 check(copy===root||state.copies.includes(copy),'仅允许当前项目或本轮还原出的副本')
 if(cmd==='start'||cmd==='save'){
  check(!state.closed,'任务已结案')
  const label=cmd==='start'?'原始基线':text(o.label)
  const v='v'+state.versions.length
  const {files,hash}=scan(copy,state.paths,objects,true)
  store(join(folder,'manifest',v+'-'+hash+'.json'),files)
  state.versions.push({v,label,hash,count:files.length,time:iso,source:copy})
  commit();return status()
 }
 const version=o.version==='best'?state.best:o.version
 function manifest(){
  const v=state.versions.find(a=>a.v===version)
  check(v,'版本不存在或尚无获选版本')
  const files=load(join(folder,'manifest',v.v+'-'+v.hash+'.json'))
  check(digest(JSON.stringify(files))===v.hash,'清单校验失败')
  for(const f of files){
   safe(f.path)
   if(!f.dir){
    check(/^[0-9a-f]{64}$/.test(f.sha),'对象标识损坏')
    let b=join(objects,f.sha);check(regular(b).isFile()&&fileHash(b)===f.sha,'备份损坏 '+f.path)
   }
  }
  return {v,files}
 }
 if(cmd==='restore'||cmd==='verify'){
  const {v,files}=manifest()
  let target=copy
  if(cmd==='restore'){
   const dest=path.resolve(text(o.out))
   target=join(fs.realpathSync(path.dirname(dest)),path.basename(dest))
   check(![root,home,...state.copies].some(p=>inside(p,target))&&!fs.existsSync(target),'恢复必须使用独立的新目录')
   fs.mkdirSync(target)
   for(const f of files){const out=join(target,f.path);if(f.dir)dir(out);else{dir(path.dirname(out));fs.copyFileSync(join(objects,f.sha),out,fs.constants.COPYFILE_EXCL)}}
  }
  const result=scan(target,state.paths,objects,false)
  check(result.hash===v.hash,'文件与快照不一致，保留当前内容')
  if(cmd==='restore'){state.copies.push(target);commit()}
  return {target,verified:v.v,hash:v.hash}
 }
 check(!state.closed,'任务已结案')
 if(cmd==='review'){
  const {v}=manifest(),a=load(text(o.file))
  check(a.version===v.v&&a.against===state.best,'请核对候选及对比版本')
  check(copy===v.source&&scan(copy,state.paths,objects,false).hash===v.hash,'评审对象已变化，重新保存、实测')
  check(['accept','reject'].includes(a.decision),'决策格式错误')
  const failed=state.checks.filter(k=>a.checks?.[k]!==true)
  check(Object.keys(a.checks||{}).every(k=>state.checks.includes(k)),'检查项拼写不匹配')
  const r={version:v.v,against:state.best,decision:a.decision,failed,time:iso,observation:text(a.observation),next:text(a.next),evidence:[]}
  check(Array.isArray(a.evidence)&&a.evidence.length,'必须提供证据')
  for(let name of a.evidence){
   check(/^[^\\/]+[.](png|jpg|txt|json|md|csv|wav)$/i.test(safe(name)),'证据应是报告同目录下的脱敏文件')
   const src=join(path.dirname(o.file),name)
   check(regular(src).isFile()&&fs.statSync(src).size>0,'证据为空')
   const hash=fileHash(src),dst=join(folder,'evidence',hash+'-'+name)
   dir(path.dirname(dst));if(!fs.existsSync(dst))fs.copyFileSync(src,dst,fs.constants.COPYFILE_EXCL)
   check(fileHash(dst)===hash,'证据变化')
   r.evidence.push(path.basename(dst))
  }
  r.accepted=!failed.length&&r.decision==='accept'&&budget(state).phase!=='expired'
  if(r.accepted)state.best=v.v
  state.reviews.push(r);commit();return status()
 }
 if(cmd==='close'){state.closed=text(o.summary);commit();return status()}
 throw Error('未知命令 '+cmd)
}
if(process.argv[1]&&path.resolve(process.argv[1])===path.resolve(import.meta.filename)){
 try{console.log(JSON.stringify(main(),null,2))}catch(e){console.error(e.message);process.exitCode=1}
}
