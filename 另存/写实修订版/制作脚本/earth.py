"""One rigid transform per clod. A left-edge pour followed by free flight, contact, and damped rolling."""
from handtools import *
from scipy.spatial import cKDTree
N=135
def bundle(s):
 ids=np.array([s.idx['earth.grain%03d'%i] for i in range(N)])
 pivots=np.stack([s.P[s.names[i]] for i in ids])
 return ids,pivots
def apply(M,p):return np.einsum('...ij,...j->...i',M[...,:3,:3],p)+M[...,:3,3]
def size(s,ids,pivots):
 v,f=s.mesh(51)
 pts=[v[v[:,16]==i,:3].astype(float)-p for i,p in zip(ids,pivots)]
 # Effective horizontal radii exclude the occasional thin sprig.
 return np.array([np.quantile(np.linalg.norm(p,axis=1),.69) for p in pts])
def handtrack(s,c,fs):
 n=name(c,'hand')
 return s.M[fs-1,s.idx[n]].astype(float)@palmRest(s,c)
def on_surface(s,f,c,xz,cap):
 p=skin(s,f,c,True);v,t=handIndex(s,c)
 ys=height_field(p,t,xz,cap)
 if np.isnan(ys).any():
  mask=(p[:,1]<cap)&(p[:,1]>.005)
  near=cKDTree(p[mask][:,[0,2]]).query(xz,k=4)[1]
  ys=np.where(np.isnan(ys),np.max(p[mask][near,1],1),ys)
 return ys
def distribute(s,rad,rng,scale):
 # A stratified pour settles from the outside in. Later clods stop on earlier ones.
 seq=np.arange(N)
 az=seq*2.3999632+rng.uniform(-.113,.113,N)
 rarity=np.sqrt((seq+.51)/N)
 rx=(.0427*np.cos(az)*rarity+.0012)
 rz=(-.109+.0438*np.sin(az)*rarity)
 # fine crumbs occupy the rim of the footprint
 rx[-11:]*=1.02
 rz[-11:]=np.maximum(rz[-11:],-.15)
 # A dense lattice on the skin lets each arriving clod choose a locally supported position.
 radius=np.sqrt((np.arange(1397)+.26)/1397.);ang=np.arange(1397)*2.3999632
 nodes=np.stack([.0513*radius*np.cos(ang)+.001,-.1086+.0446*radius*np.sin(ang)],1)
 levels=on_surface(s,5534,'S',nodes,.058)
 ybase=np.zeros(N);heights=np.zeros(N);center=np.empty((N,2))
 release=5510.8+17.21*rng.beta(1.49,1.62,N)
 release[2::3]-=.667;release[:6]+=2.65;release[-11:]-=.414
 release[123]=5510.52;release[17]=5529.44
 release=np.clip(release,5510.52,5529.44)
 release[0:2]=[5526.06,5524.91]
 order=np.argsort(release);level=ybase.copy();parent=np.full(N,-1)
 for n,i in enumerate(order):
  want=np.array([rx[i],rz[i]])
  if n<82:want=np.array([.001,-.109])*.24+want*.76
  else:want=np.array([.001,-.109])*.47+want*.53
  score=np.linalg.norm(nodes-want,axis=1)
  candidates=np.argpartition(score,124)[:124]
  zz=nodes[candidates];others=order[:n]
  floor=levels[candidates]+.627*rad[i]/scale
  point=floor.copy();over=np.full(len(candidates),-1)
  if n:
   gap=(rad[i]+rad[others])*.756/scale
   d2=np.sum((zz[:,None]-center[others])**2,axis=2)
   ok=gap[None,:]**2-d2
   required=np.where(ok>0,level[others][None,:]+np.sqrt(np.maximum(.0,ok))*.714,-1.)
   h=required.max(axis=1)
   over=np.where(h>floor,others[required.argmax(axis=1)],-1)
   point=np.maximum(point,h)
  # A shallow cone, held by the heel and the base of the fingers.
  merit=point-.48*levels[candidates]+.265*score[candidates]+.0029*radius[candidates]**3
  best=merit.argmin();choice=candidates[best]
  center[i]=nodes[choice];heights[i]=levels[choice];ybase[i]=floor[best]
  level[i]=point[best];parent[i]=over[best]
 rest=np.stack([center[:,0],level,center[:,1]],1)
 return rest,release,parent,heights
def world_state(s,frames,c):
 return handtrack(s,c,frames)
def exact(H,f,first=5402):
 frame=np.array(f)-first;idx=np.floor(frame).astype(int);w=(frame-idx)[:,None,None]
 return H[idx]+(H[idx+1]-H[idx])*w
def pour(s):
 ids,piv=bundle(s);rng=np.random.default_rng(8314);raw=Stage(2,'source')
 F=np.arange(5402,6667);idx=F-1
 YH=world_state(s,F,'Y');SH=world_state(s,F,'S')
 sc=np.linalg.norm(SH[0,:3,0])
 rad0=size(s,ids,piv)
 fac=np.clip(.867-.134*smooth(.005,.012,rad0)+rng.uniform(-.077,.085,N),.705,1.004)
 rad=rad0*fac
 rest,release,parent,height=distribute(s,rad,rng,sc)
 seed=np.linalg.inv(raw.hand(5494,'Y'))@raw.M[5493,ids].astype(float)
 source=apply(seed,piv);source[:,0]*=.898
 source[:,2]=np.clip(source[:,2]+.006,-.094,-.044)
 top=on_surface(s,5498,'Y',source[:,[0,2]],.032)
 source[:,1]=np.maximum(source[:,1]-.0006,top+rad*.66)
 source[:,1]+=smooth(5514,5528,release)*.004
 # Exit through the little-finger edge on the far side. The leading grain clears the silhouette.
 edge=np.stack([rng.uniform(-.0485,-.0415,N),rng.uniform(.016,.025,N)+rad*.32,np.clip(source[:,2]+rng.uniform(-.008,.008,N),-.091,-.051)],1)
 # Fit the release to the actual hypothenar edge, which widens proximally to the little finger.
 edge[:,0]=-.0352-.00285*smooth(.068,.093,-edge[:,2])+(edge[:,0]+.045)*.26-rad*.451
 edge[:,1]=.01524+rad*.891+(edge[:,1]-.022)*.267
 edge[:,2]=np.clip(edge[:,2]*1.207+.014,-.093,-.048)
 roll=rng.uniform(6.4,9.6,N)
 out=exact(YH,release)
 p0=apply(out,edge)
 vz=.127+rng.random(N)*.14
 fall=np.full(N,4.11)
 for _ in range(5):
  event=release+fall
  into=exact(SH,event)
  p1=apply(into,rest)
  dz=np.maximum(.005,p0[:,2]-p1[:,2])
  fall=24.*(np.sqrt(vz*vz+19.62*dz)-vz)/9.81
 contact=release+fall
 srcR=R.from_matrix(seed[:,:3,:3]).as_matrix()
 freeR=R.from_matrix(out[:,:3,:3]@srcR).as_matrix()
 # Keep an earth clod approximately broad-side down at rest.
 destR=R.from_euler('xyz',np.column_stack([rng.uniform(-.631,.671,N),rng.uniform(-3.,3.,N),rng.uniform(-.657,.641,N)])).as_matrix()
 planet=R.from_matrix(into[:,:3,:3]/sc@destR@freeR.transpose(0,2,1)).as_rotvec()
 def matrices(vec,pos):
  m=np.zeros((*pos.shape[:-1],4,4));m[...,:3,:3]=vec;m[...,3,3]=1.
  m[...,:3,3]=pos-np.einsum('...nij,nj->...ni',vec,piv)
  return m
 # Hold, pour, then a fully attached mound in the recipient's *moving* local palm space.
 rel=np.zeros((len(F),N,4,4),'f')
 for a in range(0,len(F),96):
  sli=slice(a,a+96);tt=F[sli,None]
  z=smooth(6367,6402,tt)[...,None]
  final=np.stack([rest[:,0]*.823,height+(rest[:,1]-height)*.875,rest[:,2]*.89-.011],1)
  settle=rest+(final-rest)*z
  wh=SH[sli,None]
  pos=apply(wh,settle)
  rmat=(wh[:,:,:3,:3]/sc)@destR
  rel[sli]=matrices(rmat*fac[None,:,None,None]*(1.-z[...,None]*.052),pos)
 for ix,f in enumerate(F):
  if f>5540:break
  gap=f-contact;t=np.clip((f-release)/fall,0,1)
  slide=np.clip((f-release)/roll+1.,0.,1.)**1.45
  # When the palm is steep the last clods slide with the rest, slowing briefly at the finger crease.
  slide+=.369*smooth(5506,5525,f)*(1.-slide)
  local=source+(edge-source)*slide[:,None]
  local[:,1]+=np.sin(slide*np.pi)*(.00238+rad*.098)
  send=apply(YH[ix],local)
  d0=YH[ix,:3,:3]@srcR
  fly=p0+(p1-p0)*t[:,None]
  fly[:,2]=p0[:,2]-vz*(t*fall/24.)-4.905*(t*fall/24.)**2
  rot_f=R.from_rotvec(planet*t[:,None]).as_matrix()@freeR
  land=rest.copy()
  landed=np.maximum(0,gap)
  bounce=np.exp(-.871*landed)*np.sin(landed*1.659)
  land[:,1]+=np.abs(bounce)*(.0049+rad*.253)
  land[:,0]+=bounce*.0028
  land[:,2]+=bounce*.0035*np.sin(np.arange(N))
  soil=apply(SH[ix],land);d1=(SH[ix,:3,:3]/sc)@destR
  pos=np.where((f<release)[:,None],send,np.where((f<contact)[:,None],fly,soil))
  rmat=np.where((f<release)[:,None,None],d0,np.where((f<contact)[:,None,None],rot_f,d1))
  rel[ix]=matrices(rmat*fac[:,None,None],pos)
 s.M[idx[:,None],ids]=rel
 points=apply(rel,piv)
 frac=(F[:,None]>=contact).mean(1)
 # Animate the shadow in the same space as the landing grains.
 for i,f in enumerate(F):
  a=(contact<=f)
  if not a.any():center=pt(SH[i],np.array([0.,.037,-.112]))
  else:center=points[i,a].mean(0)
  s.U[f-1,15]=[*center,float(frac[i]**.754)]
  if not (int(s.U[f-1,0,3])&4096):s.U[f-1,15,3]=0.
 np.savez(s.d/'soil.npz',ids=ids,release=release,contact=contact,rest=rest,piv=piv,source=source,edge=edge,p0=p0,p1=p1,radii=rad,base=height,parent=parent)
 print('pour',release.min(),release.max(),'contact',contact.min(),contact.max(),'ground count',sum(parent<0),'depth',(rest[:,1]-height).max().round(4),'scale',sc,'width',np.ptp(rest,axis=0).round(4))
 print('counts',[(f,np.count_nonzero(f>=contact))for f in [5511,5516,5520,5524,5529,5535,5551,5577]])
if __name__=='__main__':
 s=Stage(2,'tuned');s.src=openanim(s.d/'tuned.anim','r+');s.M=s.src[:,88:].reshape(len(s.src),-1,4,4).swapaxes(2,3);s.U=s.src[:,:88].reshape(-1,22,4)
 pour(s);s.src.flush()
