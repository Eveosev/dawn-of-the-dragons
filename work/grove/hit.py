from unit import *
from roundtrip import curves
def hits(name,ani,frame,pt,W=1280):
 meta,v,f=maps(name)
 u,M=[x[frame] for x in curves(ani)]
 h=W*9./16.
 print('hit',frame,pt)
 p0=u[3,:3];fw=u[6,:3]
 pt=np.atleast_2d(pt)
 out=[[] for a in pt]
 for i,(nm,flag,start,k) in enumerate(meta['groups']):
  if not flag&int(u[0,3]) or flag>16:continue
  z,end=meta['groups'][i+1][-2:] if i+1<len(meta['groups']) else (len(v),len(f))
  b=v[start:z];fs=f[k:end]-start
  m=(M[b[:,16:20].astype('i')]*b[:,20:24,None,None]).sum(axis=1)
  p=np.einsum('ijk,ik->ij',m[:,:3,:3],b[:,:3])+m[:,:3,3]-p0
  d=p@fw
  y=.5*h*(1.-(p@u[5,:3])/(d*u[3,3]))
  x=.5*W+.5*h*(p@u[4,:3])/(d*u[3,3])
  fx,fy=x[fs],y[fs]
  lx,rx,ly,ry=fx.min(1),fx.max(1),fy.min(1),fy.max(1)
  for r,(x1,y1) in enumerate(pt):
   idx=np.flatnonzero((lx<=x1)&(ly<=y1)&(rx>=x1)&(ry>=y1))
   if len(idx):
    xx=fx[idx]-x1;yy=fy[idx]-y1
    det=xx*np.roll(yy,-1,1)-yy*np.roll(xx,-1,1)
    keep=idx[(det.min(1)>0.)|(det.max(1)<0.)]
    for j in keep:
     ids=fs[j]
     if d[ids].min()>.026:out[r].append((round(float(d[ids].mean()),5),nm,int(b[ids[0],7]),meta['bones'][int(b[ids[0],3])],ids[0]+start,np.round(b[ids[0],:3],4).tolist()))
 for q,res in zip(pt,out):print(q,*[s[:5] for s in sorted(res)[:3]])
if __name__=='__main__':hits('below','veil',19,[(638,y) for y in [525,533,537,538,539,541,547,557]])
