const {chromium}=require('playwright'), path=require('path'),fs=require('fs'),{pathToFileURL}=require('url'),assert=require('node:assert/strict')
const here=path.resolve(process.argv[2]||path.resolve(__dirname,'../../../..')), url=pathToFileURL(path.join(here,'打开笔记.html')).href
;(async()=>{
 const br=await chromium.launch({executablePath:process.env.CHROME_PATH||undefined,headless:true,args:['--mute-audio','--disable-background-networking']})
 try{
  const ctx=await br.newContext({offline:true,locale:'zh-CN'})
  const p=await ctx.newPage()
  const errors=[]
  const book=JSON.parse(fs.readFileSync(path.join(here,'book/catalog.json'),'utf8'))
  const numSections=book.chapters.reduce((n,ch)=>n+ch.sections.length,0)
  p.setDefaultTimeout(4500)
  p.on('pageerror',e=>errors.push(e.message))
  p.on('request',r=>{if(/^https?:/.test(r.url()))errors.push('network')})
  for(const [width,height] of [[1440,900],[390,844]]){
   await p.setViewportSize({width,height});await p.goto(url,{waitUntil:'load'})
   const navigate=async hash=>{
     await p.evaluate(h=>{location.hash=h},hash)
     await p.waitForFunction(h=>location.hash==='#'+h&&document.querySelector('#article').dataset.route===h,hash)
   }
   await p.locator('nav a[href="#book"]').click()
   await p.waitForSelector('article .chapter')
   assert.equal(await p.locator('article .chapter').count(),book.chapters.length)
   assert.equal(await p.locator('article .sub').count(),numSections)
   for (const [index,topic] of Object.keys(book.topics).entries()) {
     await p.locator('article .topics a').nth(index+1).click()
     await p.waitForFunction(n=>document.querySelector('article a[data-filter][aria-current]')?.dataset.filter===String(n),index+1)
     const expected=book.chapters.flatMap(c=>c.sections).filter(s=>s.topics.includes(topic)).map(s=>s.id)
     assert.deepEqual(await p.locator('article .sub:visible span').allTextContents(),expected)
   }
   await navigate('book')
   const links=await p.locator('article .sub').evaluateAll(links=>links.map(a=>a.hash.slice(1)))
   for(const href of links){
     await navigate(href)
     const id=href.split('/')[1]
     assert.equal(await p.locator('article [data-section].marked').getAttribute('data-section'),id)
   }
   await navigate('book/2')
   await p.locator('article .sub[href="#pixel/01.04"]').click()
   await p.waitForSelector('article h3[data-section="01.04"].marked')
   await p.evaluate(async()=>Promise.all([...document.querySelectorAll('article img')].map(i=>i.decode())))
   await p.waitForFunction(()=>Math.abs(document.querySelector('article .marked').getBoundingClientRect().top)<70)
   await p.goBack()
   await p.waitForSelector('article .topics a[aria-current][data-filter="2"]')
   await navigate('plates')
   assert.equal(await p.locator('article img').count(),58)
   await p.locator('article img').first().click()
   await p.waitForSelector('#screen[open] img')
   await p.keyboard.press('Escape')
   await navigate('projects')
   await p.locator('article a[href$=".mp4"]').first().click()
   await p.waitForSelector('#screen[open] video')
   assert.ok(await p.locator('#screen video').evaluate(v=>v.muted&&v.paused))
   await p.keyboard.press('Escape')
   await p.locator('footer a[href="#maintain"]').click()
   await p.locator('article a[href="#quick"]').click()
   await p.waitForFunction(()=>document.querySelector('#article h1')?.textContent==='协作速记')
   const quick=await p.locator('#article').innerText()
   assert.ok(quick.includes('--detail') && quick.includes('协作速记'))
   await p.keyboard.press('Control+k')
   await p.locator('#q').fill('晶果派')
   await p.locator('#results a[href="#pixel"]').first().click()
   await p.waitForFunction(()=>document.querySelector('#article h1')?.textContent.includes('好看的图'))
   const slugs=await p.locator('template[data-page]').evaluateAll(tt=>tt.map(t=>t.dataset.page))
   for(const key of slugs){
     await p.evaluate(s=>location.hash=s,key)
     await p.waitForFunction(s=>(s==='book' && document.querySelector('#article .chapter'))||document.querySelector('#article h1')?.textContent.trim()===document.querySelector('template[data-page="'+s+'"]').dataset.title,key,{timeout:2500})
     await p.evaluate(async()=>{await document.fonts.ready; await Promise.all([...document.querySelectorAll('article img')].map(i=>i.decode()))})
     const valid=await p.evaluate(()=>document.documentElement.scrollWidth<=window.innerWidth&&[...document.querySelectorAll('article img')].every(i=>i.naturalWidth>0))
     if(!valid)errors.push(key+':'+width)
   }
   await p.locator('nav a[href="#home"]').click()
   await p.waitForSelector('#frontPage')
   for(let i=0;i<8;i++){
     await p.locator('.versions button').nth(i).click()
     await p.locator('#vista').evaluate(img=>img.decode())
   }
   console.log(width,slugs.length+' pages, '+numSections+' section links, '+Object.keys(book.topics).length+' filters, images, muted media, search and 8 versions OK')
  }
  assert.deepEqual(errors,[])
 }finally{await br.close()}
})().catch(e=>{console.error(e);process.exitCode=1})
