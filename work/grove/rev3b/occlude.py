from skin import *
import hashlib,subprocess,shutil
from time import monotonic
def bake(src,n=24,scale=8.5,filt=None):
 meta,v,f=maps(src,True);G=meta['groups']+[['',0,len(v),len(f)]]
 for j,(label,mask,i,k) in enumerate(G[:-1]):
  if filt and mask not in filt:continue
  stop=end=j+1
  while end<len(G)-1 and G[end][1]==mask:end+=1
  if j and G[j-1][1]==mask:continue
  iv,ff=G[end][2:]
  a=v[i:iv]
  if not len(a):continue
  dat=np.column_stack([a[:,:3]*scale,a[:,4:7]]).astype('f')
  raw=struct.pack('3I',len(a),ff-k,n)+dat.tobytes()+(f[k:ff]-i).astype('i').tobytes()
  cache=Path('cache')/(hashlib.sha256(raw).hexdigest()+'.occ')
  cache.parent.mkdir(exist_ok=True)
  t=monotonic()
  if not cache.exists():cache.write_bytes(subprocess.run(['./shade'],input=raw,stdout=subprocess.PIPE,check=True).stdout)
  occ=np.fromfile(cache,'f')
  print(label,round(monotonic()-t,2),len(a),np.round(np.percentile(occ,[0,10,50,90,100]),3),flush=True)
  factor=np.clip(1.-.725*occ**.914,.26,1.)
  factor[np.isin(a[:,7],[20,30,31])]=np.clip(1-.593*occ[np.isin(a[:,7],[20,30,31])]**.966,.364,1.)
  garment=np.isin(a[:,7],[45,46,40,41,42,43])
  factor[garment]=1.-.409*occ[garment]**1.17
  factor[a[:,7]==22]=np.clip(1-.585*occ[a[:,7]==22]**.941,.435,1.)
  factor[np.isin(a[:,7],[7,6,12,14,17,19,21])]=1.
  a[:,8:11]*=factor[:,None]
 v.flush()
if __name__=='__main__':bake(sys.argv[1],int(sys.argv[2]) if len(sys.argv)>2 else 20)
