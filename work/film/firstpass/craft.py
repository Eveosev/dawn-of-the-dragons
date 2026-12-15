import numpy as np, math,os,sys,random,struct,json
from math import sin,cos,sqrt,atan2,pi,radians,exp
from pathlib import Path
from functools import lru_cache
from scipy.interpolate import CubicSpline, PchipInterpolator
V=lambda *a: np.asarray(a[0] if len(a)==1 else a,dtype=np.float64)
def unit(x):
 x=V(x);return x/np.maximum(np.linalg.norm(x,axis=-1,keepdims=True),1e-9)
I=np.eye(3);X,Y,Z=I
def rx(a):
 c,s=cos(a),sin(a);return V([[1,0,0],[0,c,-s],[0,s,c]])
def ry(a):
 c,s=cos(a),sin(a);return V([[c,0,s],[0,1,0],[-s,0,c]])
def rz(a):
 c,s=cos(a),sin(a);return V([[c,-s,0],[s,c,0],[0,0,1]])
def axis(v,ang):
 a,b,c=unit(v);K=V([[0,-c,b],[c,0,-a],[-b,a,0]])
 return I+sin(ang)*K+(1-cos(ang))*(K@K)
def triad(x,up=Z):
 x=unit(x);y=unit(np.cross(up if abs(x@up)<.98 else Y,x));return np.stack([x,y,np.cross(x,y)],1)
def mx(p=(0,0,0),rot=I,s=1):
 a=np.eye(4);a[:3,:3]=rot*s;a[:3,3]=p;return a
def tf(M,p):return M[:3,:3]@V(p)+M[:3,3]
def smooth(a,b,t):
 q=max(0,min(1,(t-a)/(b-a)));return q*q*(3-2*q)
def lerp(a,b,u):return a+(b-a)*u
def mix(a,b,u):return V(a)+(V(b)-V(a))*u
def span(t,*items):
 for (a,u),(b,v) in zip(items,items[1:]):
  if t<=b:return lerp(u,v,smooth(a,b,t))
 return items[-1][1]
@lru_cache(8192)
def rgb(s):
 if isinstance(s,str):return V([int(s[i:i+2],16)/255 for i in (0,2,4)])
 return V(s)
def tone(c,a):
 return np.clip((rgb(c) if isinstance(c,str) else V(c))*a,0,1.5)
@lru_cache(512)
def gridfaces(m,n,loop=False,loopm=False):
 ids=np.arange(m*n,dtype=np.int32).reshape(m,n)
 if loop:ids=np.column_stack((ids,ids[:,0]))
 if loopm:ids=np.vstack((ids,ids[0]))
 a=ids[:-1,:-1].ravel();b=ids[:-1,1:].ravel();c=ids[1:,1:].ravel();d=ids[1:,:-1].ravel()
 return np.stack([a,b,c,c,d,a],axis=1).reshape(-1,3)
def normals(v,f):
 w=v[f]
 g=np.cross(w[:,1]-w[:,0],w[:,2]-w[:,0]);n=np.zeros_like(v)
 for k in range(3):
  for i in range(3):n[:,i]+=np.bincount(f[:,k],weights=g[:,i],minlength=len(v))
 return unit(n)
@lru_cache(64)
def sphgrid(n,m):
 t,u=np.meshgrid(np.arange(n)*2*pi/n,np.linspace(-pi/2+.001,pi/2-.001,m))
 vs=np.stack([np.cos(t)*np.cos(u),np.sin(t)*np.cos(u),np.sin(u)],-1)
 return vs
def samples(p,q,method='cubic'):
 p=V(p)
 if q==len(p):return p
 if len(p)==2:return np.linspace(p[0],p[1],q)
 return (CubicSpline if method=='cubic' else PchipInterpolator)(np.arange(len(p)),p,axis=0)(np.linspace(0,len(p)-1,q))
class Craft:
 def __init__(self):
  self.v=[]; self.f=[];self.n=0;self.tri=0;self.bones={};self.ranges=[];self.part='';self.prefix=''
 def group(self,name,mask=1,pref=''):
  self.part=name;self.ranges.append([name,mask,self.n,self.tri]); self.prefix=pref;self.bone('root')
 def bone(self,name):
  self.id=self.bindex(name);return self.id
 def bindex(self,name):
  return self.bones.setdefault(self.prefix+name,len(self.bones))
 def mesh(self,p,f,c,kind=0,norm=None,aux=None,bone=None,flat=False):
  p=np.asarray(p,np.float32).reshape(-1,3)
  f=np.asarray(f,np.int32).reshape(-1,3)
  if flat:
   p=p[f.ravel()]; f=np.arange(len(p),dtype=np.int32).reshape(-1,3)
   if not isinstance(c,str) and np.ndim(c)>1:c=np.repeat(c,3,axis=0)
  a=np.zeros((len(p),16),np.float32)
  a[:,:3]=p;a[:,3]=self.id if bone is None else np.asarray(bone).ravel()
  a[:,4:7]=normals(p,f) if norm is None else norm.reshape(-1,3)
  a[:,7]=kind;a[:,8:11]=rgb(c) if isinstance(c,str) else np.asarray(c).reshape(-1,3)
  if aux is not None:a[:,12:15]=np.asarray(aux).reshape(-1,3)
  self.v.append(a);self.f.append(f+self.n);self.n+=len(p);self.tri+=len(f)
 def grid(self,p,c,kind=0,loop=True,norm=None,aux=None,bone=None,loopm=False,flip=False,flat=False):
  m,n=p.shape[:2];f=gridfaces(m,n,loop,loopm)
  if flip:f=f[:,::-1]
  self.mesh(p,f,c,kind,norm,aux,bone,flat)
 def orb(self,p,r,c,k=0,R=I,n=16,m=10,aux=None):
  Q=sphgrid(n,m)
  self.grid(Q*V(r)@R.T+V(p),c,k,norm=unit(Q/V(r)@R.T),aux=Q if aux is True else aux)
 def tube(self,points,r,c,k=0,n=9,q=None,up=Z,bones=None,rib=0,twist=0,shade=False):
  P=V(points);q=q or len(P)
  if np.ndim(r)==0:r=np.full(len(P),r)
  r=np.array(r)
  if r.ndim==1:r=np.stack([r,r],1)
  P=samples(P,q);r=np.maximum(.0002,samples(r,q,'pchip'))
  d=unit(np.gradient(P,axis=0))
  if abs(d[0]@up)>.98:up=X if abs(d[0]@X)<.97 else Y
  ys=unit(np.cross(up,d))
  if (ys[1:]*ys[:-1]).sum(-1).min(initial=1)<.2:
   for i in range(1,q):ys[i]=unit(ys[i-1]-(ys[i-1]@d[i])*d[i])
  zs=np.cross(d,ys)
  u=np.linspace(0,1,q)[:,None];v=np.arange(n)[None,:]*2*pi/n+twist*u
  rid=1 if not rib else (1+0.045*np.sin(2*pi*u*rib+.65*np.sin(v*2))+.023*np.sin(v*8+.7*u))
  B=P[:,None,:]+ys[:,None,:]*(np.cos(v)*r[:,0:1]*rid)[:,:,None]+zs[:,None,:]*(np.sin(v)*r[:,1:2]*rid)[:,:,None]
  if shade:
   c=tone(c,1)*(.72+.28*u+.025*np.cos(v*4)+.04*np.sin(u*rib*2*pi))[...,None]
  if bones is not None:bones=np.broadcast_to(np.asarray(bones).reshape(q,1),(q,n))
  self.grid(B,c,k,bone=bones)
 def ring(self,o,rad,r,c,k=3,R=I,n=48,m=7,ab=(0,2*pi)):
  closed=abs(ab[1]-ab[0]-2*pi)<.000001
  u,v=np.meshgrid(np.linspace(*ab,n,endpoint=not closed),np.linspace(0,2*pi,m,endpoint=False),indexing='ij')
  if not hasattr(rad,'__len__'):rad=(rad,rad)
  B=np.stack([(rad[0]+r*np.cos(v))*np.cos(u),(rad[1]+r*np.cos(v))*np.sin(u),r*np.sin(v)],2)
  self.grid(B@R.T+o,c,k,loopm=closed,flip=True)
 def box(self,p,r,c,k=0,R=I):
  A=V([[-1,-1,-1],[1,-1,-1],[1,1,-1],[-1,1,-1],[-1,-1,1],[1,-1,1],[1,1,1],[-1,1,1]])*V(r)@R.T+V(p)
  f=np.array([[0,3,2,1],[4,5,6,7],[0,1,5,4],[1,2,6,5],[2,3,7,6],[3,0,4,7]])
  self.mesh(A,f[:,[0,1,2,2,3,0]].reshape(-1,3),c,k,flat=True)
 def plate(self,base,d,normal,w,h,col,k=2,detail=0):
  # forged leaf-shaped overlapping scutes, central ridge
  f=unit(d);s=unit(np.cross(normal,f));up=np.cross(f,s)
  a=np.array([-.26,.04,.45,.83,1.])[:,None,None]
  b=np.array([-1.,-.67,0.,.67,1.])[None,:,None]
  W=np.array([.16,.95,1.,.49,.022])[:,None,None]
  H=np.array([-.32,.55,1.,.65,.27])[:,None,None]
  p=V(base)+a*V(d)+(b*w*W)*s+h*(H-abs(b)**.76*W*.84)*up
  col=tone(col,1);cl=col*(.82+.18*a+.1*(1-abs(b)))
  self.grid(p,cl,k,False,flip=True)
  if detail:self.tube(p[1:,2,:],h*np.array([.03,.075,.046,.009]),'eabe71',3,n=4)
 def arrays(self):
  return np.concatenate(self.v),np.concatenate(self.f)
 def save(self,file):
  Vt,F=self.arrays();print(file,len(Vt),len(F),len(self.bones),flush=True)
  assert np.all(np.isfinite(Vt))
  with open(file+'.mesh','wb') as fp:
   fp.write(struct.pack('4I',len(Vt),len(F),len(self.bones),len(self.ranges)))
   for j,(name,mask,i,t) in enumerate(self.ranges):
    end=self.ranges[j+1][3] if j+1<len(self.ranges) else self.tri
    fp.write(struct.pack('4I',mask,t*3,(end-t)*3,0))
   Vt.tofile(fp);F.tofile(fp)
  json.dump(dict(bones=list(self.bones),groups=self.ranges,n=len(Vt),tri=len(F)),open(file+'.json','w'),ensure_ascii=False,indent=1)
