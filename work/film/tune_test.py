from pathlib import Path
p=Path('ui-test.cjs')
s=p.read_text()
s=s.replace("await p.waitForFunction(()=>movie.readyState>=1)", "await p.waitForFunction(()=>movie.readyState>=1)\nawait p.waitForTimeout(450)")
s=s.replace("await p.locator('#query').fill('未来的我')", """await p.locator('#query').fill('未来的我')
await p.locator('.listen').first().click()
await p.waitForFunction(()=>!audition.paused&&audition.currentTime>.08&&movie.paused)
await p.screenshot({path:'prev/gui_line.jpg',quality:90})
await p.locator('.listen').first().click()
await p.waitForFunction(()=>audition.paused)
console.log('solo OK')""")
s=s.replace("await check();await p.evaluate(()=>movie.pause())", """await check();await p.evaluate(()=>movie.pause())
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
console.log('Frame OK');""")
s=s.replace("await p.screenshot({path:'prev/gui_mobile.jpg',quality:90,fullPage:true})", "await p.waitForFunction(()=>!movie.seeking&&movie.readyState>=2);await p.waitForTimeout(600);await p.screenshot({path:'prev/gui_mobile.jpg',quality:90})")
s=s.replace("console.log('OK')", """for(const w of [320,375,554,768,860,875,980,1125,1280,1920,2160,3840]){
 await p.setViewportSize({width:w,height:900});
 let res=await p.evaluate(()=>[document.body.scrollWidth,innerWidth])
 assert.equal(res[0],res[1]);
}
console.log('OK')""")
p.write_text(s)
