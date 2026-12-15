const {chromium}=require(process.env.DAWN_PLAYWRIGHT || 'playwright')
const {pathToFileURL}=require('node:url'),assert=require('node:assert'),path=require('node:path'),fs=require('node:fs');
(async()=>{
const browser=await chromium.launch({executablePath:process.env.DAWN_BROWSER||undefined,headless:true,args:['--disable-background-networking']})
try{
const qa=process.argv.includes('qa')
const file=qa?'prev/turn-preview.html':(process.argv.includes('outputs')?'../../outputs/巨龙的黎明·第二集':'../stage02')+'/角色资产库/萨尔 · 360° 造型室.html'
const errors=[],page=await browser.newPage({viewport:{width:1440,height:900},reducedMotion:'reduce'})
page.on('pageerror',e=>errors.push(e.message))
page.on('console',m=>{if(m.type()==='error')errors.push(m.text())})
await page.goto(pathToFileURL(path.resolve(file)).href,{timeout:90000})
const act=async sel=>await page.locator(sel).click(), wait=async()=>page.waitForTimeout(180), img=async name=>await page.screenshot({path:'prev/rotor'+name+'.jpg',quality:94,fullPage:true})
await page.waitForFunction(()=>document.querySelector('#load').hidden)
await wait();await img('Desktop')
const initial=await page.evaluate(()=>lastGood)
assert.equal(initial,7)
const roll=async(expected)=>page.waitForFunction(n=>lastGood===n,expected,{timeout:9500})
await act('[data-variant="1"]');await roll(127);await act('[data-wide="1"]');await roll(367);await act('[data-pos="90"]');await roll(450)
await act('[data-variant="2"]');await roll(330)
await act('[data-wide="0"]');await roll(90)
let s=await page.locator('#stage').boundingBox()
await page.mouse.move(s.x+s.width*.5,s.y+s.height*.5);await page.mouse.down();await page.mouse.move(s.x+s.width*.68,s.y+s.height*.51,{steps:8});await page.mouse.up()
assert(Math.abs((await page.evaluate(()=>frac))-.68)<.03)
await page.mouse.move(s.x+s.width*.24,s.y+s.height*.4);await page.mouse.down();await page.mouse.move(s.x+s.width*.41,s.y+s.height*.4,{steps:6});await page.mouse.up()
await roll(76)
await page.keyboard.press('ArrowLeft');await roll(75)
await act('[data-pos="0"]');await roll(0);await wait();await img('Split')
await act('#auto');await page.waitForTimeout(550);await act('#auto')
assert((await page.evaluate(()=>frame))>=3)
await act('#hear');await page.waitForFunction(()=>voice.currentTime>0&&voice.duration>2)
assert.equal(await page.locator('#hear').textContent(),'停止试听')
await act('#hear')
await act('[data-variant="0"]');await act('[data-pos="0"]');await roll(0)
for (const [width,height] of [[1280,720],[1024,768],[768,1024],[390,844],[320,620]]) {
 await page.setViewportSize({width,height});await wait()
 const x=await page.evaluate(()=>[document.documentElement.scrollWidth,document.documentElement.clientWidth,document.documentElement.scrollHeight,document.getElementById('problem').hidden])
 console.log(width,height,x)
 assert(x[0]<=width+1&&x[3])
 if([390,1280,320].includes(width))await img(width)
}
if(!qa){
 const refs=await page.evaluate(()=>Array.from(document.links).map(a=>a.getAttribute('href')))
 for(const t of refs){assert(fs.existsSync(path.join(path.dirname(file),decodeURIComponent(t))),t)}
}
assert.deepEqual(errors,[])
console.log('PASSED',file)
}finally{await browser.close()}
})().catch(e=>{console.error(e);process.exit(1)})
