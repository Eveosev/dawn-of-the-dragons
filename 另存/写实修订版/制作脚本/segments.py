"""Render the second episode in resumable parts. The trial and full film use exactly the same encoded video frames."""
from media import *
from types import SimpleNamespace
k=2
folder=temp/'2';wd=folder/'parts'
sys.path.insert(0,str(kit(2)))
import film_render,rebuild
def name(a,b):return Path(f'part-{a:04}-{b:04}.mp4')
def assert_config():
 check=json.loads((folder/'verification.json').read_text())
 assert check['maxJointDelta']<.0009 and check['maxUniformDelta']<.0003 and check['visibilityEqual']
 assert json.loads((folder/'mesh-verification.json').read_text())['identicalTopology']
 assert json.loads((folder/'master-checks.json').read_text())['mask5577']&16
 assert (folder/'cine.metal').read_bytes()==(kit(k)/'cine.metal').read_bytes()
 wd.mkdir(exist_ok=True)
 os.chdir(wd)
 files=['geo','cine.metal','render','master.mesh','master.anim','episode.cuts','titles.bin']
 for f in files:
  t=Path(f)
  if not t.exists():t.symlink_to(folder/f)
  assert t.samefile(folder/f)
 os.environ['SHUTTER']='0.446'
 signature={str(x):asset_hash(x) for x in sorted([Path(i)for i in files[1:]]+list(Path('geo').glob('*.tx'))+[kit(k)/'film_render.py'])}
 manifest=Path('inputs.json')
 if manifest.exists():
  assert json.loads(manifest.read_text())==signature,'Source changed; archive the existing parts directory before re-rendering.'
 else:manifest.write_text(json.dumps(signature,indent=2))
def render(a,b):
 output=name(a,b);n=b-a+1
 if output.exists():
  probe(output,n,3840);return
 partial=output.with_suffix('.writing.mp4')
 if partial.exists():partial.rename(partial.with_suffix('.old.mp4'))
 print('Rendering range',a,b,'count',n,flush=True)
 film_render.encode('master',partial,a-1,n,8,8192,3840,'x264',False,True)
 probe(partial,n,3840);partial.rename(output)
def assemble(segments,output):
 length=sum(b-a+1 for a,b in segments)
 if output.exists():
  probe(output,length,3840);return
 manifest=output.with_suffix('.ffconcat')
 manifest.write_text('ffconcat version 1.0\n'+''.join(f'file {name(a,b)}\n' for a,b in segments))
 partial=output.with_suffix('.joining.mp4')
 sp.run(['ffmpeg','-v','error','-xerror','-nostdin','-y','-f','concat','-safe','1','-i',manifest,'-map','0:v:0','-c:v','copy',
  '-video_track_timescale','24000','-movie_timescale','24000','-movflags','+faststart',partial],check=True)
 probe(partial,length,3840)
 times=np.array([float(s)for s in sp.check_output(['ffprobe','-v','error','-select_streams','v:0','-show_entries','packet=pts_time','-of','csv=p=0',partial],text=True).splitlines()])
 assert np.max(np.abs(np.sort(times)-np.arange(length)/24.))<.000003
 partial.rename(output)
def film(only):
 assert_config()
 trial=[(4503,4721),(5460,5493),(5494,5556),(5557,5708),(6039,6158),(6305,6484)]
 ranges=[(0,4502),(4721,5459),(5708,6038),(6158,6304),(6484,7200)]
 cuts=list(map(int,Path('episode.cuts').read_text().split()));extra=[]
 for a,b in ranges:
  while b-a>895:
   end=min([f for f in cuts if a<f<b],key=lambda x:abs(x-(a+702)))
   extra.append((a+1,end));a=end
  extra.append((a+1,b))
 allcuts=sorted(trial+extra)
 assert allcuts[0][0]==1 and allcuts[-1][1]==7200 and all(b+1==c for (_,b),(c,_) in zip(allcuts,allcuts[1:]))
 assert [f for a,b in trial for f in range(a,b+1)]==[f for a,b in sample for f in range(a,b+1)]
 print('Master plan',allcuts,flush=True)
 render(*trial[2])
 if only=='shot':return
 for a,b in trial:render(a,b)
 assemble(trial,Path('sample-picture.mp4'))
 short=Path('sample.mp4')
 if not short.exists():
  part=Path('sample-building.mp4')
  if part.exists():part.rename('sample-building.old.mp4')
  sample_audio(Path('sample-picture.mp4'),part,wd)
  part.rename(short)
 verify(short,3);publish(short,movie(3))
 print('Trial ready',movie(3),flush=True)
 if only=='sample':return
 for a,b in extra:render(a,b)
 assemble(allcuts,Path('picture.mp4'))
 if not movie(2).exists():
  if Path('finished.mp4').exists():
   verify(Path('finished.mp4'),2);publish(Path('finished.mp4'),movie(2))
  else:
   opts=SimpleNamespace(cast=False,trial=False,turntable=False,start=0,width=3840,out=movie(2))
   rebuild.mux(opts,7200,True)
 verify(movie(2),2)
if __name__=='__main__':film(sys.argv[1] if len(sys.argv)>1 else 'film')
