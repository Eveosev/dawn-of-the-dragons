from pathlib import Path
p=Path('make_review.py')
s=p.read_text().replace("prev/mix004.jpg","prev/poster.jpg")
p.write_text(s)
p=Path('review.html')
s=p.read_text()
s=s.replace('background:#ffe1ac}', 'background:#ffe1ac;color:var(--inkgold)}')
s=s.replace('.talk{display:block}', '''.snd{display:flex;gap:4px;align-items:center;position:relative;border-top:1px solid #2d3032}
.snd .talk{width:calc(100% - 52px);flex:1;border:0;padding-right:0}.snd .listen{flex:none;margin-right:9px;border:1px solid #44494b;border-radius:4px;padding:4px 8px;font-size:13px;color:var(--jade);min-width:46px;min-height:42px}.snd .listen[aria-pressed="true"]{background:var(--jade);color:#121a19}
.talk{display:block}''')
s=s.replace(' .control button[aria-pressed=true]',' .control button#repeat[aria-pressed=true]')
s=s.replace('<a href="角色资产库/造型室 · 四龙.mp4" target="_blank">四龙造型展示</a>','<a href="角色资产库/造型室 · 四龙.mp4" target="_blank">四龙造型展示</a><a href="角色资产库/角色复用指南.md" target="_blank">角色复用指南</a>')
s=s.replace('<div id="list"></div>', '<div class="note" id="tip" hidden>点台词定位正片。点“试听”单独听这句对白。</div><div id="list"></div><p class="note" role="status" id="warn" hidden></p>')
s=s.replace('<p id="note"></p><p id="words"></p>', '<p id="note"></p><p id="words"></p>')
s=s.replace('function seek(t,play=true){','''const audition=new Audio();
let listenBtn=null;
function stopVoice(){
 audition.pause()
 if(listenBtn){listenBtn.textContent='试听';listenBtn.setAttribute('aria-pressed','false');listenBtn=null}
}
function listen(item,btn){
 const same=btn===listenBtn;
 stopVoice();if(same)return;
 v.pause();id('warn').hidden=true;
 listenBtn=btn;btn.textContent='停止';btn.setAttribute('aria-pressed','true');
 audition.src='制作资料/单句对白/'+pad(item.id)+'.wav';
 audition.play().catch(e=>{if(e.name!=='AbortError'){stopVoice();id('warn').textContent='无法读取这条录音，请保留制作资料下的单句对白文件夹。';id('warn').hidden=false}});
}
audition.onended=stopVoice;
v.addEventListener('play',stopVoice);
function seek(t,play=true){
 stopVoice();''')
s=s.replace("list.replaceChildren();rows=[];prevLine=-1;","stopVoice();id('warn').hidden=true;list.replaceChildren();rows=[];prevLine=-1;")
s=s.replace("rows.push(r);list.append(r)",'''rows.push(r);
  if(tab===1){
    const row=document.createElement('div'),btn=document.createElement('button');
    row.className='snd';btn.className='listen';btn.textContent='试听';
    btn.setAttribute('aria-pressed','false');btn.setAttribute('aria-label','试听第 '+item.id+' 句，'+item.name);
    btn.onclick=()=>listen(item,btn);row.append(r,btn);list.append(row)
  }else list.append(r)''')
s=s.replace("const y=r.offsetTop-list.offsetTop;", "const y=r.getBoundingClientRect().top-list.getBoundingClientRect().top+list.scrollTop;")
s=s.replace("tab=k;playing=-1;query.value='';locked=null;", "tab=k;playing=-1;query.value='';id('tip').hidden=k!==1;")
s=s.replace("loop=false;id('repeat').setAttribute", "loop=false;locked=null;id('repeat').setAttribute")
s=s.replace("if(e.target!==document.body)return;",'''if(![document.body,v].includes(e.target)&&e.target.tagName!=='BUTTON')return;
 if(e.target!==document.body&&e.key===' ')return;''')
s=s.replace("Math.max(0,v.currentTime+(e.key==='ArrowRight'?1:-1)/24)","Math.max(0,(Math.floor(v.currentTime*24+.002)+(e.key==='ArrowRight'?1:-1))/24)")
s=s.replace("document.addEventListener('keydown',e=>{", "document.addEventListener('keydown',e=>{\n if(e.ctrlKey||e.altKey||e.metaKey||e.shiftKey)return;")
p.write_text(s)
