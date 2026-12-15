from movement import *
def flock(g):
 g.group('十二名斥候',256,'群.')
 # Build the distant flock from the exact geometry of the two scouts.
 # Collapse nearby triangles without welding an eye to the skull or a wing to the body.
 ref=json.load(open('design.json'))
 points=np.memmap('design.mesh','f','r',offset=16*(len(ref['groups'])+1),shape=(ref['n'],16))
 tris=np.memmap('design.mesh','i','r',offset=16*(len(ref['groups'])+1)+64*len(points),shape=(ref['tri'],3))
 names=ref['bones'];side=np.array([1 if '.wingL' in k else 2 if '.wingR' in k else 0 for k in names])
 def proxy(code,j,count):
  a,b=ref['groups'][j:j+2]
  v=points[a[2]:b[2]];f=tris[a[3]:b[3]]-a[2]
  bone=v[:,3].astype('i');sg=side[bone]
  mats=pose(code,1.31*count,air=1,headpos=(4.82-.17*sin(count),.03,2.736+.329*sin(.49*count)),headR=(.06+.081*sin(count),-.051+.11*sin(.731*count),.032),jaw=.052,op=.827,glance=-.13,fold=0,beat=.029,tip=.051,curl=-.161,wave=.659*sin(count*.438),breath=.0)
  M=np.stack([mats.get(n,np.eye(4)) for n in names]).astype('f')[bone]
  pos=np.einsum('nij,nj->ni',M[:,:3,:3],v[:,:3])+M[:,:3,3]
  norm=unit(np.einsum('nij,nj->ni',M[:,:3,:3],v[:,4:7]))
  size=np.where(v[:,7]==7,.048,np.where(v[:,7]==5,.189,.132))[:,None]
  cluster=np.column_stack([np.round(pos/size),v[:,7],sg]).astype('i')
  cells,idx,rev=np.unique(cluster,axis=0,return_index=True,return_inverse=True)
  f=rev[f];match=np.all(f!=np.roll(f,1,axis=1),1)
  f=f[match]
  _,ir=np.unique(np.sort(f,1),axis=0,return_index=True);f=f[ir]
  ct=np.bincount(rev)
  def avg(x):return np.stack([np.bincount(rev,weights=q)/ct for q in x.T],1)
  out=np.column_stack([avg(pos),sg[idx],unit(avg(norm)),v[idx,7],avg(v[:,8:11]),np.zeros(len(idx)),avg(v[:,12:15]),np.zeros(len(idx))]).astype('f')
  sel=out[:,7]==7
  out[sel,7]=6
  return out,f.astype('i')
 shapes=[proxy('Z',2,0)]+[proxy('T',1,i) for i in range(1,4)]
 for i in range(12):
  name='scout%02d.'%i
  joints=[g.bindex(name+q) for q in ('root','R','L')]
  joints=[joints[0],joints[2],joints[1]]
  v,f=shapes[(i-1)%3+1 if i else 0];v=v.copy()
  v[:,3]=np.take(joints,v[:,3].astype('i'))
  v[:,8:11]*=V(.963+.113*cos(i*1.8),1.03+.086*sin(i*.331),.955+.074*sin(i))
  g.v.append(v);g.f.append(f+g.n)
  g.n+=len(v);g.tri+=len(f)
 print('scouts',[(len(v),len(f)) for v,f in shapes],flush=True)
