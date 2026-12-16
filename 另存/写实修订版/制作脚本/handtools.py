from probe import *
def pair(c):return ('R',-1) if c=='Y' else ('L',1)
def name(c,n):return c+'.'+n+'.'+pair(c)[0]
def central(s,f,c,part):
 n=name(c,part);return pt(s.M[f-1,s.idx[n]],s.P[n])
def palmRest(s,c):return T(rot('z',pair(c)[1]*np.pi*.5),s.P[name(c,'hand')])
def handIndex(s,c):
 if not hasattr(s,'digitdata'):s.digitdata={}
 if c not in s.digitdata:
  v,faces=s.mesh(6 if c=='Y' else 37)
  joints=id_tree(s,name(c,'hand'))
  mask=(v[:,7]==20)&np.isin(v[:,16],joints)
  idx=np.cumsum(mask)-1
  verts=v[mask];faces=idx[faces[mask[faces].all(1)]]
  s.digitdata[c]=(verts,faces)
 return s.digitdata[c]
def deform(s,v,f):
 mats=s.M[f-1]
 p=v[:,:3];out=np.zeros((len(v),3),'d')
 for j in range(4):
  w=v[:,20+j];mask=w>1e-7
  a=mats[v[mask,16+j].astype('i')]
  out[mask]+=w[mask,None]*(np.einsum('nij,nj->ni',a[:,:3,:3],p[mask])+a[:,:3,3])
 return out
def skin(s,f,c,local=False,skip=1):
 v,faces=handIndex(s,c);q=deform(s,v[::skip],f)
 return pt(np.linalg.inv(s.hand(f,c)),q) if local else q
if __name__=='__main__':
 s=Stage(2,sys.argv[1] if len(sys.argv)>1 else 'original')
 for c in 'YS':
  print(c,'pivots',np.round([pt(np.linalg.inv(palmRest(s,c)),s.P[name(c,d+'0')])for d in ['thumb','index','middle','ring','little']],4))
  for f in [5460,5481,5494,5498,5505,5511,5518,5524,5535,5551,5557,5577,5596,5624,5646,5764,6386]:
   h=s.hand(f,c);d=h[:3,3];e=central(s,f,c,'fore');p=central(s,f,c,'arm')
   print(f,*[np.rint(q*1000).astype(int)for q in (d,e)],'n',np.round(h[:3,1],2),'f',np.round(-h[:3,2],2), 'bend',round(np.degrees(np.arccos(np.clip(norm(d-e)@norm(-h[:3,2]),-1,1)))))

def minimal(a,b):
 a=norm(a);b=norm(b);n=np.cross(a,b);k=np.linalg.norm(n)
 if k<1e-8:return np.eye(3) if np.dot(a,b)>0 else rot('x',np.pi)
 return pivot_axis(n/k,np.arctan2(k,np.dot(a,b)))
def blendrr(a,b,w):
 return R.from_rotvec(R.from_matrix(b@a.T).as_rotvec()*w).as_matrix()@a
def orientation(fwd,tilt):
 f=norm(np.array(fwd));up=norm(Z-f*f[2]);n=pivot_axis(f,tilt)@up
 return np.stack([np.cross(n,-f),n,-f],1)
def adjust_arm(s,f,c,goal,basis=None,pole=None):
 # Solve with the upper- and forearm rest lengths, using the previous elbow plane as the pole.
 i=f-1;arm=name(c,'arm');fore=name(c,'fore');hand=name(c,'hand')
 A,E,W=[s.P[q] for q in (arm,fore,hand)]
 l1=np.linalg.norm(E-A);l2=np.linalg.norm(W-E)
 a,e,w=[central(s,f,c,t) for t in ['arm','fore','hand']]
 bend=e-a if pole is None else np.asarray(pole)
 u=norm(goal-a);d=np.clip(np.linalg.norm(goal-a),abs(l1-l2)+.0001,l1+l2-.00012)
 h=(l1**2-l2**2+d*d)/(2*d)
 elbow=a+h*u+norm(bend-u*np.dot(bend,u))*np.sqrt(max(.0,l1*l1-h*h))
 wrist=a+d*u
 cur=s.M[i,s.idx[arm]];r=minimal(e-a,elbow-a)@cur[:3,:3]
 s.M[i,s.idx[arm]]=T(r,a-r@A)
 if basis is None:basis=s.hand(f,c)[:3,:3]
 if c=='Y' and 5468<=f<=5625:
  # Withdraw along the forearm tangent, without bending back to the former camera-facing gesture.
  forward=-basis[:,2];reach=norm(wrist-elbow);angle=np.arccos(np.clip(reach@norm(forward),-1,1))
  cap=np.radians(30.5);over=max(0.,angle-cap)
  ease=smooth(5468,5484,f)*(1.-smooth(5604,5625,f))
  if over>0:basis=pivot_axis(norm(np.cross(forward,reach)),over*ease)@basis
 old=s.M[i,s.idx[hand]].astype('d')
 rotw=basis@palmRest(s,c)[:3,:3].T
 # Match twist along the forearm axis, so only flexion is taken at the wrist.
 r=minimal(rotw@(W-E),wrist-elbow)@rotw
 s.M[i,s.idx[fore]]=T(r,elbow-r@E)
 delta=T(rotw,wrist-rotw@W)@np.linalg.inv(old)
 js=id_tree(s,hand);s.M[i,js]=delta@s.M[i,js]
def grips(s,f,c,angles,spread=.4,blend=1.):
 sd,sign=pair(c);B=palmRest(s,c)[:3,:3];i=f-1
 for a,d in enumerate(('thumb','index','middle','ring','little')):
  P=s.M[i,s.idx[name(c,'hand')]].astype('d')
  fan=-sign*(2.-a)*(.055*spread-.047*max(0.,angles[a]))
  current=P[:3,:3]
  for j,rate in enumerate((.91,1.017,.55)):
   n=name(c,d+str(j));ix=s.idx[n];v=s.P[n];ang=angles[a]
   if a==0:
    m=rot('z',-sign*(.129+ang)*(j==0))@rot('y',-sign*(ang*2.776+.056)*(1.-.29*j))@rot('x',-.04+ang*.51)
   else:
    m=rot('y',-fan if j==0 else 0.)@rot('z',-sign*.074*(a-2.311)*(j==0))@rot('x',ang*rate-.06*j)
   orig=s.M[i,ix,:3,:3].astype('d')
   m=B@m@B.T
   if blend<1.:m=blendrr(np.linalg.inv(current)@orig,m,blend)
   P=P@at(v,m);current=orig
   s.M[i,ix]=P
def resize_hand(s,c,sd,k,frames):
 n=c+'.hand.'+sd
 ids=id_tree(s,n);x=s.P[n];sc=at(x,np.eye(3)*k)
 for f in frames:
  i=f-1
  M=s.M[i,s.idx[n]].astype('d')
  delta=M@sc@np.linalg.inv(M)
  s.M[i,ids]=delta@s.M[i,ids]
def height_field(p,tri,xz,limit=2.,fallback=None):
 # Topmost barycentric hit in a palm-local section, with an optional ceiling for curled fingers.
 p=np.asarray(p,dtype=float);q=p[tri];xy=q[:,:,[0,2]]
 xz=np.atleast_2d(xz);low=xy.min(1);high=xy.max(1)
 result=np.empty(len(xz))
 for i,v in enumerate(xz):
  use=(low[:,0]<=v[0])&(low[:,1]<=v[1])&(high[:,0]>=v[0])&(high[:,1]>=v[1])
  a,b,c=(xy[use]).transpose(1,0,2)
  det=(b[:,1]-c[:,1])*(a[:,0]-c[:,0])+(c[:,0]-b[:,0])*(a[:,1]-c[:,1])
  valid=abs(det)>1.e-12;det[~valid]=1.
  w0=((b[:,1]-c[:,1])*(v[0]-c[:,0])+(c[:,0]-b[:,0])*(v[1]-c[:,1]))/det
  w1=((c[:,1]-a[:,1])*(v[0]-c[:,0])+(a[:,0]-c[:,0])*(v[1]-c[:,1]))/det
  w2=1.-w0-w1;good=valid&(w0>-.0001)&(w1>-.0001)&(w2>-.0001)
  y=(q[use,:,1]*np.stack([w0,w1,w2],1)).sum(1)
  good&=(y<limit)
  if good.any():result[i]=np.max(y[good])
  elif fallback is not None:result[i]=fallback
  else:result[i]=np.nan
 return result
