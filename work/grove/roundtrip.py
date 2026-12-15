from skin import *
import sys
def curves(ani):
 with open(ani+'.anim','rb') as f:n,b,u,_=struct.unpack('4I',f.read(16))
 x=np.memmap(ani+'.anim','f','r',offset=16,shape=(n,88+16*b))
 return x[:,:88].reshape(-1,22,4),x[:,88:].reshape(-1,b,4,4).transpose(0,1,3,2)
def compare(base,source,test,printall=False):
 m,v,f=maps(base)
 a,w=curves(source);u,b=curves(test)
 a,w=a[:len(u)],w[:len(u)]
 gd=np.max(abs(a-u),axis=0)
 print('U',np.round(gd.max(1),6),'fx mask equal',np.all(a[:,0,3]==u[:,0,3]))
 with open(test+'.mesh','rb') as h:
  p,t,j,k=struct.unpack('4I',h.read(16))
 assert (p,t,j,k)==(len(v),len(f),len(m['bones']),len(m['groups']))
 off=16*(k+1)
 v2=np.memmap(test+'.mesh','f','r',offset=off,shape=v.shape)
 f2=np.memmap(test+'.mesh','i','r',offset=off+v2.nbytes,shape=f.shape)
 print('v max',np.round(np.max([np.abs(v[i:i+160000]-v2[i:i+160000]).max(0) for i in range(0,len(v),160000)],axis=0),7),'same polys',np.all(f==f2))
 print('header matches',open(test+'.mesh','rb').read(off)==open(base+'.mesh','rb').read(off))
 ma={};M=a[:,0,3].astype(int);R=[]
 for name,mask,start,fs in m['groups']:
  if mask in ma: continue
  pref=m['bones'][int(v[start,3])].split('.')[0]+'.'
  active=((M&mask)>0)
  if not active.any():continue
  ids=[i for i,n in enumerate(m['bones']) if n.startswith(pref)]
  e=np.max(np.abs(w[:,ids][active]-b[:,ids][active]),axis=(2,3))
  idx=np.unravel_index(e.argmax(),e.shape);fr=np.where(active)[0][idx[0]]
  print(name,len(ids),'max',round(float(e.max()),7),m['bones'][ids[idx[1]]],'at',fr,'p99',round(float(np.percentile(e,99)),8))
  ma[mask]=float(e.max());R.append((fr,ids[idx[1]]))
  if printall:print(np.round(b[fr,ids[idx[1]]],5))
 print('worst',max(ma.values(),default=0.))
if __name__=='__main__':compare(*sys.argv[1:])
