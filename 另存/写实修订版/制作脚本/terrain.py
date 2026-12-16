"""Rebuild both instances of Hyjal from the production mesh. All output is generated in the revision cache."""
from stage import *
rng=np.random.default_rng(6841)
def bind(p,n,c,mat,j):
 v=np.zeros((len(p),16),'f');v[:,:3]=p;v[:,3]=j;v[:,4:7]=n;v[:,7]=mat;v[:,8:11]=c;return v
def join(parts):
 vs=[];fs=[];offset=0
 for v,f in parts:
  vs.append(v);fs.append(f+offset);offset+=len(v)
 return np.vstack(vs).astype('f'),np.vstack(fs).astype('i')
def step(v,f):
 # Midpoints shared by uphill and downhill triangles. Scale fracture displacement with edge length.
 edges=np.sort(np.vstack([f[:,[0,1]],f[:,[1,2]],f[:,[2,0]]]),axis=1)
 ef=edges.astype('int64');n=len(v)
 keys,idx=np.unique(ef[:,0]*n+ef[:,1],return_inverse=True)
 edges=np.column_stack([keys//n,keys%n]);i,j=edges.T
 mid=(v[i]+v[j])*.5
 tilt=norm(mid[:,4:7]);length=np.linalg.norm(v[i,:3]-v[j,:3],axis=1)
 grain=rng.normal(0,1.,len(mid)).clip(-2.01,2.01)
 q=mid[:,:3];bedding=np.sin(.42*q[:,0]+.19*q[:,1]+.72*q[:,2])+.3*np.cos(1.2*q[:,1]-.87*q[:,2])
 mid[:,:3]+=tilt*((.082*grain+.057*bedding)*np.minimum(8,length))[:,None]
 mid[:,8:11]*=np.clip(1.+grain[:,None]*.074,.79,1.19)
 u,w,z=(idx+n).reshape(3,-1);a,b,c=f.T
 v=np.vstack([v,mid])
 f=np.vstack((np.column_stack([a,u,z]),np.column_stack([u,b,w]),np.column_stack([w,c,z]),np.column_stack([u,w,z])))
 p=v[:,:3]
 normal=norm(np.cross(p[f[:,1]]-p[f[:,0]],p[f[:,2]]-p[f[:,0]]))
 sign=np.where(np.sum(normal*v[f[:,0],4:7],axis=1)>0,1.,-1.)
 acc=np.zeros_like(p)
 for k in range(3):np.add.at(acc,f[:,k],normal*sign[:,None])
 v[:,4:7]=norm(norm(acc)*.71+v[:,4:7]*.29)
 return v,f
def conifers(centers,h,lean):
 # Individual branches with two ranks of drooping laterals. Maintain the silhouettes of the source trees.
 c=len(h);n=15;rad=9
 g=np.meshgrid(np.arange(c),np.arange(n),np.arange(rad),indexing='ij')
 i,r,a=[t.ravel() for t in g];sz=h[i,None]
 t=(r[:,None]+rng.uniform(-.28,.28,(len(r),1)))/n;z=.13+.839*t
 p=centers[i]+sz*(Z+lean[i])*z
 phi=(a*2*np.pi/rad+r*2.47+i*1.3+rng.uniform(-.26,.26,len(r)))
 d=np.column_stack([np.cos(phi),np.sin(phi),np.zeros(len(r))]);l=np.cross(Z,d)
 width=sz*(.163-.146*t)*rng.uniform(.58,1.38,(len(r),1))
 q=p+width*(d+Z*rng.uniform(-.56,.11,(len(r),1)))
 m=p+width*(d*.59-Z*.226)
 pts=[p,m,q]
 for side in [-1,1]:
  pts+=[p+width*(d*.34+l*side*.39-Z*.266),m+width*(l*side*.229+d*.29-Z*.093)]
 pts+=[q+width*(d*.18+Z*.114)]
 corners=np.stack(pts,1);nrm=norm(np.broadcast_to(.54*d[:,None,:]+Z,corners.shape)+rng.normal(0,.233,corners.shape))
 col=np.array([.149,.217,.22])*(.721+.377*z+rng.uniform(-.171,.259,z.shape))
 snow=smooth(.628,.954,t)*rng.uniform(.1,.822,t.shape)
 leaf=np.stack([col*.57,col*1.06,col*1.13,col*.85,col*.78,col*.96,col*.97,col*1.19],axis=1)
 leaf+=np.array([.192,.227,.244])*snow[:,None,:]*rng.uniform(.33,1.23,(len(p),8,1))
 v=bind(corners.reshape(-1,3),nrm.reshape(-1,3),leaf.reshape(-1,3),10,0)
 f=np.array([[0,1,3],[3,1,4],[1,2,4],[2,7,4],[0,5,1],[5,6,1],[1,6,2],[2,6,7]])+np.arange(len(p))[:,None,None]*8
 # Two perpendicular opaque trunk ribbons, well inside the foliage.
 T=centers+(Z+lean)*h[:,None]*1.031
 rad=h[:,None]*.019
 a=centers
 trunk=np.stack([a-X*rad,a+X*rad,T,a-Y*rad,a+Y*rad],axis=1).reshape(-1,3)
 wood=bind(trunk,np.tile([0,1.,.1],(len(trunk),1)),np.array([.142,.124,.119]),10,0)
 tx=np.array([[0,1,2],[3,4,2]])+np.arange(c)[:,None,None]*5
 return join([(v,f.reshape(-1,3)),(wood,tx.reshape(-1,3))])
def hills(v,f):
 rocks=v[:,7]==8
 idx=np.cumsum(rocks)-1
 ridge=step(v[rocks].copy(),idx[f[rocks[f[:,0]]]])
 keep=[];h=[];lean=[]
 edges=np.where(np.diff(np.r_[False,~rocks,False].astype(int))!=0)[0]
 for a,b in edges.reshape(-1,2):
  lengths=[642,231,231,231,642,231,231,231,642,231,231,231,642,231] if b-a==4878 else [642]*5
  for count in lengths:
   q=v[a:a+count,:3];a+=count
   w=21 if count==642 else 11
   base=q[:w].mean(0);top=q[(-w-12 if w==21 else -w):(-12 if w==21 else None)].mean(0)
   height=(top[2]-base[2])/.827
   direction=(top-base)/height;direction[2]=0
   keep.append(base-(direction+Z)*height*.194);h.append(height);lean.append(direction)
  assert a==b
 trees=conifers(np.array(keep),np.array(h),np.array(lean))
 return join([ridge,trees])
def tube(path,radius,color,kind=3,side=9):
 p=np.array(path);t=norm(np.gradient(p,axis=0))
 q=np.broadcast_to(Y,p.shape).copy();q[np.abs(t[:,1])>.996]=Z
 x=norm(np.cross(t,q));y=np.cross(t,x)
 theta=np.arange(side)*np.pi*2./side
 n=x[:,None]*np.cos(theta)[:,None]+y[:,None]*np.sin(theta)[:,None]
 r=np.broadcast_to(np.array(radius),len(p))
 v=bind((p[:,None]+r[:,None,None]*n).reshape(-1,3),n.reshape(-1,3),color,kind,1)
 g=np.arange(side*len(p)).reshape(-1,side)
 a=g[:-1].ravel();b=np.roll(g,-1,axis=1)[:-1].ravel()
 f=np.vstack([np.stack([a,b,b+side],1),np.stack([a,b+side,a+side],1)])
 return v,f
def dial(v,f):
 origin=np.array([-1.,12.86,.15]);gold=np.array([.734,.498,.247]);bronze=np.array([.396,.251,.138]);patina=np.array([.195,.324,.283])
 parts=[(v,f)]
 def radial(a):return X*np.cos(a)+Z*np.sin(a)
 def ring(o,r,t,col,N=44,j=3,lo=.0,hi=np.pi*2):
  parts.append(tube([o+radial(a)*r for a in np.linspace(lo,hi,N+1)],t,col,j))
 # Broken sundial's top keystone is carried by a perforated brace and its two retaining pins.
 for a in [1.515,1.66]:
  d=radial(a);p=origin+d*9.508
  parts.append(tube([p+d*x for x in [-.564,-.381,-.302,-.214,.235,.29,.362,.509]],[.083,.118,.14,.065,.073,.133,.125,.121],bronze))
  for r in [9.052,9.939]:
   ring(origin+d*r-Y*.118,.124,.039,gold,19)
   parts.append(tube([origin+d*r-Y*q for q in [.006,.183,.241]],[.078,.106,.038],gold))
 # A smaller armillary carried by the keystone.
 o=origin+Z*9.583-Y*.18
 ring(o,.508,.083,bronze);ring(o,.465,.032,gold)
 ring(o,.312,.046,patina)
 for j in range(8):
  d=radial(j*np.pi/4);parts.append(tube([o+d*x for x in [.137,.344,.43,.473]],[.016,.026,.036,.024],gold))
 parts.append(tube([o+Z*y for y in [-.213,-.037,.146,.223]],[.011,.153,.058,.009],gold,6))
 for sign in [-1,1]:
  for i in range(10):
   a=np.pi*.5+sign*(.036+i*.061)
   d=radial(a)
   parts.append(tube([origin-Y*.091+d*m for m in [8.309,8.449,8.523+(i%4==0)*.16]],[.024,.037,.009],gold))
  for i in range(6):
   a=np.pi*.5+sign*(.018+i*.116);d=radial(a)
   ring(origin-Y*.066+d*8.706,.132,.025,gold,19)
   ring(origin-Y*.083+d*8.706,.084,.024,patina,15)
 for radius in [8.127,9.216]:
  ring(origin+Y*.084,radius,.029,bronze,194,3,.177,np.pi-.177)
 return join(parts)
def save_mesh(s,tag,replace):
 d=s.d;nv,nt,nb,ng=np.fromfile(d/'original.mesh',np.uint32,4).tolist()
 meta=s.meta['meshes'];groups=np.fromfile(d/'original.mesh','I',ng*4,offset=16).reshape(-1,4)
 geo=[(replace[i] if i in replace else s.mesh(i)) for i in range(ng)]
 with open(d/(tag+'.mesh'),'wb') as fp:
  offs=np.r_[0,np.cumsum([len(f) for v,f in geo])]
  groups[:,1]=offs[:-1]*3;groups[:,2]=np.diff(offs)*3
  fp.write(struct.pack('4I',sum(len(v) for v,f in geo),offs[-1],nb+(3 if s.k==2 else 0),ng));groups.tofile(fp)
  for v,f in geo:v.astype('f',copy=False).tofile(fp)
  start=0
  for v,f in geo:
   (f.astype('i',copy=False)+start).tofile(fp); start+=len(v)
def make():
 s=Stage(1);replace={0:hills(*s.mesh(0)),1:dial(*s.mesh(1))}
 for i,(v,f) in replace.items():
  print(i,len(v),len(f));np.savez(s.d/('set%d.npz'%i),v=v,f=f)
 save_mesh(s,'tuned',replace)
if __name__=='__main__':make()
