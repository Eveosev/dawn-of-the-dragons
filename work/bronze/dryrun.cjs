const {chromium}=require(process.env.DAWN_PLAYWRIGHT || 'playwright')
const {pathToFileURL}=require('node:url'),assert=require('node:assert'),path=require('node:path');
(async()=>{
const browser=await chromium.launch({executablePath:process.env.DAWN_BROWSER||undefined,headless:true,args:['--disable-background-networking']})
try{
let p=await browser.newPage({viewport:{width:1440,height:900}});
p.on('pageerror',e=>console.error('pageerror',e));p.on('console',m=>{if(m.type()==='error')console.warn('Error',m.text())})
await p.goto(pathToFileURL(path.resolve('sampletest/分镜审片.html')).href);
p.setDefaultTimeout(19000);
const check=async()=>console.log(await p.evaluate(()=>[movie.readyState,movie.videoWidth,movie.videoHeight,movie.duration,movie.currentTime,document.querySelectorAll('.entry').length,document.querySelector('h2').innerText,document.documentElement.scrollWidth,innerWidth,error.hidden]))
await p.waitForFunction(()=>movie.readyState>=1)
await p.waitForTimeout(450)
await check()
await p.screenshot({path:'prev/gui.jpg',quality:90})
assert.equal(await p.locator('.entry').count(),60)
await p.locator('#galleryOpen').click()
await p.waitForFunction(()=>document.querySelector('#folio[open]')&&document.querySelector('#secondLook').naturalWidth===2570)
await p.screenshot({path:'prev/ui-before.jpg',quality:93})
await p.locator('#split').focus()
await p.keyboard.press('ArrowRight')
assert.equal(await p.locator('#split').inputValue(),'39')
for(let n=1;n<7;n++){
 await p.locator('#artTabs button').nth(n).click()
 await p.waitForFunction(()=>document.getElementById('artSingle').complete&&document.getElementById('artSingle').naturalWidth===3840)
 assert(await p.locator('#delta').isHidden())
 if(n===2)await p.screenshot({path:'prev/ui-cast.jpg',quality:92})
}
await p.keyboard.press('Escape')
assert(await p.locator('#folio').isHidden())
console.log('COMPARE AND CAST OK')
await p.locator('#actor').selectOption({label:'提克'})
await p.locator('#query').fill('眼睛')
await check()
await p.locator('.entry').first().click()
await p.waitForFunction(()=>movie.currentTime>170&&movie.readyState>=2)
await p.evaluate(()=>movie.pause())
await p.locator('[data-tab="1"]').click()
assert.equal(await p.locator('.entry').count(),42)
await p.locator('#query').fill('未来的我')
await p.locator('.listen').first().click()
await p.waitForFunction(()=>!audition.paused&&audition.currentTime>.08&&movie.paused)
await p.screenshot({path:'prev/gui_line.jpg',quality:90})
await p.locator('.listen').first().click()
await p.waitForFunction(()=>audition.paused)
console.log('solo OK')
await p.locator('.entry').first().click()
await p.waitForFunction(()=>movie.currentTime>237&&movie.readyState>=2)
await p.evaluate(()=>movie.pause())
await check()
await p.locator('[data-quality="1"]').click()
await p.waitForFunction(()=>movie.videoWidth===3840&&movie.currentTime>=237)
await check()
await p.locator('[data-tab="2"]').click()
await p.waitForFunction(()=>Math.abs(movie.duration-40)<.1&&movie.readyState>=2)
await p.locator('#galleryOpen').click()
assert.equal(await p.locator('#artTabs button[aria-pressed=true]').innerText(),'诺兹多姆')
await p.locator('#artClose').click()
await p.locator('.entry').last().click();await p.waitForFunction(()=>movie.currentTime>=30&&movie.readyState>1)
await check()
await p.evaluate(()=>movie.pause())
await p.locator('[data-tab="0"]').click()
await p.waitForFunction(()=>Math.abs(movie.duration-300)<.1&&movie.currentTime>=237&&movie.readyState>=2)
await p.locator('#repeat').click();await p.waitForFunction(()=>!movie.paused)
await p.locator('#forward').click()
await check();await p.evaluate(()=>movie.pause())
await p.locator('[data-tab="1"]').click();await p.locator('[data-tab="0"]').click();
assert(await p.evaluate(()=>!!locked&&loop&&locked.name==='守护者的恐惧'));
await p.evaluate(()=>{movie.currentTime=locked.b-.21;movie.play()})
await p.waitForFunction(()=>movie.currentTime>241&&movie.currentTime<242&&movie.readyState>=2)
await p.evaluate(()=>movie.pause());
console.log('Loop OK');
await p.locator('#repeat').click()
const f=await p.evaluate(()=>Math.floor(movie.currentTime*24+.002))
await p.keyboard.press('ArrowRight')
await p.waitForFunction(()=>!movie.seeking)
assert.equal(await p.evaluate(()=>Math.floor(movie.currentTime*24+.002)),f+1)
console.log('Frame OK');
await p.setViewportSize({width:390,height:844});await p.waitForFunction(()=>!movie.seeking&&movie.readyState>=2);await p.waitForTimeout(600);await p.screenshot({path:'prev/gui_mobile.jpg',quality:90})
await check()
await p.locator('#galleryBottom').click()
await p.waitForFunction(()=>document.getElementById('folio').open)
await p.locator('#artTabs button').nth(3).click()
await p.waitForFunction(()=>document.getElementById('artSingle').naturalWidth===3840)
await p.screenshot({path:'prev/ui-art-mobile.jpg',quality:92})
assert(await p.evaluate(()=>document.getElementById('folio').scrollWidth<=document.getElementById('folio').clientWidth+1))
await p.locator('#artClose').click()
for(const w of [320,375,554,768,860,875,980,1125,1280,1920,2160,3840]){
 await p.setViewportSize({width:w,height:900});
 let res=await p.evaluate(()=>[document.body.scrollWidth,innerWidth])
 assert.equal(res[0],res[1]);
}
console.log('OK')
}finally{await browser.close()}
})().catch(e=>{console.error(e);process.exit(1)})
