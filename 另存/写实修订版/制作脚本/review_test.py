from player import *
wd=temp/'testview';wd.mkdir(exist_ok=True)
for name in ['审片','风格对照.html']:
 p=wd/name
 if not p.exists():p.symlink_to(out/name)
watch()
s=(out/'审片.html').read_text()
for k in [1,2,3]:
 s=s.replace(address(movie(k,'1080p')),'../2/trial-5494-3-1280.mp4')
(wd/'审片.html').write_text(s)
tests="""
<script>
const t=document.createElement('output');t.id='unitTest';document.body.append(t);
let nr=0;
function ok(a){nr++;if(!a)throw Error('Test '+nr+' failed');}
try{
 ok(ep===3); ok(film.shots.length===13);
 for(const c of [1,2,3]){
   const all=shows[c].shots;
   for(let j=1;j<=all.at(-1).b;j++){
    const q=find(j,shows[c]);ok(q!=null);const k=sourceFrame(j,q);ok(sourceCut(k,c).n===q.n);
   }
 }
 ok(sourceFrame(337,find(337,shows[3]))===5577);
 get('filter').value='握紧';renderList();ok(document.querySelectorAll('#shots button').length===1);
 get('filter').value='75';renderList();ok(document.querySelector('#shots button').dataset.shot==='75');
 get('filter').value='';renderList();jumpToSource(5577,3);
 ok(selected===337);ok(active===75);
 get('back').click();ok(selected===336);
 get('forth').click();ok(selected===337);
 get('near').lastElementChild.click();ok(ep===2&&selected===5577);
 get('near').lastElementChild.click();ok(ep===3&&selected===337);
 jumpToSource(5400,3);ok(ep===2&&selected===5400);
 document.querySelector('#tabs button').click();ok(ep===1&&film.shots.length===60);
 document.querySelector('[data-spot="5511"]').click();ok(ep===3&&selected===271);
 ok(get('frame').value==='5511');
 for(const epIndex of [1,2]){
  for(const sample of paired[epIndex]){
   jumpToSource(sample.f,epIndex);
   ok(get('pairedShot').hash==='#'+epIndex+'-'+sample.f);
  }
 }
 jumpToSource(5524,3);ok(get('pairedShot').hash==='#2-5524');
 jumpToSource(5577,3);ok(get('pairedShot').hash==='#2-5577');
 ok(!v.controls);
 get('overlay').click();ok(v.controls);
 get('overlay').click();ok(!v.controls);
 ok(get('playhead').value==='337');ok(get('playhead').max==='768');
 get('playhead').value=271;get('playhead').dispatchEvent(new Event('input'));
 ok(get('frame').value==='5511');
 t.textContent='PASS '+nr;
}catch(e){t.textContent=String(e);}
</script>"""
(wd/'unit.html').write_text(s.replace('</body>',tests+'</body>'))
