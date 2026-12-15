from roundtrip import *
def trace(name,cam,fr,xx,yy,sz,box=0):
 m,v,f=maps(name);U,M=curves(cam);p=M[fr];u=U[fr]
 ids=np.where((v[:,7]==31)|(v[:,7]==21)|(v[:,7]==27)|(v[:,7]==26)|(v[:,7]==20))[0]
 a=v[ids]
 mat=(p[a[:,16:20].astype(int)]*a[:,20:,None,None]).sum(1)
 world=(mat[:,:3,:3]@a[:,:3,None])[:,:,0]+mat[:,:3,3]
 local=world-u[3,:3]
 dep=local@u[6,:3]
 q=(local@u[4:6,:3].T)/(dep*u[3,3])[:,None]*V([1.,-1.])*sz*9/32+sz*V([.5,9/32])
 inv=np.full(len(v),-1);inv[ids]=np.arange(len(ids));F=inv[f];F=F[(F>=0).all(1)]
 for x,y in zip(np.ravel(xx),np.ravel(yy)):
  pt=V(x,y)
  FF=F[((q[F].min(1)<=pt)&(q[F].max(1)>=pt)).all(1)]
  P=q[FF]
  d=np.concatenate([P.transpose(0,2,1),np.ones((len(P),1,3))],1)
  w=np.linalg.pinv(d)@V(x,y,1)
  inside=(w.min(1)>=-.0001)
  if not np.any(inside):continue
  FB=FF[inside];w=w[inside]
  depth=(dep[FB]*w).sum(1)
  i=np.argmin(depth);w=w[i];k=FB[i]
  entry=(a[k]*w[:,None]).sum(0)
  print(round(x,1),round(y,1),round(depth[i],3),int(round(entry[7])),np.round(entry[8:11],2),np.round(entry[12:15],3),np.round((entry[:3]-Z*1.958)/.001336,2),ids[k[0]])
if __name__=='__main__':trace('forge2','forge2cam',3,np.full(12,1055),np.arange(416,452,3),1936)

