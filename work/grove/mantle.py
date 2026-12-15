"""Tailor the back of the mantle on the full character. Preserve UVs, skinning and action compatibility."""
from unit import *
import shutil
def refit(src='elder',dst='travel'):
 shutil.copyfile(src+'.json',dst+'.json');shutil.copyfile(src+'.mesh',dst+'.mesh')
 m,v,f=maps(dst,True)
 def sub(k):
  j=next(i for i,r in enumerate(m['groups']) if r[0]=='S · 萨尔 / '+k)
  return v[m['groups'][j][2]:m['groups'][j+1][2]]
 def cape(p):
  x,y,z=p.T;back=step(.058,.28,y)
  length0=step(1.788,1.278,z)
  crease=.00861*np.sin(x*53.31+z*3.284)+.00414*np.cos(x*89.71-z*5.73)
  # Folds fall from shoulders. Favor a hanging hem over a triangular profile from the side.
  take=back*(1.-step(.21,.477,abs(x))*.135)
  rearY=y-(y-.189)*.598*step(.147,.421,y)-.037*length0
  rearZ=z-.049*length0-.0047*np.cos(42.*x)
  return np.stack([x*(1.-.039*length0*take),lerp(y,rearY+crease,take),lerp(z,rearZ,take)],1)
 def cowl(p):
  x,y,z=p.T
  weight=step(-.049,.098,y)*step(1.774,2.052,z)
  rear=step(.126,.221,y)*step(1.688,1.872,z)
  w=weight*step(.174,.033,abs(x))
  return np.stack([x+.016*weight*np.tanh(x*21.),y+.027*rear+.012*w,z+.031*w-.0083*rear],1)
 def fit(q,fn):
  p=q[:,:3].astype('d')
  d=.00002
  jac=np.stack([(fn(p+d*ax)-fn(p-d*ax))/(2*d) for ax in I],-1)
  normal=unit(np.einsum('ni,nij->nj',q[:,4:7],np.linalg.inv(jac)))
  q[:,:3]=fn(p);q[:,4:7]=normal
  print(len(q),np.ptp(q[:,:3],axis=0))
 fit(sub('衣冠')[51071:71896],cape);fit(sub('仪式兜帽'),cowl)
 v.flush()
if __name__=='__main__':refit()
