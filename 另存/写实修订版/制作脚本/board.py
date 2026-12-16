"""Produce the local, network-independent review documents. All stills are camera renders from the two projects."""
from continuity import *
from urllib.parse import quote
def address(p):return quote(str(p.relative_to(out)),safe='/')
def page(name,view,style,body,script):
 path=out/name
 path.write_text('''<!doctype html>
<html lang="zh-Hans"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>巨龙的黎明 · '''+view+'''</title><style>'''+(here/'base.css').read_text()+'\n'+style+'''</style></head>
<body><div class="wrap"><header><div class="sigil" aria-hidden="true"><i></i></div><div class="mast"><h1>巨龙的黎明</h1><span>DAWN OF THE DRAGONS</span></div>
<div class="headnote">写实修订版　/　'''+view+'''</div></header>'''+body+'''
<footer><span>巨龙的黎明　·　非官方三维动画</span><span>《龙王的职责》楔子改编　 /　24 FPS</span></footer></div>
<script>'''+script+'''</script></body></html>''')
def jsondata(obj):return json.dumps(obj,ensure_ascii=False,separators=(',',':')).replace('</','<\\/')
def comp():
 items=[]
 for k in [1,2]:
  for f,label,text in pairs[k]:
   if not all((assets/still(k,f,v)).is_file() for v in [True,False]):continue
   archive=assets/f'原返修截图/{f}.jpg'
   large=assets/f'{k}-{f:04}-4K.jpg'
   items.append(dict(ep=k,f=f,id=f'{k}-{f}',name=label,text=text,time=tc(f),feedback=address(archive) if k==2 and archive.is_file() else '',before='审片/'+still(k,f,False),after='审片/'+still(k,f),high=address(large)if large.exists()else ''))
 actors=[(1071,'诺兹多姆',45),(2400,'阿莱克丝塔萨',38),(4185,'伊瑟拉',34),(1319,'卡雷苟斯',62),(6152,'萨尔',55)]
 portraits=''.join(f'<a class="face" href="#2-{f}" style="--face:{x}%"><img alt="{n}" src="审片/{still(2,f)}"><label>{n}</label></a>'for f,n,x in actors)
 data='const frames='+jsondata(items)+';\n'
 style=(here/'pair.css').read_text()
 body='''<section class="faces" aria-label="角色近景">'''+portraits+'''</section>
 <div class="source"><span>选取上方人物，查看本次修订的面部和服饰。</span><details><summary>查看第二集原美术概念</summary><a href="审片/新版美术概念.png" target="_blank" rel="noopener"><img alt="第二集原美术概念" src="审片/新版美术概念.png" loading="lazy"></a></details></div>
 <section id="compare"><div class="line">
 <div><div class="kicker" id="loc"></div><h2 id="head"></h2></div><div class="toolbar">
 <button aria-label="上一组" id="prev">‹</button><select id="index" aria-label="选择对照帧"></select><button aria-label="下一组" id="next">›</button>
 <button id="toggle" aria-pressed="false">滑动叠看</button></div></div>
 <div class="pair" id="pair">
 <figure class="after"><img id="after" alt="修订工程同帧画面"><figcaption>修订版</figcaption></figure>
 <figure class="before"><img id="before" alt="原工程同帧画面"><figcaption>原版</figcaption></figure>
 <div class="seam"></div><input aria-label="调整原版和修订版分界" id="split" type="range" min="0" max="100" value="50"></div>
 <div class="line under"><p id="caption" aria-live="polite"></p><div class="toolbar"><a id="archive" target="_blank" rel="noopener" hidden>原反馈截图 ↗</a><a id="viewframe" target="_blank" rel="noopener">在正片查看 ↗</a><a id="base" target="_blank" rel="noopener">原版静帧 ↗</a><a id="large" target="_blank" rel="noopener">修订静帧 ↗</a></div></div>
 </section><nav class="picks" id="picks" aria-label="全部对比镜头"></nav>
 <p class="footnote">%%COUNT%% 组画面均由原工程和修订工程在相同帧号分别渲染，统一为 1600 × 900，未叠加字幕和片名。部分镜头重新取景，建议并排比较。高分辨率静帧另以 3840 × 2160 渲染。带有“原反馈截图”链接的镜头可另看旧试镜撤下前的截图。</p>'''
 body=body.replace('%%COUNT%%',str(len(items)))
 page('风格对照.html','风格对照',style,body,data+(here/'pair.js').read_text())
if __name__=='__main__':comp()
