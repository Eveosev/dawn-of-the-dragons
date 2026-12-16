"""Read and iterate on the studio's Blender export. All frame numbers here are 1-based."""
from pathlib import Path
import numpy as np, json, struct, sys, os, subprocess as sp
from scipy.spatial.transform import Rotation as R
from scipy.interpolate import PchipInterpolator as pchip
here=Path(__file__).resolve().parent
out=here.parent
root=here.parents[2]
temp=root/'临时/修订'
def orig(k):return root/('outputs/巨龙的黎明·第'+'一二'[k-1]+'集')
def release(k):return out/('第'+'一二'[k-1]+'集')
def kit(k):return release(k)/'制作资料/重渲染'
def norm(v):return v/np.maximum(1e-9,np.linalg.norm(v,axis=-1,keepdims=True))
def smooth(a,b,x):
 z=np.clip((x-a)/(b-a),0,1);return z*z*(3-2*z)
def rot(ax,angle):return R.from_euler(ax,angle).as_matrix()
X,Y,Z=np.eye(3)
def T(r=np.eye(3),v=np.zeros(3)):
 q=np.eye(4);q[:3,:3]=r;q[:3,3]=v;return q
def at(v,r):return T(r,v-r@v)
def pt(m,q):return q@m[:3,:3].T+m[:3,3]
def aim(u,loc,target,focus,deg,roll=0):
 d=norm(np.array(target)-loc);x=norm(np.cross(d,Z));y=np.cross(x,d)
 u[3]=[*loc,np.tan(np.radians(deg/2))]
 u[4]=[*norm(x*np.cos(roll)+y*np.sin(roll)),np.dot(d,focus-loc)]
 u[5,:3]=norm(y*np.cos(roll)-x*np.sin(roll));u[6,:3]=d
def openanim(path,mode='r'):
 nf,nb,nu,_=np.fromfile(path,np.uint32,4).tolist()
 return np.memmap(path,'f',mode,offset=16,shape=(nf,nu+16*nb))
class Stage:
 def __init__(self,k,tag='original',writable=False):
  self.k=k;self.d=temp/str(k);self.tag=tag
  extra=k==2 and tag!='original' and (self.d/'extra.json').is_file()
  self.meta=json.loads((self.d/('extra.json' if extra else 'original.json')).read_text())
  self.names=self.meta['names'];self.idx={name:i for i,name in enumerate(self.names)}
  self.bones={self.names[b['id']]:b for rig in self.meta['rigs'].values() for b in rig}
  self.B={name:np.array(b['base']) for name,b in self.bones.items()};self.P={name:b[:3,3] for name,b in self.B.items()}
  if writable:
   if tag=='original':raise ValueError('source is read-only')
   import shutil
   shutil.copyfile(self.d/('source.anim' if extra else 'original.anim'),self.d/(tag+'.anim'))
  self.src=openanim(self.d/(tag+'.anim'),'r+' if writable else 'r')
  self.U=self.src[:,:88].reshape(-1,22,4);self.M=self.src[:,88:].reshape(len(self.src),-1,4,4).swapaxes(2,3)
  self.cuts=list(map(int,(self.d/'episode.cuts').read_text().split()))
 def mesh(self,j):
  p=self.d/'original.mesh';nv,nt,nb,ng=np.fromfile(p,np.uint32,4).tolist()
  meshes=self.meta['meshes'];d=24 if self.k==2 else 16
  off=16+16*ng
  v=np.memmap(p,'f','r',offset=off+sum(q[2] for q in meshes[:j])*d*4,shape=(meshes[j][2],d))
  start=sum(q[2] for q in meshes[:j])
  f=np.memmap(p,'i','r',offset=off+nv*d*4+sum(q[3] for q in meshes[:j])*12,shape=(meshes[j][3],3))-start
  return v,f
 def world(self,i,name):return self.M[i-1,self.idx[name]]@self.B[name]
 def hand(self,i,k):
  sd='R' if k=='Y' else 'L';n=k+'.hand.'+sd
  return self.M[i-1,self.idx[n]]@T(rot('z',(-1 if k=='Y' else 1)*np.pi*.5),self.P[n])
 def preview(self,ids,label='look',width=960,aa=2,sm=3072,tag=None,mesh=None):
  wd=self.d;shots=np.array(ids,dtype=int);prefix=wd/label;prefix.mkdir(exist_ok=True)
  raw=wd/(label+'.anim')
  with raw.open('wb') as fp:
   fp.write(struct.pack('4I',len(shots),len(self.names),88,0));self.src[shots-1].tofile(fp)
  pathmesh=mesh or (wd/(self.tag+'.mesh') if (wd/(self.tag+'.mesh')).is_file() else wd/'original.mesh')
  h=width*9//16
  cmd=['./render',str(pathmesh),str(raw),str(width),str(h),str(aa),str(sm),'0',str(len(shots))]
  from PIL import Image
  with sp.Popen(cmd,cwd=wd,stdout=sp.PIPE) as p:
   for i in shots:
    data=p.stdout.read(width*h*4)
    if len(data)!=width*h*4:raise RuntimeError(f'render stopped at {i}')
    Image.frombytes('RGBA',(width,h),data).convert('RGB').save(prefix/f'{i:04}.jpg',quality=96,subsampling=0)
   if p.wait(): raise RuntimeError('metal render failed')
  raw.unlink()
if __name__=='__main__':
 k,tag,label,width,aa,sm,*ids=sys.argv[1:]
 s=Stage(int(k),tag)
 frames=[(i+j)//2+1 for i,j in zip(s.cuts,s.cuts[1:])] if ids==['all'] else list(map(int,ids))
 s.preview(frames,label,int(width),int(aa),int(sm))

def pivot_axis(axis,angle):return R.from_rotvec(np.asarray(axis)*angle).as_matrix()
def keys(points,t):
 return pchip([i[0] for i in points],[i[1:] for i in points],axis=0)(np.clip(t,points[0][0],points[-1][0]))
def turn_cam(u,p,az=0.,el=0.):
 r=pivot_axis(u[4,:3],np.radians(el))@rot('z',np.radians(az))
 u[3,:3]=p+r@(u[3,:3]-p);u[4:7,:3]=u[4:7,:3]@r.T
def reframe(u,p,target,push=1.,delta=0.):
 # Point p remains at the same depth in the camera frustum, with new screen coordinates.
 right,up,front=u[4:7,:3].astype(float)
 u[3,3]*=push
 tx=(target[0]-.5)*u[3,3]/.28125;ty=(.5-target[1])*u[3,3]/.5
 vec=norm((p-u[3,:3]).astype(float));was=norm(front+tx*right+ty*up)
 axis=np.cross(was,vec);r=pivot_axis(norm(axis),np.arcsin(min(1.,np.linalg.norm(axis))))
 u[4:7,:3]=u[4:7,:3]@r.T;u[4,3]=np.dot(u[6,:3],p-u[3,:3])-delta
def id_tree(s,anchor):
 indices={s.idx[anchor]}
 while 1:
  nxt=indices|{b['id'] for b in s.bones.values() if b['parent'] in indices}
  if nxt==indices:return sorted(nxt)
  indices=nxt
