"""Load evaluated Blender 360° views, render motionless options for exact comparisons."""
from pathlib import Path
from PIL import Image
import os,numpy as np,subprocess as sp,struct,time
from roundtrip import curves
import sys
from concurrent.futures import ThreadPoolExecutor
u,m=curves('slate')
assert len(m)==480 and np.max(np.abs(u[:120,1:]-u[120:240,1:]))==0 and np.max(np.abs(u[240:360,1:]-u[360:,1:]))==0
assert np.max(abs(m[0:120]-m[120:240]))<1.e-5 and np.max(abs(m[240:360]-m[360:]))<1.e-5
target=Path('rotor');target.mkdir(exist_ok=True)
def store(n,buf):
 w=3840;h=2160
 pic=Image.frombytes('RGBA',(w,h),buf,'raw','RGBA').convert('RGB')
 name=target/('%03d'%n)
 im=pic.crop((840,0,3000,2160))
 im.save(name.with_suffix('.jpg'),quality=97,subsampling=0)
 im.resize((1344,1344),Image.Resampling.LANCZOS).save(name.with_suffix('.webp'),quality=88,method=4)
def make():
 ids=[j for j in range(480) if not (target/('%03d.webp'%j)).is_file()]
 if not ids:return
 start=ids[0];w=3840;h=2160
 for key in ['SHUTTER','FILM_TITLES','FILM_CUTS']:os.environ.pop(key,None)
 cmd=['./render','slate.mesh','slate.anim',str(w),str(h),'16','7168',str(start),str(480-start)]
 print(cmd,flush=True)
 p=sp.Popen(cmd,stdout=sp.PIPE)
 tasks=[]
 with ThreadPoolExecutor(max_workers=3) as pool:
  for i in range(start,480):
   buf=p.stdout.read(w*h*4)
   if len(buf)!=w*h*4:raise RuntimeError(str((i,len(buf))))
   tasks.append(pool.submit(store,i,buf))
   if len(tasks)>4:tasks.pop(0).result()
  for z in tasks:z.result()
 if p.wait()!=0:raise RuntimeError(p.returncode)
 data=list(target.glob('*.webp'))
 print(len(data),min(x.stat().st_size for x in data),sum(x.stat().st_size for x in data),flush=True)
if __name__=='__main__':make()
