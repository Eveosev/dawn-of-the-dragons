"""Encode directly from the animation that has passed the Blender roundtrip validation."""
from stage import *
from types import SimpleNamespace
import shutil
k=int(sys.argv[1]);folder=temp/str(k)
sys.path.insert(0,str(kit(k)))
import film_render,rebuild
trial=len(sys.argv)>2;start=int(sys.argv[2])-1 if trial else 0
count=int(sys.argv[3]) if trial else 7200
aa=int(sys.argv[4]) if len(sys.argv)>4 else 8
width=int(sys.argv[5]) if len(sys.argv)>5 else 3840
if not trial:
 check=json.loads((folder/'verification.json').read_text())
 assert check['maxJointDelta']<.0009 and check['maxUniformDelta']<.0003 and check['visibilityEqual']
assert (folder/'cine.metal').read_bytes()==(kit(k)/'cine.metal').read_bytes()
name=['01 独归者','02 世界之树下'][k-1]
path=folder/(f'trial-{start+1}-{aa}-{width}.mp4') if trial else release(k)/(name+' · 写实修订版 4K.mp4')
if path.exists():raise FileExistsError(path)
wd=folder/('preview-'+str(start+1)+'-'+str(aa)+'-'+str(width) if trial else 'movie')
wd.mkdir(exist_ok=True)
for f in (['geo'] if k==2 else [])+['cine.metal','render','master.mesh','master.anim','episode.cuts','titles.bin']:
 t=wd/f
 if t.is_symlink():t.unlink()
 t.symlink_to(folder/f)
os.chdir(wd)
os.environ['SHUTTER']='0.446'
a=SimpleNamespace(cast=False,trial=False,turntable=False,start=start,width=width,out=path)
if not Path('picture.mp4').is_file():
 film_render.encode('master','picture.mp4',start,count,aa,6144 if k==1 else 8192,width,'x264',False,True)
if k==1:rebuild.mux(a,count,not trial,[kit(k).parent/'音轨'/stem for stem in ('01 对白.flac','02 配乐.flac','03 音效.flac')])
else:rebuild.mux(a,count,not trial)
print('Verified',path,flush=True)
