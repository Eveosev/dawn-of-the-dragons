from movement import *
from time import monotonic
import hashlib,subprocess,shutil
def bake(src,quality):
 meta=json.loads(Path(src+'.json').read_text());names=meta['bones'];groups=meta['groups']
 m=Path(src+'.mesh')
 stock=m.with_suffix('.original')
 shutil.copyfile(stock,m)
 off=16*(len(groups)+1)
 v=np.memmap(m,'f','r+',shape=(meta['n'],16),offset=off)
 f=np.memmap(m,'i','r',shape=(meta['tri'],3),offset=off+64*len(v))
 for j,(name,mask,start,k) in enumerate(groups):
  code=names[int(v[start,3])].split('.')[0]
  if code not in ['N','T','Z','D','R']:continue
  if len(sys.argv)>2 and code not in sys.argv[2]:continue
  stop,fe=groups[j+1][-2:]
  a=v[start:stop]
  tfm=pose(code,0,headpos=(4.13,0,4.086),headR=(.016,0,0),op=.883,glance=-.144,jaw=.113,fold=.054,beat=.442,curl=.031,breath=0.)
  M=np.stack([tfm.get(n,np.eye(4)) for n in names]).astype('f')[a[:,3].astype('i')]
  co=np.einsum('nij,nj->ni',M[:,:3,:3],a[:,:3])+M[:,:3,3]
  nn=unit(np.einsum('nij,nj->ni',M[:,:3,:3],a[:,4:7]))
  d=np.column_stack((co,nn)).astype('f')
  raw=struct.pack('3I',len(d),fe-k,quality)+d.tobytes()+(f[k:fe]-start).astype('i').tobytes()
  cache=Path('cache')/(hashlib.sha256(raw).hexdigest()+'.occ')
  cache.parent.mkdir(exist_ok=True)
  t=monotonic()
  if not cache.exists():
   r=subprocess.run(['./shade'],input=raw,stdout=subprocess.PIPE,check=True)
   cache.write_bytes(r.stdout)
  ao=np.fromfile(cache,dtype='f')
  print(src,name,len(ao),np.round(np.percentile(ao,[0,10,50,90,100]),3),'time',round(monotonic()-t,3),flush=True)
  factor=np.clip(1.-.758*ao**.741,.305,1.)
  factor[np.isin(a[:,7],[7,6,14,19])]=1.
  factor[a[:,7]==5]=.714+.286*factor[a[:,7]==5]
  a[:,8:11]*=factor[:,None]
 v.flush()
if __name__=='__main__':
 for src in ('design','sun'):bake(src,int(sys.argv[1]) if len(sys.argv)>1 else 80)
