from skin import *
from people import A,maskOf,people,sidePairs
from costume import comb
# Guide ribbons at 0.15 mm width. Generate scattering secondary strands around each parent.
def gather(g,a,start):
 rng=np.random.default_rng(ord(a.k)+5513)
 group=a.k+' · '+people[a.k]+' / 发丝 · 曲线导轨';g.group(group,maskOf[a.k],a.k+'.')
 g.flags[group]=(16<<8)|1
 g.bone('head')
 count=0
 for d in list(g.v[start:]):
  if int(d[0,7])!=22 or len(d)<65 or not np.any(d[:,13]):continue
  n=int(np.sum(d[:,12]==d[0,12]))
  if n not in [5,6,7,8,9]:continue
  v=d.reshape(-1,n,24)
  if len(v)<10 or len(v)>150:continue
  P=v[:,:,:3].mean(1)
  v0=v[:,:,:3]-P[:,None]
  rad=np.linalg.norm(v0,axis=2).mean(1)
  if rad.mean()<.0011 or rad.max()>.051:continue
  cnt=5 if rad.mean()>.0046 else 3 if rad.mean()>.0025 else 1
  # suppress specular hard body, leaving volume below fine hair
  d[:,8:11]*=.809
  align=v[:,0,16:].copy()
  p0=P;R0=v0;T=len(P);q=int(min(86,max(22,round(T*1.363))))
  u=np.linspace(0,1,q)
  sid=np.clip(np.floor(u*(T-1)+.5).astype(int),0,T-1)
  V0=samples(v0,q);A0=samples(P,q);R=np.interp(u,np.linspace(0,1,T),rad)
  direction=unit(np.gradient(A0,axis=0))
  bind=align[sid].copy()
  if np.all(align[:,:4]==align[0,:4]):
   for col in range(4,8):
    bind[:,col]=np.interp(u,np.linspace(0,1,T),align[:,col])
  for k in range(cnt):
   φ=2*pi*(k+rng.uniform(-.19,.19))/cnt+rng.uniform(0,.831)
   t0=φ+u*rng.uniform(-1.01,1.04)+.047*np.sin(17*u+3.41)
   z=t0*n/(2*pi)
   ix=np.floor(z).astype(int);diff=(z-ix)[:,None]
   i=np.arange(q);Q=V0[i,ix%n]*(1.-diff)+V0[i,(ix+1)%n]*diff
   norm=unit(Q);side=unit(np.cross(direction,norm))
   npow=rng.uniform()**3
   lift=.00051+rng.uniform(.27,.667)*R+npow*.0026
   anchor=A0+Q*.932+norm*lift[:,None]
   twist=np.sin(u*13.4+rng.uniform(0,6.28))*npow
   anchor+=side*(twist*(.00161+.0027*u))[:,None]
   scale=rng.uniform(.55,1.17)*(1.17 if cnt==1 else 1.)
   width=V([-.000138,.000138])[None,:,None]*(.51+.49*(1-u**5))[:,None,None]
   p=anchor[:,None,:]+side[:,None,:]*width
   c=v[sid,ix%n,8:11].copy()*rng.uniform(1.033,1.343)
   # tangent vector in octahedral coordinates
   tang=unit(np.gradient(anchor,axis=0));D=tang/np.maximum(1e-13,np.abs(tang).sum(1)[:,None])
   pos=D[:,2]<.0
   D[pos,:2]=(1.-abs(D[pos,:2][:,::-1]))*np.sign(D[pos,:2])
   seed=rng.uniform(5.,257.)
   amp=np.maximum(.0017,np.minimum(.005,R*.64))*scale
   aux=np.stack(np.broadcast_arrays(u[:,None],amp[:,None]*V([-1.,1.])[None,:],u[:,None]*0+seed),-1)
   g.grid(p,np.broadcast_to(c[:,None],p.shape),44,loop=False,norm=np.broadcast_to(norm[:,None,:],p.shape),aux=aux)
   d0=g.v[-1];d0[:,16:]=bind.repeat(2,axis=0);d0[:,3]=d0[:,16];d0[:,11]=np.repeat(D[:,0],2);d0[:,15]=np.repeat(D[:,1],2)
   count+=1
 print(a.k,'parent filaments',count,flush=True)
