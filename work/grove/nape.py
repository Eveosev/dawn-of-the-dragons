from skin import *
def seam(g,a,v,f,w,c,uv,blend,builder):
 k=a.k
 edge=np.concatenate([f[:,[0,1]],f[:,[1,2]],f[:,[2,0]]])
 e,counts=np.unique(np.sort(edge,axis=1),axis=0,return_counts=True)
 lower=e[(counts==1)&(v[e,2].max(1)<-124)]
 nxt={}
 for x,y in lower:nxt.setdefault(x,[]).append(y);nxt.setdefault(y,[]).append(x)
 loop=[lower[0,0],lower[0,1]]
 while True:
  u=[i for i in nxt[loop[-1]] if i!=loop[-2]][0]
  if u==loop[0]:break
  loop.append(u)
 ids=np.asarray(loop);n=len(ids)
 from scipy.ndimage import gaussian_filter1d
 # Set winding so that front normals face outward
 jo=w[ids]
 angle=np.unwrap(np.arctan2(jo[:,0],-jo[:,1]+6.))
 if angle[0]>angle[-1]:
  ids=ids[::-1];jo=w[ids];angle=np.unwrap(np.arctan2(jo[:,0],-jo[:,1]+6.))
 first=np.mean(angle-np.arange(n)/n*2.*pi)
 # circularize the last two loops to remove the tiny zig-zag edge of a cropped triangulated surface
 jo=gaussian_filter1d(jo,2.94,axis=0,mode='wrap')
 jo[:,2]=np.mean(jo[:,2]);w[ids]=jo
 angle=np.unwrap(np.arctan2(jo[:,0],-jo[:,1]+6.))
 t=np.linspace(0.,1.,36)[:,None]
 k=a.k;r=1.48 if k=='S' else .97 if k in 'KA' else 1.
 prof=V([[0.,-133,53,50,5],[.18,-151,55,52,6],[.37,-175,62,56,5],[.51,-194,74,67,3],[.68,-218,114,83,-1],[1.,-265,146,105,-3]])
 if k=='Y':prof=V([[0.,-133,48,48,5],[.18,-151,51,51,6],[.333,-165,54,56,5],[.471,-177,57,57,4],[.581,-189,62,60,4],[.764,-204,78,66,5],[1.,-234,105,75,4]])
 y,zr,dep,cy=np.moveaxis(PchipInterpolator(prof[:,0],prof[:,1:])(t),-1,0)
 ref=first+np.arange(n)/n*2.*pi
 ang=ref+gaussian_filter1d(angle-ref,6.,axis=0,mode='wrap')
 th=ang+(ref-ang)*step(.0,.51,t)
 d=np.cos(th);s=np.sin(th)
 under=step(.0,.141,t)*step(.68,.3,t)
 side=bell(abs(s),.736-.863*t,.153)
 ch=bell(s,.0,.126)*bell(t,.292,.116)
 wr=.46*np.sin(y*.636+np.cos(th)*5.)*under
 raise1=r*((4.12*side+2.64*ch)*under*step(.1,.6,d)+wr*.516)
 pos=np.stack([(r*zr+raise1)*s,cy-(dep*r+raise1)*d,y+0.*d],axis=-1)
 delta=jo-pos[0]
 offset=gaussian_filter1d(delta,5.,axis=0,mode='wrap')
 pos+=offset*(1.-step(.0,.459,t))[:,:,None]+(delta-offset)*(1.-step(.0,.155,t))[:,:,None]
 lum=.861+.107*step(.16,.83,t)+.061*under*(side-.561)+wr*.037
 lum*=1.-.086*bell(abs(s),.346+.417*t,.146)*bell(t,.326,.287)
 C=rgb(a.skin)*lum[:,:,None]
 C=paint(np.ones_like(C)*c[ids],C,step(0,.145,t))
 base=len(w)
 z=np.concatenate([w,pos[1:].reshape(-1,3)],0)
 color=np.concatenate([c,C[1:].reshape(-1,3)],0)
 m=gridfaces(len(t),n,True,False)[:,::-1]
 mapping=np.r_[ids,np.arange(base,len(z))]
 faces=np.vstack([f,mapping[m]])
 aux=np.zeros((len(z),3));aux[:base]=np.column_stack([uv,blend])
 a1=g.mesh(a.point(z),faces,color,30 if a.fem else 31,aux=aux)
 neckn=a1[base:,4:7].reshape(-1,n,3)
 # Soft longitudinal normals over the transition at the throat reduce highlights from the source's irregular boundary loops
 neckn[:]=unit(gaussian_filter1d(neckn,5.13,axis=1,mode='wrap'))
 analytic=unit(np.stack([np.sin(th),-np.cos(th),.042+np.zeros_like(th)+step(.26,.68,t)*.291],axis=2))[1:]
 neckn[:]=unit(neckn*.36+analytic*.64)
 a1[ids,4:7]=unit(neckn[0]+gaussian_filter1d(a1[ids,4:7],3.,axis=0,mode='wrap'))
 sub=a1[:base]
 g.v[-1]=sub;builder()
 g.v[-1]=a1
 under=step(-102.,-129.,v[:,2])*step(-84.,-60.,v[:,1])
 q0=under>.0
 sid=np.where(q0)[0]
 for i in sid:
  ix=a1[i,16:20]
  n0=g.bindex('neck')
  if n0 not in ix:ix[-1]=n0
  ixn=np.nonzero(ix==n0)[0][0]
  a1[i,20:] *=1.-under[i];a1[i,20+ixn]+=under[i]
  a1[i,20:]/=a1[i,20:].sum()
 for ij in range(3):
  ring=np.unique(f[np.any(np.isin(f,ids),axis=1)])
  a1[ring,4:7]=unit(a1[ring,4:7]+unit(a1[ring,:3]-V([0,.006,a.H-.134*a.scale]))*V([.25,.25,.06]))
 a1[ids,16:]=0.;a1[ids,16]=g.bindex('neck');a1[ids,20]=1.;a1[ids,3]=a1[ids,16]
 start=a1[ids,16:].copy()
 mesh=a1[base:]
 w=np.broadcast_to(step(.0,.219,t),pos.shape[:2])[1:]
 wch=step(.158,.594,t)[1:]
 w2=wch.repeat(n,axis=1)
 g.weight({'neck':1.-w2.ravel(),'chest':w2.ravel()},mesh)
