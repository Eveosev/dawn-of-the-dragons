from pathlib import Path
import re
p=Path('review_base.html')
s=p.read_text().replace('href="龙族造型对照.jpg" target="_blank">造型对照','id="galleryOpen" href="龙族造型对照.jpg" target="_blank">造型对照').replace('四龙造型展示</a>','四龙造型展示</a><a href="龙族造型对照.jpg" id="galleryBottom" target="_blank">角色设定图</a>')
s=s.replace('</style>', '''#folio{width:min(95vw,1460px);max-height:96dvh;padding:0 22px 18px;border:1px solid #454743;border-radius:10px;background:#11171d;color:var(--ink);overflow:auto}
#folio::backdrop{background:rgba(3,8,13,.87)}
#folio header,#folio .legend,#artTabs{display:flex;align-items:center;gap:10px}
#folio header,#folio .legend{justify-content:space-between;padding:14px 0 12px}
#folio h2{font-size:22px;letter-spacing:.09em}
#folio .legend{padding-bottom:0;color:var(--dim);font-size:14px;flex-wrap:wrap}
#folio .legend a{color:var(--sand);white-space:nowrap}
#folio button{border:1px solid #424848;border-radius:5px;padding:7px 14px}
#artTabs{gap:6px;flex-wrap:wrap;margin-bottom:15px}
#artTabs button[aria-pressed=true]{color:#10191d;background:var(--sand);border-color:var(--sand)}
#board{background:#0b151c;width:100%;display:grid;place-items:center}
#artSingle{display:block;max-width:100%;max-height:calc(95dvh - 215px);object-fit:contain}
#delta{position:relative;--ratio:38%;width:min(100%,calc((95dvh - 208px) * 1.777777));aspect-ratio:16/9;overflow:hidden;touch-action:pan-y}
#delta img{position:absolute;width:200.78125%;max-width:none;height:100%;top:0;left:0;pointer-events:none;user-select:none}
#delta #secondLook{left:-100.78125%}
#prior{position:absolute;inset:0;clip-path:inset(0 calc(100% - var(--ratio)) 0 0)}
#delta span{position:absolute;top:16px;padding:5px 13px;color:#fff;font-size:14px;letter-spacing:.12em;background:rgba(5,10,15,.79);border-radius:4px}
#delta .v1{left:17px}#delta .v2{right:17px}
#divider{position:absolute;top:0;bottom:0;left:var(--ratio);width:2px;transform:translateX(-50%);background:var(--sand);box-shadow:0 0 6px #0005}
#divider::after{content:'‹  ›';display:grid;place-items:center;white-space:pre;position:absolute;top:50%;left:50%;transform:translate(-50%,-50%);font:600 22px/1 Arial;width:41px;height:41px;background:#13212aea;border-radius:50%;color:var(--sand);border:2px solid var(--sand)}
#split{position:absolute;inset:0;width:100%;height:100%;margin:0;padding:0;opacity:0;cursor:ew-resize}
#delta:focus-within{outline:2px solid var(--sand);outline-offset:-2px}
body:has(#folio[open]){overflow:hidden}
@media(max-width:1120px){body>header nav a#galleryOpen{display:block}}
@media(max-width:560px){body>header nav a#galleryOpen{display:none}#folio{padding:0 10px 12px}#folio button{font-size:13px;padding:8px 9px}#delta span{top:6px;font-size:11px;padding:2px 8px}#delta .v1{left:6px}#delta .v2{right:6px}#divider::after{width:27px;height:27px;font-size:17px}#artSingle{max-height:none}#folio h2{font-size:19px}}
@media(max-height:530px){#delta{width:100%}#artSingle{max-height:none}}
</style>''')
s=s.replace('<script>','''<dialog id="folio" aria-labelledby="artTitle">
<header><h2 id="artTitle">角色设定与造型对照</h2><button id="artClose">关闭</button></header>
<div id="artTabs" role="group" aria-label="选择设定图"></div>
<div id="board">
<div id="delta">
<img id="secondLook" alt="第二版" src="制作资料/第12镜 · 造型前后.jpg">
<div id="prior"><img alt="第一版" src="制作资料/第12镜 · 造型前后.jpg"></div>
<span class="v1">第一版</span><span class="v2">第二版</span>
<div id="divider" aria-hidden="true"></div>
<input type="range" min="0" max="100" value="38" id="split" aria-label="第一版画面占比">
</div>
<img id="artSingle" alt="" hidden>
</div>
<div class="legend"><span id="artInfo"></span><a id="artFull" target="_blank" rel="noopener">打开原图 ↗</a></div>
</dialog>
<script>''')
s=s.replace('changeTab(0);requestAnimationFrame(step);','''const gallery=id('folio'),artTabs=id('artTabs'),delta=id('delta'),split=id('split');
const artworks=[['第 12 镜','制作资料/第12镜 · 造型前后.jpg','拖动分界线，比较同一机位下的眉骨、长吻和肩甲。'],['四龙定妆','龙族造型对照.jpg','三头青铜龙与一头红龙试作。'],...['N 诺兹多姆','T 提克','Z 兹里昂','D 永恒之影','R 焰帆'].map(t=>[t.slice(2),'角色资产库/角色设定/'+t+'.jpg',t.slice(2)+'　·　侧面、头部、正面、后侧、飞行俯视'])];
function displayArt(n){
 const [label,src,note]=artworks[n];delta.hidden=n!==0;id('artSingle').hidden=n===0;
 id('artInfo').textContent=note;id('artFull').href=src;
 if(n){id('artSingle').src=src;id('artSingle').alt=label}
 Array.from(artTabs.children).forEach((btn,i)=>btn.setAttribute('aria-pressed',String(i===n)));
}
artworks.forEach(([name],j)=>{let btn=document.createElement('button');btn.textContent=name;btn.onclick=()=>displayArt(j);artTabs.append(btn)});
function inspectArt(e){
 if(!gallery.showModal)return;
 e.preventDefault();stopVoice();v.pause();
 displayArt(tab===2?Math.max(0,artworks.findIndex(a=>a[0]===clips()[playing]?.name)):0);
 gallery.showModal();
}
id('galleryOpen').onclick=id('galleryBottom').onclick=inspectArt;
id('artClose').onclick=()=>gallery.close();
gallery.addEventListener('click',e=>{if(e.target===gallery){const b=gallery.getBoundingClientRect();if(e.x<b.left||e.x>b.right||e.y<b.top||e.y>b.bottom)gallery.close()}});
split.oninput=()=>{delta.style.setProperty('--ratio',split.value+'%');split.setAttribute('aria-valuetext','第一版 '+split.value+'%')};
changeTab(0);requestAnimationFrame(step);''')
s=s.replace("if(e.ctrlKey||e.altKey", "if(id('folio').open)return;\n if(e.ctrlKey||e.altKey")
Path('review.html').write_text(s)
