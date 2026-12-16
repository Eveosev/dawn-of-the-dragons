from board import *
def watch():
 ds=read(assets/'镜头复核.csv')
 movies={}
 for k in (1,2,3):
  ep=min(k,2)
  shots=[]
  for r in ds:
   if int(r['集别'])!=ep:continue
   a,b,m,j=[int(r[key]) for key in ['首帧','末帧','中帧','镜号']]
   offset=0;first=a;last=b
   if k==3:
    for start,end in sample:
     if start<=b and end>=a:
      first=max(a,start);last=min(b,end);offset-=start-1;break
     offset+=end-start+1
    else:continue
   shots.append(dict(n=j,name=r['镜名'],part=r['章节'],ep=ep,a=first+offset,b=last+offset,
       start=first,mid=m,keys=[a,m,b],note=r['复核重点'],who=r['角色'],flag=r['关联项'],story=r['调度']))
  assert [s['a']for s in shots]==[1]+[s['b']+1 for s in shots[:-1]]
  assert shots[-1]['b']==(768 if k==3 else 7200)
  assert len(shots)==(0,60,95,13)[k]
  movies[k]=dict(shots=shots,poster='审片/'+still(ep,[0,1450,4185,5577][k]),url=address(movie(k,'1080p')),
     uhd=address(movie(k)),blend=address(release(ep)/(epname[ep]+'.blend')),label=['','独归者','世界之树下','萨尔的左掌'][k],
     key=[0,[169,742,1450,3287,5491,6194],[1071,2400,2708,4185,4519,5524,5577,6152,6386],[4519,4591,4690,5511,5524,5577,5646,6093,6386]][k])
 lines={}
 for k in (1,2):
  lines[k]=[dict(id=int(r['录音号']),name=r['声部'],words=r['台词'],f=round(float(r['起声秒'])*24)+1,end=int(np.ceil(float(r['声音结束秒'])*24)),url=address(kit(k).parent/'单句对白'/Path(r['录音相对路径']).name)) for r in cues(k)]
 lines[3]=[x for x in lines[2] if x['id'] in (36,37,45,46,50,52,53)]
 assert [len(lines[k]) for k in (1,2,3)]==[42,58,7]
 numbers={str(k):[dict(f=f,name=n) for f,n,_ in pairs[k] if all((assets/still(k,f,v)).is_file()for v in (False,True))] for k in (1,2)}
 notes=[
  (5511,'翻腕','伊瑟拉向左倾掌，转动由前臂带起。传土时腕部弯折最大约 30.5°。'),
  (5524,'离手','泥土滑过小指侧掌缘。镜头改到掌心一侧，两手的轮廓在落土时分开。'),
  (5481,'比例','相对而坐时拉远机位，减少近手放大。萨尔双手同步缩至原比例的 91.1%。'),
  (5577,'承托','补回原镜头隐藏的左掌与护腕。试镜第 337 帧可以看到掌面对土堆的支撑。'),
  (6386,'受重与握紧','135 块土分批落下，指节下沉后收拢。拇指最后从外侧扣上。'),
  (4519,'触肩与起身','指尖分次贴肩，萨尔稍后抬头。起身时脚掌先落稳，念珠与衣物随后停住。'),
  (6093,'口型与剪辑','按原声重调 7 句的起落、闭口和停顿。试镜三处连接用直接切换，保留正片原节奏。')]
 cards=''.join(f'<button class="card" data-spot="{f}"><b>0{j}　{n}</b><span>{t}</span><small>第二集　第 {f} 帧　↗</small></button>'for j,(f,n,t) in enumerate(notes,1))
 posters=''.join(f'<a href="{address(q)}" target="_blank" rel="noopener"><img src="审片/{still(k,f)}" alt="" loading="lazy"><span>{name}　↗</span></a>' for k,f,name in [(1,1450,'诺兹多姆'),(1,1548,'青铜日晷'),(1,5491,'同一双眼'),(2,1071,'诺兹多姆'),(2,1319,'卡雷苟斯'),(2,2400,'阿莱克丝塔萨'),(2,4185,'萤火'),(2,5577,'左掌'),(2,6152,'释然'),(1,169,'兹里昂')] for q in [assets/f'{k}-{f:04}-4K.jpg'])
 body='''<nav id="tabs">
 <button data-k="1">第一集　独归者 <small>05:00</small></button>
 <button data-k="2">第二集　世界之树下 <small>05:00</small></button>
 <button data-k="3">试镜　萨尔的左掌 <small>00:32</small></button>
 <a href="风格对照.html" target="_blank" rel="noopener">%%COUNT%% 组风格对照　↗</a></nav>
 <main id="theater">
 <div class="movie"><video id="screen" aria-label="审片播放器" playsinline controls preload="metadata"></video>
 <div class="transport">
 <button id="playtoggle" aria-label="播放" title="播放或暂停">▶ 播放</button>
 <input type="range" id="playhead" aria-label="播放进度" min="1" max="768" value="1" step="1">
 <button id="overlay" aria-pressed="false" title="显示浏览器的音量、全屏和播放控件">显示浮层</button>
 <button id="wide" aria-label="全屏" title="全屏">全屏</button></div>
 <div class="controls">
 <output id="clock" title="分、秒、帧"></output>
 <button id="back" title="上一帧（逗号键）">−1 帧</button><button id="forth" title="下一帧（句号键）">+1 帧</button>
 <select id="speed" aria-label="播放速度"><option value=".25">0.25 倍</option><option value=".5">0.5 倍</option><option value="1" selected>原速</option><option value="1.5">1.5 倍</option></select>
 <form id="frameForm"><label for="frame">工程帧</label><input id="frame" autocomplete="off" inputmode="numeric" type="number" min="1" max="7200" required><button>定位</button></form>
 </div>
 <div class="files"><span id="which"></span><a id="hd" target="_blank" rel="noopener">1080p 审片 ↗</a><a id="uhd" target="_blank" rel="noopener">4K 原片 ↗</a><a id="source" download>Blender 工程 ↓</a></div>
 <p id="error" hidden></p></div>
 <aside><div class="search"><strong id="nshots"></strong><input id="filter" type="search" placeholder="搜索镜号、镜名、角色" aria-label="筛选镜头"></div><div id="shots" tabindex="0"></div></aside></main>
 <section class="activity"><div class="note">
 <div class="kicker" id="now"></div><h2 id="shotname"></h2>
 <p id="story"></p><p id="changes"></p>
 <div id="near"></div></div>
 <div class="strip" id="stillStrip"></div></section>
 <div class="toolbar marks" id="marks"></div>
 <details class="dialogues"><summary id="talkLabel">对白复听</summary>
 <div class="listen"><input type="search" id="q" aria-label="筛选台词" placeholder="搜索角色或台词"><span id="announcer" aria-live="polite"></span><audio id="voice" controls preload="none" aria-label="本句原声"></audio></div>
 <div id="lines"></div></details>
 <section class="lower"><div class="line"><h2>萨尔的左掌</h2><div class="toolbar"><button id="run">从触肩开始播放</button><button id="dialog">连看林间对戏</button><a href="第二集/林间对戏%20·%20连续审片%201080p.mp4" target="_blank" rel="noopener">连续选段 01:56 ↗</a></div></div>
 <p class="desc">选中下列任意一项，可在试镜中定位对应帧。试镜由原片四段组成，整集另保留前后反应镜头。</p>
 <div class="cards">'''+cards+'''</div></section>
 <section class="lower"><div class="line"><h2>4K 静帧</h2><a href="风格对照.html" target="_blank" rel="noopener">原美术概念与同帧对照 ↗</a></div>
 <div class="stills">'''+posters+'''</div></section>
 <section class="lower"><h2>制作记录</h2><div class="links">
 <a href="审片/镜头复核.csv" download>155 镜复核表</a><a href="审片/对白核对.csv" download>100 句对白核对</a>
 <a href="审片/传土逐帧.csv" download>交接动作逐帧数据</a>
 <a href="审片/试镜帧号.csv" download>13 镜试镜帧号</a>
 <a href="修订说明.md">修订说明与重渲染</a>
 <a href="审片/校验记录.json">技术校验记录</a></div>
 <p class="footnote">默认播放 1080p 审片文件。时间按照每秒 24 帧显示，工程从第 1 帧起算。浏览器浮层默认隐藏，可在画面下方开启。暂停后按英文逗号或句号可前后逐帧查看，精确构图以 Blender 工程为准。</p></section>'''
 script='const shows='+jsondata(movies)+', paired='+jsondata(numbers)+', cues='+jsondata(lines)+';\n'+(here/'watch.js').read_text()
 body=body.replace('%%COUNT%%',str(sum(len(group) for group in numbers.values())))
 page('审片.html','本地审片',(here/'watch.css').read_text(),body,script)
if __name__=='__main__':watch()
