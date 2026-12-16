from contact import *
from scipy.ndimage import gaussian_filter1d
def move(s,f,n,m):
 ids=id_tree(s,n);s.M[f-1,ids]=m@s.M[f-1,ids]
def plant(s,f,sd,original,target):
 n1,n2,n3=['S.'+p+'.'+sd for p in ['thigh','shin','foot']]
 a,k,o=[s.world(f,n)[:3,3] for n in [n1,n2,n3]]
 u,v,w=[s.P[n] for n in [n1,n2,n3]]
 l1=np.linalg.norm(v-u);l2=np.linalg.norm(w-v)
 d=np.clip(np.linalg.norm(target-a),abs(l1-l2)+.0001,l1+l2-.00006)
 axis=norm(target-a);pole=k-a
 h=(l1*l1-l2*l2+d*d)/(2*d)
 knee=a+h*axis+norm(pole-axis*np.dot(axis,pole))*np.sqrt(max(0.,l1*l1-h*h))
 dest=a+axis*d
 for n,p,q,vec,vec2 in [(n1,u,a,k-a,knee-a),(n2,v,knee,o-k,dest-knee)]:
  idx=s.idx[n];r=minimal(vec,vec2)@s.M[f-1,idx,:3,:3]
  s.M[f-1,idx]=T(r,q-r@p)
 R=original[:3,:3]
 s.M[f-1,s.idx[n3]]=T(R,dest-R@w)
def rise(s):
 # The fingertip comes first. The shoulder compresses, then the head responds.
 for f,(press,look) in zip(np.arange(4508,4569),keys([(4508,0,0),(4514,.23,.0),(4520,1.,.31),(4525,.91,.59),(4532,.69,.95),(4544,.11,1.),(4553,0,.47),(4568,0.,0.)],np.arange(4508,4569))):
  shoulder=s.world(f,'S.arm.L')[:3,3]
  move(s,f,'S.arm.L',T(v=np.array([.0014,.0042,-.0034])*press)@at(shoulder,rot('x',.017*press)))
  neck=s.world(f,'S.neck')[:3,3]
  move(s,f,'S.neck',at(neck,rot('z',.026*look)@rot('y',.047*look)))
 # Shift toward the planted foot before uncoiling, lift the other foot, coast through upright and settle.
 path=[(4548,0.,0.,0.,0.,0.),(4562,-.007,-.012,-.006,-.014,.003),
 (4569,-.039,-.027,-.034,-.072,.008),(4576,-.062,-.036,-.031,-.097,.026),
 (4583,-.064,-.029,-.014,-.064,.016),(4594,-.029,-.009,-.004,-.021,.007),
 (4602,.002,.004,-.004,.021,-.004),(4608,.002,.005,-.004,.015,-.003),
 (4615,-.003,.001,-.002,-.009,.004),(4622,.001,-.002,-.001,.003,-.002),(4635,0.,0.,0.,0.,0.)]
 ff=np.arange(4548,4636)
 feet={sd:[s.world(f,'S.foot.'+sd)[:3,3] for f in (4548,4635)] for sd in 'LR'}
 for f,(x,y,z,lean,roll) in zip(ff,keys(path,ff)):
  feetR={sd:s.M[f-1,s.idx['S.foot.'+sd]].copy() for sd in 'LR'}
  move(s,f,'S.hip',T(v=np.array([x,y,z])))
  hip=s.world(f,'S.hip')[:3,3];neck=s.world(f,'S.neck')[:3,3]
  move(s,f,'S.chest',at(hip,rot('x',roll)@rot('y',lean)))
  move(s,f,'S.neck',at(s.world(f,'S.neck')[:3,3],rot('y',-.432*lean)@rot('x',-.39*roll)))
  for sd in 'LR':
   t=smooth(4551,4571,f) if sd=='L' else smooth(4577,4598,f)
   h=np.sin(t*np.pi)*(.038 if sd=='L' else .044)
   start,end=feet[sd]
   aim=start+(end-start)*t+Z*h
   plant(s,f,sd,feetR[sd],aim)
 # Damped cloth lag near the start and the stop, expressed on the native hem/lap controls.
 for f in range(4554,4659):
  q=f-4601;fade=smooth(4554,4570,f)*(1.-smooth(4639,4659,f))
  for j,n in enumerate(['S.hem0','S.hem1','S.hem2','S.lap']):
   phase=j*.449
   damp=np.exp(-max(0.,q)/12.)*np.sin(.352*q+phase)*smooth(-5,2,q)
   running=np.sin((q+35.)*.13+phase)*(1.-smooth(-6,1,q))
   lag=(.029*damp+.018*running)*fade
   if n=='S.lap':lag*=.522
   m=s.M[f-1,s.idx[n]].copy();s.M[f-1,s.idx[n]]=m@at(s.P[n],rot('x',lag)@rot('y',lag*.442))
def swing(s):
 # Independent second-order responses to the acceleration of the cloth supporting each cord.
 chest=s.idx['S.chest']
 active=np.arange(4295,6666)
 for j,n in enumerate(['S.cord.R','S.cord.L','S.cord.drop']):
  anchor=s.P[n];m=s.M[active,chest].astype('d');s.M[active,s.idx[n]]=m
  tip=anchor+np.array([0.,-.127,-.216])
  trajectory=apply(m,tip);velocity=np.gradient(gaussian_filter1d(trajectory,2.43,axis=0),axis=0)*24.
  accel=np.gradient(velocity,axis=0)*24.
  omega=[11.35,10.63,9.27][j];damping=[.322,.304,.274][j]
  x=np.zeros(3);v=np.zeros(3)
  for a,i in enumerate(active):
   f=i+1;envelope=smooth(4539,4566,f)*(1.-smooth(4667,4693,f))+smooth(4731,4759,f)*(1.-smooth(4852,4881,f))
   if envelope<=0:continue
   force=np.clip(-m[a,:3,:3].T@accel[a],-7.,7.)*.53
   for _ in range(6):
    v+=(force-2*damping*omega*v-omega**2*x)/144.
    x+=v/144.
   d=np.tanh(x/.033)*np.array([.022,.025,.012])*envelope
   if d[1]>.0:d[1]*=.409
   r=rot('x',d[1]*1.43)@rot('y',-d[0]*1.29)@rot('z',d[0]*.416)
   s.M[i,s.idx[n]]=m[a]@T(v=d*.67)@at(anchor,r)
def shoulder_tree(s,f,sh):
 v,tri=sh;q=deform(s,v,f)
 ns=np.zeros_like(q)
 for j in range(4):
  w=v[:,20+j];active=w>1.e-7
  a=s.M[f-1,v[active,16+j].astype('i'),:3,:3]
  ns[active]+=w[active,None]*np.einsum('nij,nj->ni',a,v[active,4:7])
 # Deltoid winding in this source is reversed. Orient the normals from the bone axis.
 start=central(s,f,'S','arm');end=central(s,f,'S','fore')
 e=norm(end-start);rad=q-start-np.clip((q-start)@e,0.,np.linalg.norm(end-start))[:,None]*e
 normals=norm(ns)*np.where(np.sum(rad*ns,axis=1)>0,1.,-1.)[:,None]
 tree=cKDTree(q)
 def clearance(x):
  dist,idx=tree.query(x)
  sign=np.sum((x-q[idx])*normals[idx],axis=1)
  return np.where(dist<.042,sign,dist)
 return clearance
def touch(s):
 sh=shoulder_mesh(s);sets=partitions(s,'Y');v,_=handIndex(s,'Y')
 frames=np.arange(4498,4562);sol=np.zeros((len(frames),5));original=[]
 for ix,f in enumerate(frames):
  diff=keys([(4498,0,0,0),(4505,.001,.003,.003),(4514,.005,.002,.003),(4525,.005,.002,.002),(4531,.004,.001,.002),(4538,.003,-.009,.005),(4544,.001,-.025,.008),(4550,.0,-.031,.006),(4556,.0,-.015,.003),(4561,.0,0,0)],f)
  goal=central(s,f,'Y','hand')+diff
  adjust_arm(s,f,'Y',goal)
  clear=shoulder_tree(s,f,sh);H=s.hand(f,'Y');axis=H[:3,0]
  orig=skin(s,f,'Y')
  for j,d in enumerate(digits):
   n=name('Y',d+'0');pivot=central(s,f,'Y',d+'0')
   use=sets[j];vtx=v[use]
   # Rotation is shared by the proximal, middle and distal phalanges. Keep the wrist weights fixed.
   fixed=pt(s.M[f-1,s.idx['Y.hand.R']],vtx[:,:3])*vtx[:,20,None]
   anchor=fixed+pivot*(1.-vtx[:,20,None]);offset=orig[use]-anchor
   g=clear(orig[use]).min()
   touch_frame=[4513,4509,4510,4512,4515][j]
   w=smooth(4500+j,touch_frame,f)*(1.-smooth(4533,4552,f))
   target=[.00143,.00078,.00056,.00082,.00155][j]+.00039*(1.-smooth(4510,4521,f))
   goal=max(.00045,g)*(1.-w)+target*w+.02*smooth(4535,4553,f)*(1.-smooth(4554,4561,f))
   lo,hi=-.326,.392
   for _ in range(10):
    angle=(lo+hi)*.5
    test=anchor+offset@pivot_axis(axis,angle).T
    gap=clear(test).min()
    if gap>goal:lo=angle
    else:hi=angle
   sol[ix,j]=.5*(lo+hi)
 sol=gaussian_filter1d(sol,.94,axis=0)
 for ix,f in enumerate(frames):
  axis=s.hand(f,'Y')[:3,0]
  for j,d in enumerate(digits):
   v=central(s,f,'Y',d+'0');w=smooth(4498,4506,f)*(1.-smooth(4553,4561,f))
   move(s,f,name('Y',d+'0'),at(v,pivot_axis(axis,sol[ix,j]*w)))
  if 4508<=f<=4544:
   contact_weights=smooth(4508,4518,f)*(1.-smooth(4533,4544,f))
   point=pt(s.hand(f,'Y'),np.array([.001,.018,-.135]))
   s.U[f-1,16]=[*point,contact_weights*.793]
 print('contact rotation degrees',np.rad2deg(sol).min(0).round(2),np.rad2deg(sol).max(0).round(2))
def run(s):
 rise(s);touch(s);swing(s)
if __name__=='__main__':
 s=Stage(2,'tuned');s.src=openanim(s.d/'tuned.anim','r+');s.M=s.src[:,88:].reshape(len(s.src),-1,4,4).swapaxes(2,3);s.U=s.src[:,:88].reshape(-1,22,4)
 base=Stage(2,'source')
 s.M[4497:4890]=base.M[4497:4890];s.U[4497:4563,16]=base.U[4497:4563,16]
 run(s);s.src.flush()
 sh=shoulder_mesh(s);sets=partitions(s,'Y')
 for f in [4503,4508,4511,4514,4519,4527,4532,4536,4540,4544,4550,4555]:
  clr=shoulder_tree(s,f,sh)(skin(s,f,'Y'))
  print(f,np.round([clr[i].min()*1000 for i in sets],1))
