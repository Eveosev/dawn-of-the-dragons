from people import *
for gen in ['F','M']:
 v,f,l=baseHead(gen)
 x,y,z=v.T
 print(gen)
 # extremal eyelid points occupying voxel slice
 for i in range(16,51,3):
  cond=(abs(abs(x)-i)<.7)&(y<-74)&(abs(z)<10)
  print(i,[(round(float(k),2),round(float(k1),2)) for k,k1 in zip(np.round(z[cond],2)[np.argsort(abs(z[cond]))[:4]],y[cond][np.argsort(abs(z[cond]))[:4]])])
 for i in range(0,31,4):
  cond=(abs(abs(x)-i)<.7)&(y<-70)&(z<-48)&(z>-93)
  pts=V([y[cond],z[cond]])[:,np.argsort(y[cond])[:4]].T
  print(i,pts.round(2).tolist())
