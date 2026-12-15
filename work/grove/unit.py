from skin import *
from story import people,OUT
import itertools
# one bit per independently framed unit
maskOf={k:1<<i for i,k in enumerate('YNAKS')}
HALL,GLADE,TREE,CAMP,HOUR,SPELL,LEAVES,SOIL,DREAM,FIGURES,MOTH,CLIFF,DAIS,WATCHER,FALLEN,ABYSS,ROOTS,BOWER,HOOD=[1<<i for i in range(5,24)]
person=lambda s:sum(maskOf[k] for k in set(s))
def collect(base,files):
 # Streaming concatenation keeps peak memory bounded even for very large sets.
 coord={};n=t=0;joints={};bones=[];groups=[];flags={}
 for name in files:
  meta=json.loads(Path(name+'.json').read_text())
  assert not set(meta['bones']).intersection(bones),name
  assert not (set(meta['bones'])-set(meta['joints'])),name
  coord[name]=(n,t,len(bones))
  joints.update(meta['joints']);flags.update(meta['flags'])
  bones.extend(meta['bones'])
  for nm,mask,i,k in meta['groups']:groups.append([nm,mask,n+i,t+k])
  n+=meta['n'];t+=meta['tri']
 assert len(groups)==len(set(x[0] for x in groups))
 print(base,'parts',files,n,t,len(bones),len(groups),flush=True)
 with open(base+'.mesh','wb') as out:
  out.write(struct.pack('4I',n,t,len(bones),len(groups)))
  for i,(nm,mask,st,tr) in enumerate(groups):
   ent=groups[i+1][3] if i<len(groups)-1 else t
   out.write(struct.pack('4I',mask,3*tr,3*(ent-tr),flags.get(nm,0)))
  for name,(start,fs,j) in coord.items():
   _,v,f=maps(name)
   if j==0:v.tofile(out);continue
   for a in range(0,len(v),262144):
    q=v[a:a+262144].copy();q[:,3]+=j;q[:,16:20]+=j
    q.tofile(out)
  for name,(start,fs,j) in coord.items():
   _,v,f=maps(name)
   for a in range(0,len(f),524288):(f[a:a+524288]+start).astype('i').tofile(out)
 Path(base+'.json').write_text(json.dumps(dict(n=n,tri=t,bones=bones,groups=groups,joints=joints,flags=flags),ensure_ascii=False))
def start(g,name,mask,code,fl=0):
 g.group(name,mask,code+'.');g.joint('root')
 if fl:g.flags[name]=fl
def circle(a):return V([cos(a),sin(a),0])
def orb(g,p,d,c,k,n=12,m=7,R=I):
 g.orb(p,[d]*3 if np.ndim(d)==0 else d,c,k,R=R,n=n,m=m)
def twist(g,path,r,col,k=50,n=16,q=None,up=Z,tex=1.,rib=.05,wave=1.,rng=0):
 P=V(path);q=q or len(P);r=np.asarray(r)
 if r.ndim==0:r=np.full(len(P),r)
 if r.ndim==1:r=np.stack([r,r],1)
 P=samples(P,q,'pchip');R=samples(r,q,'pchip')
 tang=unit(np.gradient(P,axis=0))
 Y0=unit(np.cross(up,tang))
 if abs(tang[0]@up)>.994:Y0[0]=triad(tang[0])[:,1]
 for i in range(1,q):Y0[i]=unit(Y0[i-1]-tang[i]*(tang[i]@Y0[i-1]))
 Z0=np.cross(tang,Y0)
 T,Vv=np.meshgrid(np.linspace(0,1,q),np.linspace(0,2*pi,n+1),indexing='ij')
 D=np.r_[0,np.cumsum(np.linalg.norm(np.diff(P,axis=0),axis=1))][:,None]
 D=np.broadcast_to(D,T.shape)
 Vv=Vv+wave*(.235*np.sin(5.*T+rng)+T*.947)
 rid=1.+rib*(np.sin(6.*Vv+T*4.1)+.654*np.sin(13.*Vv+rng-T*5.31)+.493*np.cos(7.*Vv-T*2.1))
 z=R[:,1:2]*np.sin(Vv)*rid;x=R[:,0:1]*np.cos(Vv)*rid
 B=P[:,None,:]+x[:,:,None]*Y0[:,None,:]+z[:,:,None]*Z0[:,None,:]
 err=unit(x[:,:,None]*Y0[:,None,:]+z[:,:,None]*Z0[:,None,:])
 norm=unit(np.cross(np.gradient(B,axis=1),np.gradient(B,axis=0)))
 norm[:,0]=norm[:,-1]=unit(norm[:,0]+norm[:,-1])
 W=Vv-rng*.315
 aux=np.stack([W*np.mean(R)*tex,.947*D*tex+rng*.37,np.full_like(D,.84)],2)
 color=rgb(col)*np.clip(1.+.057*np.sin(3.*Vv+rng)+.81*(rid-1.),.52,1.33)[...,None]
 g.grid(B,color,k,loop=False,norm=norm,aux=aux)
def disk(g,c,r,zs,cols,k,n=88):
 # radial profile from bottom to top
 p=np.linspace(0,2*pi,n+1)[None,:]
 rs=np.array(r)[:,None];z=np.array(zs)[:,None];zz=np.broadcast_to(z,(len(r),n+1))
 u=np.broadcast_to(p,zz.shape);v=np.broadcast_to(rs,zz.shape)
 points=np.stack([rs*np.cos(p),rs*np.sin(p),zz],2)+c
 aux=np.stack([u*v.max()*.67,zz*2.+v*.74,np.full_like(v,.97)],2)
 g.grid(points,cols,k,loop=False,aux=aux)
def finalize(g,file,ao=0,scale=1.,strength=.5):
 g.save(file)
 assert not (set(g.bones)-set(g.pivots)),set(g.bones)-set(g.pivots)
 if ao:
  import occlude
  _,v,f=maps(file)
  prior=v[:,8:11].copy()
  occlude.bake(file,ao,scale=scale)
  _,v,f=maps(file,True)
  ix=~np.isin(v[:,7],[6,12,14,17,19,21,54,57,60,61,62,63,65,68])
  v[:,8:11]=paint(prior,v[:,8:11],np.where(ix,strength,0.))
  v.flush()
def reportframes(name,mesh,fr):
 save_anim(name,json.loads(Path(mesh+'.json').read_text())['bones'],fr)
if __name__=='__main__':collect(sys.argv[1],sys.argv[2:])
