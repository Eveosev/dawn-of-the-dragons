const el=id=>document.getElementById(id);
let current=frames.findIndex(x=>x.id==='2-4185');
const episodes=['','第一集','第二集'];
for(const [i,x] of frames.entries()){
 const o=document.createElement('option');o.value=i;o.textContent=episodes[x.ep]+' · '+x.name;
 el('index').append(o);
 const a=document.createElement('a');a.href='#'+x.id;
 const img=new Image();img.alt='';img.loading='lazy';img.src=x.after;
 a.append(img,document.createTextNode('0'+x.ep+' / '+x.name));el('picks').append(a);
}
function show(focus){
 const n=frames.findIndex(x=>x.id===location.hash.slice(1));
 if(n!==-1)current=n;
 const f=frames[current];
 el('loc').textContent=episodes[f.ep]+'　 /　'+f.time+'　 /　第 '+f.f+' 帧';
 el('head').textContent=f.name;el('caption').textContent=f.text;el('index').value=current;
 el('before').src=f.before;el('after').src=f.after;
 el('archive').hidden=!f.feedback;
 if(f.feedback)el('archive').href=f.feedback;else el('archive').removeAttribute('href');
 el('viewframe').href='审片.html#'+f.ep+'/'+f.f;
 el('base').href=f.before;el('large').href=f.high||f.after;el('large').textContent=f.high?'4K 修订静帧 ↗':'修订静帧 ↗';
 document.querySelectorAll('.picks a,.faces a').forEach(a=>a.setAttribute('aria-current',a.hash==='#'+f.id));
 if(focus&&n!==-1)el('compare').scrollIntoView({block:'start'});
}
function select(i){
 const f=frames[(i+frames.length)%frames.length],h='#'+f.id;
 if(location.hash===h)show(false);else location.hash=h;
}
el('prev').onclick=()=>select(current-1);el('next').onclick=()=>select(current+1);
el('index').onchange=e=>select(Number(e.target.value));
el('split').oninput=e=>el('pair').style.setProperty('--pct',e.target.value+'%');
el('toggle').onclick=()=>{
 const slide=el('pair').classList.toggle('over');
 el('toggle').textContent=slide?'恢复并排':'滑动叠看';el('toggle').setAttribute('aria-pressed',slide);
};
window.addEventListener('hashchange',()=>show(true));
document.addEventListener('keydown',e=>{
 if(['INPUT','SELECT'].includes(e.target.tagName)||e.altKey||e.ctrlKey||e.metaKey)return;
 if(e.key==='ArrowRight'||e.key==='ArrowLeft'){e.preventDefault();select(current+(e.key==='ArrowRight'?1:-1));}
});
show(false);
