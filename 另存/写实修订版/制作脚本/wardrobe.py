"""Local edits to the native costume and rest mesh. Values in meters."""
from stage import *
from terrain import save_mesh
from scipy.spatial import cKDTree
from scipy.ndimage import gaussian_filter
def necklace(s):
 # Three supplementary deformers keep the original pose and expose the follow-through to an editor.
 data=json.loads((s.d/'original.json').read_text())
 ids=[];rig=next(v for k,v in data['rigs'].items() if '萨尔' in k)
 for lab,x,z in [('.R',-.19,1.796),('.L',.19,1.796),('.drop',0.,1.585)]:
  n='S.cord'+lab;i=len(data['names']);ids.append(i)
  b=dict(name=n,id=i,base=T(v=[x,-.173,z]).tolist(),parent=s.idx['S.chest'])
  rig.append(b);data['names'].append(n)
 (s.d/'extra.json').write_text(json.dumps(data,ensure_ascii=False))
 with (s.d/'source.anim').open('wb') as file:
  file.write(struct.pack('4I',7200,len(data['names']),88,0))
  for a in range(0,7200,180):
   extra=s.M[a:a+180,s.idx['S.chest']].transpose(0,2,1).reshape(-1,16)
   np.column_stack([s.src[a:a+180],extra,extra,extra]).tofile(file)
 return ids
def gemstones(s,j,ids):
 v,f=s.mesh(j);v=v.copy()
 ix=np.where(v[:,7]==48)[0].reshape(-1,1426)
 assert len(ix)==(13 if j==36 else 16)
 rng=np.random.default_rng(621+j)
 for b,block in enumerate(ix):
  p=v[block,:3];c=p.mean(0)
  q=v[block,12:15];d=norm(q);r=np.linalg.norm(p-c,axis=1)
  pick=np.array([[.298,.245,.229],[.257,.226,.206],[.373,.339,.273],[.249,.215,.207],[.297,.268,.226],[.214,.203,.202],[.368,.321,.251]])
  color=pick[(3*b+(1 if j==36 else 4))%7]
  # Worn flat mineral facets and a few chipped edges; holes at both end caps remain seated.
  w=1.-smooth(.725,.942,np.abs(d[:,2]))
  samples=norm(rng.normal(size=(27,3)));chisel=rng.uniform(.884,.988,27)
  rate=np.minimum(1.,1./np.max((d@samples.T)/chisel,axis=1))
  v[block,:3]=c+(p-c)*(1.-w*(1.-rate))[:,None]
  normal=v[block,4:7]
  angle=np.clip(.55*w*(1.-rate)*10.,0,.57)
  size=np.linalg.norm(p-c,axis=1)
  planes=norm(samples[np.argmax((d@samples.T)/chisel,axis=1)])
  Q=np.linalg.lstsq(q,p-c,rcond=None)[0]
  v[block,4:7]=norm(normal*(1.-angle[:,None])+norm(planes@Q)*angle[:,None])
  stage=1.0+.127*np.sin(8.*q[:,0]+.33*q[:,1]+3.26*q[:,2]+b)*np.cos(2.6*q[:,2]+.24*q[:,1])
  v[block,8:11]=color*stage[:,None]
 if j==36:
  first=ix[0,0]-263*11;assert np.all(v[first:ix[0,0],7]==24)
  rows=np.arange(first,len(v));q=v[rows,:3]
  suspend=smooth(.015,.265,-q[:,1])
  fall=smooth(.263,.393,-q[:,1])*(1.-smooth(.044,.208,np.abs(q[:,0])))
  arms=(1.-fall)*suspend
  along=smooth(-.058,.058,q[:,0])
  v[rows,16:20]=[s.idx['S.chest'],*ids]
  v[rows,20:24]=np.stack([1.-suspend*(1.-fall)-fall,arms*(1.-along),arms*along,fall],1)
  assert np.abs(v[rows,20:24].sum(axis=1)-1).max()<1.e-6
  np.savez(s.d/'edit36.npz',positions=v[:,:3],normals=v[:,4:7],colors=v[:,8:11],joint=v[:,16:20],weight=v[:,20:24],first=first)
 else:np.savez(s.d/f'edit{j}.npz',positions=v[:,:3],normals=v[:,4:7],colors=v[:,8:11])
 return v,f
def collar(s):
 # The sculpt and the chest use different baked occlusion and normals. Blend both through the seam.
 changes={}
 for j in [0,4]:
  v,f=s.mesh(j);v=v.copy();p=v[:,:3];z=p[:,2]
  m=(v[:,7]==(30 if j==0 else 20))&(abs(p[:,0])<.132)&(z>1.45)&(z<1.586)
  x,y,z=p[m].T
  f0=smooth(1.452,1.505,z)*(1.-smooth(1.537,1.582,z))*(1.-smooth(.078,.13,abs(x)))
  tint=np.array([.517,.442,.509])
  loc=v[m,8:11];soft=tint*(.91+.09*smooth(-.032,-.071,y))[:,None]
  v[m,8:11]=loc+(soft-loc)*(.925*f0[:,None])
  radius=norm(np.stack([x,y-.013,np.zeros_like(z)],1))
  tangent=norm(radius+Z*(.155+.61*(1.-smooth(1.496,1.544,z)))[:,None])
  v[m,4:7]=norm(v[m,4:7]+(tangent-v[m,4:7])*(.946*f0[:,None]))
  np.savez(s.d/f'edit{j}.npz',positions=p,normals=v[:,4:7],colors=v[:,8:11])
  changes[j]=(v,f)
 return changes
def dress(s):
 ids=necklace(s);meshes=collar(s)
 for j in [36,37,38]:meshes[j]=gemstones(s,j,ids)
 for i in (0,1):
  with np.load(s.d.parent/'1'/f'set{i}.npz') as dat:
   base=dat['v'];v=np.zeros((len(base),24),'f');v[:,:16]=base
   v[:,4:7]=norm(v[:,4:7])
   ov=s.mesh(i+64)[0][0]
   v[:,3]=ov[3];v[:,16:]=ov[16:];meshes[64+i]=v,dat['f']
 save_mesh(s,'tuned',meshes)
if __name__=='__main__':dress(Stage(2))
