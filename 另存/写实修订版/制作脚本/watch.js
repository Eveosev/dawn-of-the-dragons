const get=id=>document.getElementById(id),v=get('screen'),pad=(n,k=2)=>String(n).padStart(k,'0');
let ep=3, film, active=-1, selected=1, pending=null, stop=0, details='', lastClock='';
const display=f=>[Math.floor((f-1)/1440),Math.floor((f-1)/24)%60,(f-1)%24].map(n=>pad(n)).join(':');
const frame=f=>Math.max(1,Math.min(film.shots.at(-1).b,Math.round(f)));
const find=(f,sh=film)=>sh.shots.find(x=>x.a<=f&&x.b>=f);
const sourceFrame=(f,s=find(f))=>s.start+(f-s.a);
const picture=(s,f)=>'审片/镜头/'+s.ep+'-'+pad(f,4)+'.jpg';
const sourceCut=(f,k)=>shows[k].shots.find(s=>s.start<=f&&s.start+s.b-s.a>=f);
function setTitle(){
 document.title='巨龙的黎明 · '+film.label+' · 审片';
 get('hd').href=film.url;get('uhd').href=film.uhd;get('source').href=film.blend;
 document.querySelectorAll('#tabs button').forEach(btn=>btn.setAttribute('aria-pressed',btn.dataset.k==ep));
}
function jumpToSource(n,k=ep,auto=false,scroll=false){
 let s=sourceCut(n,k);
 if(!s&&k==3){k=2;s=sourceCut(n,k);}
 if(!s)return;
 openFilm(k,s.a+n-s.start,auto);
 if(scroll)get('theater').scrollIntoView({block:'start'});
}
function anchorLink(name,action){
 const a=document.createElement('a');a.textContent=name;a.href='#';
 a.addEventListener('click',e=>{e.preventDefault();action();});
 return a;
}
function listActive(){
 const box=get('shots');
 for(const btn of box.querySelectorAll('button')){
  const on=Number(btn.dataset.shot)===active;
  btn.setAttribute('aria-current',on);
  if(on){
    const r=btn.getBoundingClientRect(),b=box.getBoundingClientRect();
    if(r.top<b.top||r.bottom>b.bottom)box.scrollTop+=r.top-b.top-(b.height-r.height)/2;
  }
 }
}
function renderList(){
 const box=get('shots');box.replaceChildren();
 const q=get('filter').value.trim().toLowerCase();
 let count=0;
 for(const s of film.shots){
  const str=[s.name,s.who,s.part,s.story,s.flag].join(' ').toLowerCase();
  if(q&&!(/^\d+$/.test(q)?s.n===Number(q):str.includes(q)))continue;
  count++;
  const b=document.createElement('button');b.dataset.shot=s.n;
  const im=new Image();im.loading='lazy';im.alt='';im.src=picture(s,s.mid);
  const desc=document.createElement('span'),head=document.createElement('b'),stamp=document.createElement('small');
  head.textContent=pad(s.n)+'　'+s.name;
  stamp.textContent=display(s.a)+'　'+(s.b-s.a+1)+' 帧';
  desc.append(head,stamp);b.append(im,desc);
  b.onclick=()=>seek(s.a,!v.paused);box.append(b);
 }
 if(!count){
   const p=document.createElement('p');p.textContent='未找到镜头，请试试人物名或镜号。';box.append(p);
 }
 get('nshots').textContent=count+' 镜'+(q?' / '+film.shots.length:'');
 listActive();
}
function nearestStill(s,n){
 return paired[s.ep].filter(x=>s.keys[0]<=x.f&&x.f<=s.keys[2])
 .reduce((hit,x)=>!hit||Math.abs(n-x.f)<Math.abs(n-hit.f)?x:hit,null);
}
function renderShot(s){
 get('now').textContent=s.part+'　 /　第 '+s.n+' 镜　 /　工程 '+s.start+'–'+(s.start+s.b-s.a)+' 帧';
 get('shotname').textContent=s.name;get('story').textContent=s.story;
 get('changes').textContent=s.note;
 const near=get('near');near.replaceChildren();
 const ref=nearestStill(s,sourceFrame(selected,s));
 if(ref){
  const link=document.createElement('a');link.id='pairedShot';link.target='_blank';link.rel='noopener';
  near.append(link);
 }
 if(ep===3)near.append(anchorLink('在第二集定位此帧 ↗',()=>jumpToSource(sourceFrame(selected),2)));
 else if(ep===2){
  const excerpt=shows[3].shots.find(x=>x.n===s.n);
  if(excerpt)near.append(anchorLink('在试镜中定位 ↗',()=>{
   const start=excerpt.start,end=start+excerpt.b-excerpt.a;
   jumpToSource(Math.max(start,Math.min(end,sourceFrame(selected))),3);
  }));
 }
 const strip=get('stillStrip');strip.replaceChildren();
 s.keys.forEach((n,i)=>{
  const b=document.createElement('button'),img=new Image();
  img.src=picture(s,n);img.alt=s.name;
  const lab=['首帧','中帧','末帧'][i];
  b.append(img,document.createTextNode(lab+'　'+n));b.title='在正片中查看第 '+n+' 帧';
  b.onclick=()=>jumpToSource(n,s.ep,false,true);strip.append(b);
 });
 listActive();
}
function sync(f){
 selected=frame(f);
 const s=find(selected);if(!s)return;
 const origin=sourceFrame(selected,s),txt=display(selected);
 const scrub=get('playhead');
 if(!dragging){
   scrub.value=selected;
   scrub.setAttribute('aria-valuetext',txt+' 工程第 '+origin+' 帧');
 }
 if(txt!==lastClock){get('clock').textContent=txt;lastClock=txt;}
 if(document.activeElement!==get('frame'))get('frame').value=origin;
 const label=(ep===3?'试镜 '+selected+'　/　':'')+'工程第 '+origin+' 帧　·　24 fps';
 if(details!==label){get('which').textContent=label;details=label;}
 if(active!==s.n){active=s.n;renderShot(s);}
 const pairLink=get('pairedShot');
 if(pairLink){
  const ref=nearestStill(s,origin);
  if(Number(pairLink.dataset.frame)!==ref.f){
   pairLink.dataset.frame=ref.f;
   pairLink.href='风格对照.html#'+s.ep+'-'+ref.f;
   pairLink.textContent='对照第 '+ref.f+' 帧 ↗';
  }
 }
}
function update(){
 if(pending!==null)return;
 if(stop>0&&v.currentTime>=stop/24){const last=stop;stop=0;seek(last,false);return;}
 sync(Math.floor(24*v.currentTime+.0001)+1);
}
function play(){
 const p=v.play();if(p)p.catch(()=>{});
}
function seek(f,auto=false){
 stop=0;const n=frame(f);sync(n);
 if(v.readyState===0){
   pending={f:n,auto};return;
 }
 pending=null;
 if(!auto)v.pause();
 v.currentTime=(n-1+(auto ? .012 : .40))/24;
 if(auto)play();
}
function openFilm(k,f=1,auto=false){
 if(film&&k===ep){seek(f,auto);return;}
 ep=k;film=shows[ep];active=-1;stop=0;dragging=false;get('playhead').max=film.shots.at(-1).b;
 v.pause();pending={f,auto};
 get('filter').value='';get('error').hidden=true;
 v.poster=film.poster;v.src=film.url;v.load();
 voice.pause();voice.removeAttribute('src');voice.load();
 get('q').value='';get('announcer').textContent='';
 setTitle();renderList();dialogueList();
 const marks=get('marks');marks.replaceChildren();
 for(const n of film.key){
  const s=sourceCut(n,ep),btn=document.createElement('button'),number=document.createElement('span');
  number.textContent=n;
  const label=paired[s.ep].find(x=>x.f===n)?.name||s.name;
  btn.append(number,document.createTextNode(label));
  btn.onclick=()=>jumpToSource(n,ep,false,true);marks.append(btn);
 }
 sync(f);
}
v.onloadedmetadata=()=>{
 const t=pending;pending=null;v.playbackRate=Number(get('speed').value);
 if(t){const end=stop;seek(t.f,t.auto);stop=end;}
};
v.onerror=()=>{
 const a=get('error');a.textContent='浏览器未能载入本地视频。请用下方视频链接在本机播放器打开，并确认两集文件夹和本页放在一起。';a.hidden=false;
};
v.addEventListener('timeupdate',update);v.addEventListener('seeked',update);
if(v.requestVideoFrameCallback){
 const cb=(now,m)=>{
  if(!v.paused&&pending===null&&!v.seeking){
   const n=Math.round(m.mediaTime*24)+1;
   if(stop>0&&n>=stop)seek(stop,false);
   else sync(n);
  }
  v.requestVideoFrameCallback(cb);
 };
 v.requestVideoFrameCallback(cb);
}
get('back').onclick=()=>seek(selected-1);get('forth').onclick=()=>seek(selected+1);
get('speed').onchange=e=>v.playbackRate=Number(e.target.value);
get('frameForm').onsubmit=e=>{e.preventDefault();const n=Number(get('frame').value);get('frame').blur();jumpToSource(n);};
get('filter').oninput=renderList;
get('run').onclick=()=>jumpToSource(4503,3,true,true);
get('dialog').onclick=()=>{jumpToSource(3937,2,true,true);stop=6720;};
document.querySelectorAll('#tabs button').forEach(b=>b.onclick=()=>openFilm(Number(b.dataset.k)));
document.querySelectorAll('[data-spot]').forEach(b=>b.onclick=()=>jumpToSource(Number(b.dataset.spot),3,false,true));
document.addEventListener('keydown',e=>{
 if(e.ctrlKey||e.altKey||e.metaKey||['INPUT','SELECT','TEXTAREA'].includes(e.target.tagName))return;
 if(e.key===','||e.key==='.'){e.preventDefault();seek(selected+(e.key===','?-1:1));}
});
const voice=get('voice');
voice.onplay=()=>v.pause();
v.onplay=()=>voice.pause();
function dialogueList(){
 const block=get('lines'),q=get('q').value.trim();
 block.replaceChildren();
 get('talkLabel').textContent=ep===3?'对白复听　/　7 句重点对白':'对白复听　/　'+cues[ep].length+' 条录音';
 for(const row of cues[ep]){
  if(q&&!([row.name,row.words,pad(row.id)].some(text=>text.includes(q))))continue;
  const item=document.createElement('article'),time=document.createElement('time'),speaker=document.createElement('strong'),words=document.createElement('p');
  const listen=document.createElement('button'),clip=document.createElement('button');
  const s=sourceCut(row.f,ep);if(!s)continue;
  const first=s.a+row.f-s.start;
  time.textContent=display(first);speaker.textContent=pad(row.id)+'　'+row.name;words.textContent=row.words;
  listen.textContent='听原声';clip.textContent='看片段';
  listen.onclick=()=>{
    v.pause();voice.pause();voice.src=row.url;voice.load();
    get('announcer').textContent=pad(row.id)+'　'+row.name;
    block.querySelectorAll('article').forEach(x=>x.setAttribute('aria-current',x===item));
    voice.play().catch(()=>{});
  };
  clip.onclick=()=>{
    voice.pause();seek(first-6,true);stop=Math.min(film.shots.at(-1).b,first+row.end-row.f+5);
    get('theater').scrollIntoView({block:'start'});
  };
  item.append(time,speaker,words,listen,clip);block.append(item);
 }
 if(!block.children.length)block.textContent='没有匹配的台词。';
}
get('q').oninput=dialogueList;

// Keep the subtitle area unobstructed while comparing individual frames.
let dragging=false, floating=false;
const scrub=get('playhead');
function transport(){
 const word=v.paused?'播放':'暂停';
 get('playtoggle').textContent=(v.paused?'▶ ':'Ⅱ ')+word;
 get('playtoggle').setAttribute('aria-label',word);
}
function setOverlay(){
 v.controls=floating||document.fullscreenElement===v||!!v.webkitDisplayingFullscreen;
 get('overlay').setAttribute('aria-pressed',String(floating));
 get('overlay').textContent=floating?'隐藏浮层':'显示浮层';
}
function togglePlayback(){
 if(v.paused)play();else v.pause();
}
setOverlay();
get('overlay').onclick=()=>{floating=!floating;setOverlay();};
get('playtoggle').onclick=togglePlayback;
v.addEventListener('click',()=>{if(!v.controls)togglePlayback();});
v.addEventListener('play',transport);v.addEventListener('pause',transport);
scrub.onpointerdown=()=>{dragging=true;v.pause();};
scrub.oninput=()=>{seek(Number(scrub.value));};
function releaseDrag(){
 if(!dragging)return;
 dragging=false;seek(Number(scrub.value));
}
scrub.addEventListener('change',releaseDrag);
scrub.addEventListener('lostpointercapture',releaseDrag);
scrub.addEventListener('pointercancel',releaseDrag);
get('wide').onclick=()=>{
 if(v.requestFullscreen&&document.fullscreenEnabled){
  v.controls=true;v.requestFullscreen().catch(()=>setOverlay());
 }else if(v.webkitEnterFullscreen)v.webkitEnterFullscreen();
 else {floating=true;setOverlay();}
};
document.addEventListener('fullscreenchange',setOverlay);
v.addEventListener('webkitendfullscreen',setOverlay);
document.addEventListener('keydown',e=>{
 if(e.code!=='Space'||e.repeat||e.metaKey||e.ctrlKey||e.altKey||e.target!==document.body)return;
 if(get('theater').getBoundingClientRect().bottom>0){e.preventDefault();togglePlayback();}
});
function initial(){
 const [k,n]=location.hash.slice(1).split('/').map(Number);
 if([1,2,3].includes(k))openFilm(k,Number.isInteger(n)?Math.min(Math.max(1,n),shows[k].shots.at(-1).b):1);
 else openFilm(3);
}
window.onhashchange=initial;
initial();
