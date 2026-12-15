from studio import *
from pathlib import Path
def data(src):
 m=json.load(open(src+'.json'));b=m['bones']
 off=16*(len(m['groups'])+1)
 v=np.memmap(src+'.mesh','f','r',shape=(m['n'],16),offset=off)
 f=np.memmap(src+'.mesh','i','r',shape=(m['tri'],3),offset=off+m['n']*64)
 return m['groups'],b,v,f
def parts():
 g=Craft();actor={}
 def insert(src,j,mask):
  groups,labels,v,f=src
  title,_,i,k=groups[j]
  n,h=groups[j+1][2:] if j+1<len(groups) else (len(v),len(f))
  v=v[i:n].copy();f=np.array(f[k:h])-i
  old=np.unique(v[:,3]).astype('i')
  trans=np.zeros(len(labels),'i')
  pref=labels[old[0]].split('.')[0]+'.'
  g.group(title,mask,pref)
  for m,name in enumerate(labels):
   if not name.startswith(pref):continue
   ix=g.bindex(name[len(pref):]);trans[m]=ix
  v[:,3]=trans[v[:,3].astype('i')]
  actor[pref[:-1]]=v
  g.v.append(v);g.f.append(f+g.n);g.n+=len(v);g.tri+=len(f)
 ds=data('design')
 for i in range(4):insert(ds,i,1<<i)
 insert(data('sun'),5,32)
 insert(ds,4,16)
 g.save('port')
 return g,actor

def at_frame(g,Vt,role,j,mask):
 flight=j==4
 if j==1:b=model(role)
 else:
  b=pose(role,1.27,(0,0,0),1,0.,headpos=(4.842,.0,2.944) if flight else (3.703,.0,4.796),headR=(.049 if flight else .075,.0,.0),op=.808,glance=-.164,dip=.058,jaw=.053,fold=.38 if j==2 else .044 if flight else .726,air=float(flight),beat=.22 if flight else .335,breath=.22,curl=.084 if flight else .278,tip=.141,cycle=.75)
 angle=[V(3.6,-28.14,3.46),V(3.82,-6.5 if role!='Z' else 6.5,.67),V(32.,.001,2.8),V(-27.52,-11.59,9.83),V(3.57,-2.84,34.6)][j]
 if j!=1:
  mats=np.stack([b.get(k,np.eye(4)) for k in g.bones]).astype('f')
  v=Vt[::2]
  m=mats[v[:,3].astype(int)]
  P=np.einsum('mij,mj->mi',m[:,:3,:3],v[:,:3])+m[:,:3,3]
  # Optical alignment only, retaining foreshortening at the nose and tail.
  target=V(-1.,0,3.28)
  fw=unit(-angle);rt=unit(np.cross(fw,Z));up=unit(np.cross(rt,fw))
  R=V([rt,up,fw])
  eye=target+angle
  for k in range(4):
   view=(P-eye)@R.T
   xy=view[:,:2]/view[:,2:3]
   center=(xy.min(0)+xy.max(0))*.5
   drift=R[:2].T@center*np.linalg.norm(angle)
   eye+=drift;target+=drift
  occ=abs(xy).max(0)*[9/16,1.]
  ratio=[.894,1.,.842,.858,.895][j]
  fov=math.degrees(2*math.atan(max(occ)/ratio))
  print(role,j,'occupancy',np.round(occ/max(occ)*ratio,2),'fov',round(fov,2))
 else:
  target=V(3.118,-.3 if role!='Z' else .21,4.982)
  eye=target+angle
  fov=33.15 if role in 'NDR' else 30.9
 key=[(.457,.588,.661),(.473,.351,.691),(.562,.576,.579),(.146,.741,.673),(.591,.662,.493)][j]
 boost=1.42 if role=='D' else 1.
 U=camera(eye,target,fov,mode=2,mask=mask+(16 if j in (0,2,3) else 0),sun=key,power=3.132*boost,fog=.00155 if j!=1 else .004,sc=(-.2,0,3.88),extent=14.6 if j!=1 else 9.,exposure=boost*1.018,blur=.85 if j!=1 else 1.571,t=1.52)
 U[11]=[5.032,-4.207,7.88,15.952];U[12]=[-3.94,-4.183,7.,-33.211]
 if j==3:U[11]=[-5.,-4.54,7.34,23.]
 if role=='D':U[11,3]=-44.;U[12,3]=9.
 return U,b
g,actor=parts()
frames=[at_frame(g,actor[role],role,j,mask) for role,mask in zip('NTZRD',[1,2,4,8,32]) for j in range(5)]
save_anim('portrait',list(g.bones),frames)
