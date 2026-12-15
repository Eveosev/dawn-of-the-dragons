from skin import *
def slice_x(v,f,x):
 ed=np.vstack((f[:,0:2],f[:,1:3],f[:,[2,0]]))
 a,b=v[ed[:,0]],v[ed[:,1]]
 ix=(a[:,0]<=x)&(x<b[:,0]);a,b=a[ix],b[ix]
 return a+(b-a)*((x-a[:,0])/(b[:,0]-a[:,0]))[:,None]
if __name__=='__main__':
 for k in 'FM':
  v,f=surf(k);v*=1000
  print(k)
  for x in (1,11,19,22,25,32,37,43):
   p=slice_x(v,f,x);y,z=p[:,1:].T
   if x<23:
    p=p[(z>-82)&(z<-50)&(y<-74)]
    print(x,' '.join('%d,%d'%(u,w) for u,w in np.unique(np.round(p[:,1:],0),axis=0)[:13]))
   else:
    p=p[(z>-8)&(z<9)&(y<-82)]
    print(x,' '.join('%d,%d'%(u,w) for u,w in np.unique(np.round(p[:,1:],0),axis=0)[:10]))
