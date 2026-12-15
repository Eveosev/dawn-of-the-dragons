const {chromium}=require(process.env.DAWN_PLAYWRIGHT || 'playwright')
const {pathToFileURL}=require('node:url'),assert=require('node:assert'),path=require('node:path'),fs=require('node:fs');
(async()=>{
const browser=await chromium.launch({executablePath:process.env.DAWN_BROWSER||undefined,headless:true,args:['--disable-background-networking']})
try{
const stage=path.resolve(process.argv.includes('outputs')?'../../outputs/巨龙的黎明·第二集':'../stage02');
const href=pathToFileURL(path.join(stage,'分镜审片.html')).href
const errors=[], p=await browser.newPage({viewport:{width:1440,height:952},reducedMotion:'reduce'})
p.setDefaultTimeout(22000)
p.on('pageerror',e=>errors.push(String(e)))
p.on('console',m=>{if(m.type()==='error'&&!m.text().includes('ERR_ABORTED'))errors.push(m.text())})
p.on('requestfailed',r=>{if(!String(r.failure()?.errorText).includes('ABORTED'))errors.push(r.url().slice(0,120))})
async function count(n) {assert.equal(await p.locator('.entry').count(),n)}
async function capture(name){await p.screenshot({path:'prev/'+name+'.jpg',quality:92})}
async function waitVideo(w,d=300){
  await p.waitForFunction(([w,d])=>movie.readyState>=1 && movie.videoWidth===w && Math.abs(movie.duration-d)<.0011,[w,d])
  assert(await p.locator('#error').isHidden())
}
async function log(){
 const status=await p.evaluate(()=>[movie.currentSrc.split('/').at(-1),movie.readyState,movie.videoWidth,movie.duration,movie.currentTime,document.querySelectorAll('.entry').length,document.querySelector('#title').innerText,document.documentElement.scrollWidth,innerWidth,error.hidden])
 console.log(decodeURIComponent(status[0]),...status.slice(1))
 assert(status.at(-1)&&status.at(-3)<=status.at(-2)+1)
}
async function settle(at,playing=false){
 await p.waitForFunction(t=>movie.readyState>=2 && !movie.seeking && movie.currentTime>=t-.012&&movie.currentTime<t+1.5,at)
 if(!playing)await p.evaluate(()=>movie.pause())
}
const index=JSON.parse(fs.readFileSync('review.json','utf8'))
const go=async k=>{
 await p.locator('[data-go="'+k+'"]').click()
 await settle(index.shots[k-1].a)
 assert.equal(await p.locator('#title').textContent(),index.shots[k-1].name)
}
await p.goto(href);await waitVideo(1920);await count(95)
await p.waitForFunction(()=>Array.from(document.querySelectorAll('.entry img')).every(x=>x.complete&&x.naturalWidth>=300))
await log();await capture('screen02')
const links=await p.locator('a[href]').evaluateAll(x=>x.map(a=>a.getAttribute('href')))
for(const l of new Set(links)){if(l&&!l.startsWith('https://'))assert(fs.statSync(path.join(stage,decodeURIComponent(l))).isFile(),l)}
await p.locator('#galleryOpen').click()
await p.waitForFunction(()=>document.querySelector('#folio[open]')&&document.getElementById('secondLook').naturalWidth===3840)
assert.equal(await p.locator('#artTabs button').count(),11)
assert.equal(await p.locator('#split').inputValue(),'48')
await p.locator('#split').focus();await p.keyboard.press('ArrowRight')
assert.equal(await p.locator('#split').inputValue(),'49')
await capture('gallery02')
for(let i=1;i<11;i++){
 const item=p.locator('#artTabs button').nth(i)
 await item.click()
 const label=await item.textContent()
 if(i===1){
  await p.waitForFunction(()=>document.getElementById('secondLook').complete && decodeURI(document.getElementById('secondLook').src).includes('原生发辫')&&document.getElementById('secondLook').naturalWidth===3840 && document.querySelector('#prior img').naturalWidth===3840)
  assert(await p.locator('#plainHair').isVisible());await capture('galleryF12')
 }else{
  await p.waitForFunction(()=>document.getElementById('artSingle').complete&&document.getElementById('artSingle').naturalWidth>500&&document.getElementById('artSingle').src===document.querySelector('#artFull').href)
  assert(await p.locator('#delta').isHidden())
  if(i===4)await capture('galleryS')
 }
 console.log('art',i,label)
}
await p.keyboard.press('Escape')
assert(await p.locator('#folio').isHidden())
await p.locator('#actor').selectOption({label:'萨尔'})
assert(await p.locator('.entry').count()>=25)
await p.locator('#query').fill('一体的')
assert.equal(await p.locator('.entry').count(),1)
await p.locator('.entry').first().click();await settle(index.shots[80].a)
await p.locator('#query').fill('完全不存在的内容')
assert(await p.locator('.blank').isVisible());await count(0)
await go(55);await count(95);await log()
await go(74);await log();await capture('reviewHands')
await go(81);await log();await capture('reviewS')
const at=async()=>await p.evaluate(()=>Math.floor(movie.currentTime*24+.002))
const f0=await at()
await p.locator('#stepForward').click()
assert.equal(await at(),f0+1)
await p.keyboard.press('ArrowRight');assert.equal(await at(),f0+2)
await p.keyboard.press('ArrowLeft');assert.equal(await at(),f0+1)
await p.locator('#stepBack').click();assert.equal(await at(),f0)
const mark=await p.locator('#tc').innerText()
await p.locator('[data-quality="1"]').click()
await waitVideo(3840);await settle(f0/24)
assert.equal(await p.locator('#tc').innerText(),mark)
await log()
await p.locator('[data-tab="1"]').click();await count(58)
await p.locator('#query').fill('一体的')
await p.locator('.listen').first().click()
await p.waitForFunction(()=>!audition.paused&&audition.currentTime>.04&&movie.paused)
await capture('reviewVoice')
await p.locator('.listen').first().click()
await p.waitForFunction(()=>audition.paused)
assert(await p.locator('#warn').isHidden())
await p.locator('.entry').first().click();await settle(index.cues[49].a)
await p.locator('#query').fill('');await count(58)
const sizes=await p.evaluate(async()=>{
 let records=[];
 for(let start=0;start<58;start+=8) {
  const part=data.cues.slice(start,start+8);
  const d=await Promise.all(part.map(row=>new Promise((resolve,reject)=>{
   const a=new Audio();a.preload='metadata'
   a.addEventListener('loadedmetadata',()=>resolve([row.id,a.duration]),{once:true})
   a.onerror=()=>reject(new Error('missing audio '+row.id))
   a.src='制作资料/单句对白/'+pad(row.id)+'.wav'
  })))
  records.push(...d)
 }
 return records
})
const orig=JSON.parse(fs.readFileSync(path.join(stage,'角色资产库','配音设置.json'),'utf-8')).cues
assert(sizes.length===58&&sizes.every(([i,d])=>Math.abs(orig[i-1].wav_s-d)<.0001))
console.log('All 58 auditions resolve')
const t0=await at()
await p.locator('[data-tab="2"]').click();await waitVideo(3840,32);await count(5)
assert(await p.locator('.switch').isHidden())
for(const [i,t] of [0,6,12,20,26].entries()){
 await p.locator('.entry').nth(i).click();await settle(t)
 console.log('trial',i,await p.locator('#title').textContent())
}
await capture('reviewCast');await p.locator('#galleryOpen').click()
await p.waitForFunction(()=>document.querySelector('#artSingle').complete&&document.querySelector('#artSingle').naturalWidth===5920)
assert.equal(await p.locator('#artTabs [aria-pressed=true]').innerText(),'萨尔')
await p.locator('#artClose').click()
await p.locator('[data-tab="0"]').click();await waitVideo(3840)
await settle(t0/24);assert(Math.abs(t0-(await at()))<2)
await p.locator('[data-quality="0"]').click();await waitVideo(1920)
await settle(t0/24)
await p.locator('#forward').click();await settle(index.shots[81].a)
await p.locator('#back').click();await settle(index.shots[80].a)
await go(85)
const start=index.shots[84].a
await p.locator('#repeat').click()
await p.waitForFunction(t=>movie.currentTime>t+.64,start)
await p.waitForFunction(t=>movie.currentTime>=t&&movie.currentTime<t+.47,start)
await p.locator('#repeat').click()
await p.evaluate(()=>movie.pause())
assert.equal(await p.locator('#repeat').getAttribute('aria-pressed'),'false')
console.log('Loop and frame controls OK')
for(const [width,height] of [[1280,760],[1121,770],[960,820],[840,980],[393,845],[360,720],[320,700]]){
 await p.setViewportSize({width,height})
 await p.waitForTimeout(95);await log()
 if(width===393){
  await go(81);await p.evaluate(()=>window.scrollTo(0,0));await capture('reviewMobile')
  await p.locator('#galleryBottom').click()
  await p.waitForFunction(()=>document.querySelector('#folio[open]') && document.querySelector('#secondLook').naturalWidth===3840)
  assert(await p.evaluate(()=>document.getElementById('folio').scrollWidth<=document.getElementById('folio').clientWidth+1))
  await capture('reviewMobileArt')
  await p.locator('#artClose').click()
 }
}
await p.goto(href+'#shot-81')
await p.reload()
await waitVideo(1920);await settle(index.shots[80].a)
assert.equal(await p.locator('#title').innerText(),'顿悟')
assert.deepEqual(errors,[])
console.log('Browser acceptance OK')
}finally{await browser.close()}
})().catch(e=>{console.error(e);process.exitCode=1})

