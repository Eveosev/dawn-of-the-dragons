from handtools import *
from scipy.spatial import cKDTree
from earth import bundle,apply
digits=('thumb','index','middle','ring','little')
def partitions(s,c):
 V,_=handIndex(s,c)
 primary=V[np.arange(len(V)),16+np.argmax(V[:,20:24],1)]
 return [np.where(np.isin(primary, [s.idx[name(c,d+str(j))] for j in range(3)]))[0]for d in digits]+[np.where(primary==s.idx[name(c,'hand')])[0]]
def hand_dist(s,f,c):
 q=skin(s,f,c,True);sets=partitions(s,c)
 h=[cKDTree(q[i]) for i in sets]
 tip=np.stack([pt(np.linalg.inv(s.hand(f,c)),central(s,f,c,d+'2')) for d in digits])
 contacts=[]
 for j,t in enumerate(tip):
  near=q[sets[j]];near=near[np.linalg.norm(near-t,axis=1)<(.046 if c=='S' else .027)]
  counts=[v.query(near)[0].min(initial=1.) if i!=j else 1. for i,v in enumerate(h)]
  contacts.append((int(np.argmin(counts)),int(round(min(counts)*1.e3))))
 return contacts
def soil_dist(s,f):
 ids,p=bundle(s);k=np.load(s.d/'soil.npz')
 q=skin(s,f,'S');h=partitions(s,'S')
 x=apply(s.M[f-1,ids],p);r=k['radii']
 return [sum(cKDTree(q[i]).query(x)[0]<r*.87)for i in h]
def shoulder_mesh(s):
 v,f=s.mesh(37)
 mask=(v[:,7]==20)&(v[:,2]>1.359)
 idx=np.cumsum(mask)-1
 return v[mask],idx[f[mask[f].all(1)]]
def arm_values(s,f,shoulder):
 v,t=shoulder
 q=deform(s,v,f)
 # Palm is on the anterior surface of the left deltoid. Use nearest points from the actual arm mesh.
 hand=skin(s,f,'Y')
 d,h=cKDTree(q).query(hand)
 V,_=handIndex(s,'Y')
 ns=np.zeros_like(q)
 for j in range(4):
  w=v[:,20+j];w0=w>1e-6
  A=s.M[f-1,v[w0,16+j].astype('i'),:3,:3]
  ns[w0]+=w[w0,None]*np.einsum('nij,nj->ni',A,v[w0,4:7])
 normal=norm(ns[h])
 slope=((hand-q[h])*normal).sum(1)
 return hand,q,slope,d
def checktouch(s):
 sh=shoulder_mesh(s);sets=partitions(s,'Y')
 for f in [4481,4496,4503,4507,4511,4516,4519,4523,4528,4532,4538,4544,4550,4554,4560,4566]:
  h,q,sd,dist=arm_values(s,f,sh)
  print(f,[round(dist[a].min()*1000,1) for a in sets], 'signed',[round(sd[a].min()*1000,1) for a in sets])
if __name__=='__main__':
 s=Stage(2,sys.argv[1] if len(sys.argv)>1 else 'tuned')
 checktouch(s)
 for f in [5498,5516,5524,5535,5577,6375,6386,6396,6404,6446,6510]:
  print(f,hand_dist(s,f,'Y' if f<5577 else 'S'),soil_dist(s,f) if f>=5535 else '')
