from pathlib import Path
html=Path('../bronze/review.html').read_text()
def change(a,b):
 global html
 assert a in html,a
 html=html.replace(a,b)
for a,b in [
 ('第一集','第二集'),('01 独归者','02 世界之树下'),('独归者','世界之树下'),('龙族造型对照.jpg','五人定妆.jpg'),('龙族角色.blend','五人角色.blend'),
 ('角色资产库/造型室 · 四龙.mp4','角色资产库/群像·试镜.mp4'),('四龙造型展示','五人试镜'),('造型室　·　四龙','造型室　·　凡人形态'),
 ('<span class="n">60</span>','<span class="n">95</span>'),('<span class="n">42</span>','<span class="n">58</span>'),('<span class="n">4</span>','<span class="n">5</span>'),
 ('tab===2?40:300','tab===2?32:300'),
 ('200.78125%','100%'),('#delta #secondLook{left:-100.78125%}','#delta #secondLook{left:0}'),
 ('--ratio:38%','--ratio:48%'),('value="38"','value="48"'),
 ('alt="第二版" src="制作资料/第12镜 · 造型前后.jpg"','alt="萨尔的发辫造型" src="角色资产库/角色设定/萨尔·发辫.jpg"'),
 ('alt="第一版" src="制作资料/第12镜 · 造型前后.jpg"','alt="萨尔的兜帽造型" src="角色资产库/角色设定/萨尔·兜帽.jpg"'),
 ('第一版','仪式兜帽'),('第二版','发辫'),
 ('制作资料/两版造型 · 动态对照.mp4','角色资产库/萨尔 · 360° 造型室.html'),('20 秒动态对照','旋转查看萨尔'),
 ("const people=k===1?['诺兹多姆','提克']:['诺兹多姆','提克','兹里昂','永恒之影','斥候队'];","const people=['萨尔','伊瑟拉','诺兹多姆','阿莱克丝塔萨','卡雷苟斯',...(k===0?['兹里昂']:[]),'旧日回声'];"),
 ('<nav aria-label="文件">','<nav aria-label="文件"><a href="角色资产库/萨尔 · 360° 造型室.html" target="_blank" rel="noopener">萨尔转台</a>'),
 ('>角色设定图</a>','>角色设定图</a><a href="角色资产库/萨尔 · 360° 造型室.html" target="_blank" rel="noopener">萨尔转台</a><a href="角色资产库/萨尔的左掌·对白试镜.mp4" target="_blank" rel="noopener">林间对白</a>'),
 ('</style>',"""button,input,select,.switch button,.control button,.snd .listen{min-height:44px}
footer a{display:inline-flex;align-items:center;min-height:44px}
#quick{display:flex;flex-wrap:wrap;gap:8px;align-items:center;margin-top:6px;padding-top:8px;border-top:1px solid var(--line)}
#quick button{display:inline-flex;align-items:center;justify-content:center;color:var(--jade);padding:6px 10px;border-radius:4px;font-size:14px}
#quick .mini{color:var(--ink);font-size:14px;margin-right:4px}
#quick .adjust{display:flex;gap:6px;margin-left:auto}
#quick .adjust button{color:var(--dim);border:1px solid var(--line)}
#quick button:hover,#quick button:focus-visible{background:#303535;color:var(--ink)}
#quick button[aria-pressed=true]{font-weight:600;color:var(--sand);box-shadow:inset 0 -2px var(--sand)}
#quick .jump{display:flex;flex-wrap:wrap;align-items:center}
@media(max-width:1200px){#quick .mini{display:none}}
@media(max-width:550px){#quick{justify-content:space-between}#quick .jump{display:flex;width:100%;justify-content:space-between}#quick button{padding-inline:6px}#quick .adjust{margin:0;display:none}#quick .mini{display:none}.entry b{font-size:14px}.title span{font-size:14px}#folio button{font-size:14px}}
@media(max-width:365px){#quick button{padding-inline:3px}.tabs{padding:0 8px}.tabs button{padding-inline:4px}.tabs{gap:4px}.tabs .n{font-size:12px}.switch button{padding-inline:10px}}
</style>"""),
 ('<p id="note"></p><p id="words"></p>',"""<p id="note"></p><p id="words"></p>
<div id="quick" role="group" aria-label="常用镜头和逐帧检查"><div class="jump"><span class="mini">选段</span>
<button data-go="54">萤火</button><button data-go="55">萨尔出场</button><button data-go="74">传土</button><button data-go="81">领悟</button><button data-go="85">握拳</button></div>
<div class="adjust"><button id="stepBack" aria-label="退一帧">上一帧</button><button id="stepForward" aria-label="进一帧">下一帧</button></div></div>""")]:
 change(a,b)
i=html.index('const artworks=');j=html.index('function displayArt',i)
html=html[:i]+"""const artworks=[
 ['萨尔换装','角色资产库/萨尔·双造型.jpg','拖动分界线，比较同一机位下的兜帽和发辫。'],
 ['五人定妆','五人定妆.jpg','第二集　·　四位龙王与大地之环的萨满。'],
 ['萨尔表情','角色资产库/萨尔·表情试镜.jpg','抬眼、冥想、张口和转身。'],
 ...['S 萨尔','S 萨尔 · 发辫','Y 伊瑟拉','N 诺兹多姆','A 阿莱克丝塔萨','K 卡雷苟斯'].map(t=>[t.slice(2),'角色资产库/角色设定/'+t+'.jpg',t.slice(2)+'　·　正面、斜侧、侧面、背面与近景。']),
 ['原始概念图','角色资产库/新版美术概念.png','用户提供的美术概念图。五人的三维试镜见「五人定妆」。']
];
""" +html[j:]
change("id('range').textContent='第 '+x.frame", """for(const b of document.querySelectorAll('[data-go]'))b.setAttribute('aria-pressed',String(tab!==2&&x.id===+b.dataset.go));
  id('range').textContent='第 '+x.frame""")
change("const gallery=id('folio')", """function jog(dir){
 v.pause();
 const last=clips().at(-1).last-1,n=Math.floor(v.currentTime*24+.002)
 seek(Math.max(0,Math.min(last,n+dir))/24,false)
}
id('stepBack').onclick=()=>jog(-1);
id('stepForward').onclick=()=>jog(1);
for(const btn of document.querySelectorAll('[data-go]'))btn.onclick=()=>{
 if(tab!==0)changeTab(0);
 if(query.value||actor.value){query.value='';actor.value='';showList()}
 lastScroll=0;seek(data.shots[+btn.dataset.go-1].a)
};
const gallery=id('folio')""")
change('let tab=0,src=0,','let pendingSeek=null,tab=0,src=0,')
change(" if(v.readyState<1){v.addEventListener('loadedmetadata',()=>seek(t,play),{once:true});return}",""" if(pendingSeek){v.removeEventListener('loadedmetadata',pendingSeek);pendingSeek=null}
 if(v.readyState<1){pendingSeek=()=>seek(t,play);v.addEventListener('loadedmetadata',pendingSeek,{once:true});return}
 if(!play)v.pause()""")
change("query.placeholder=k===1?","document.querySelector('#quick .jump').hidden=k===2;query.placeholder=k===1?")
change(' @media(max-width:560px){' if ' @media(max-width:560px){' in html else '@media(max-width:560px){','@media(max-width:560px){')
change('id(\'galleryOpen\').onclick=',"split.setAttribute('aria-valuetext','仪式兜帽 48%');id('galleryOpen').onclick=")
change("if(term&&!sample.includes(term)||name&&!cast.some(n=>n.includes(name)))", "if(term&&!sample.includes(term)||name&&!cast.some(n=>n.includes(name)))")
change('changeTab(0);requestAnimationFrame(step);',"""changeTab(0);
const jump=Number((location.hash.match(/^#shot-(\\d{1,2})$/)||[])[1]);
if(jump>0&&jump<=data.shots.length)seek(data.shots[jump-1].a,false);
requestAnimationFrame(step);""")
Path('review.html').write_text(html)
