"""An eleven second continuation of scene 1. Rebind poses from its Blender export."""
from unit import *
from motion import minimal
original=Path('../bronze')
old=json.loads((original/'sun.json').read_text())
ids=np.r_[0:236,470:704]
names=['忆'+old['bones'][i] for i in ids]
mind={old['bones'][i]:j for j,i in enumerate(ids)}
oldframes=np.memmap(original/'master.anim','f','r',offset=16,shape=(7200,88+1111*16))
M=oldframes[:,88:].reshape(-1,1111,4,4).transpose(0,1,3,2)
U=oldframes[:,:88].reshape(-1,22,4)
bind=M[268*24,ids].astype(float);origin=np.linalg.inv(bind)
def echo_geo():
 n=old['n'];t=old['tri']
 v=np.memmap(original/'master.mesh','f','r',offset=16*12,shape=(n,16))
 f=np.memmap(original/'master.mesh','i','r',offset=16*12+64*n,shape=(t,3))
 # Re-express in the bind pose of this episode. Preserve the topology of both dragons.
 g=Skin()
 remap=np.full(1111,-1,'i');remap[ids]=np.arange(len(ids))
 for i in [0,1,2,4]:
  nm,oldbit,j,a=old['groups'][i]
  k,t0=old['groups'][i+1][-2:]
  verts=v[j:k];ix=remap[verts[:,3].astype(int)]
  assert ix.min()>=0
  code=names[int(ix[0])].split('.')[0]
  g.group('旧影 / '+nm,{0:CLIFF,1:DAIS,2:WATCHER,4:FALLEN}[i],code+'.')
  W=bind[ix]
  P=np.einsum('nij,nj->ni',W[:,:3,:3],verts[:,:3])+W[:,:3,3]
  norm=unit(np.einsum('nij,nj->ni',W[:,:3,:3],verts[:,4:7]))
  for s,q in enumerate(names):
   if not q.startswith(code+'.'):continue
   l=q[len(code)+1:]
   assert g.bindex(l)==s
   points=P[ix==s]
   b=points.mean(0) if len(points) else bind[s,:3,3]
   if l=='root':b=bind[s,:3,3]
   dad='root' if l in ['root','chest'] else 'chest'
   if l.startswith(('eye','brow','up','dn','jaw')):dad='skull'
   if l in ['foreR1','foreR2','foreR3']:dad=l[:-1]+str(int(l[-1])-1)
   if l=='skull':dad='neck17'
   g.joint(l,b,dad,.193 if l!='root' else .71)
  sub=np.zeros((len(P),24),'f')
  sub[:,:16]=verts;sub[:,:3]=P;sub[:,4:7]=norm
  sub[:,16]=sub[:,3]=ix;sub[:,20]=1.
  g.v.append(sub);g.f.append(f[a:t0].copy()-j+g.n);g.n+=len(P);g.tri+=t0-a
 assert list(g.bones)==names
 finalize(g,'peaks')
def conform(t):
 fr=round(24*(262.958333333+t))
 poses=M[fr,ids].astype(float)@origin
 # Mesh intermediates on flexible wing membranes: nearest similarity about local anchor.
 Q=poses[:,:3,:3];bad=abs(Q.transpose(0,2,1)@Q-np.eye(3)).max((1,2))>.000011
 if np.any(bad):
  p=bind[bad,:3,3]
  D=Q[bad]
  R,S,F=np.linalg.svd(D)
  H=(R@F)*S.mean(1)[:,None,None]
  poses[bad,:3,3]+=np.einsum('nij,nj->ni',D-H,p)
  Q[bad]=H
 b=dict(zip(names,poses))
 # Gentle advance of the right front claws, a slight hesitation and withdrawal.
 a=span(t,(.0,.0),(1.63,.0),(2.52,.15),(3.79,.687),(4.664,.932),(5.829,1.),(6.54,.958),(7.18,.893),(8.22,.342),(9.861,.0))
 def swing(p,r):return about(p,r)
 j1=swing([-4.912,-1.568,2.762],ry(-.273*a)@rx(-.041*a))
 j2=j1@swing([-5.472,-1.654,1.755],ry(-.937*a)@rz(.026*a))
 j3=j2@swing([-4.768,-1.641,.535],ry(.267*a))
 j4=j3@swing([-4.727,-1.627,.323],ry(.836*a+.062*a*sin(t*5.61)))
 for i,m in enumerate((j1,j2,j3,j4)):
  k='忆N.foreR'+str(i);b[k]=m@b[k]
 shock=hold(t,.381,1.694,2.06,3.19)+.39*hold(t,6.22,6.89,7.623,9.414)
 for s in ['L','R']:
  for k,dz in [('up',.0276),('brow',.0073),('dn',-.0081)]:
   key='忆Z.'+k+s
   b[key]=mx(Z*shock*dz)@b[key]
 paw=tf(j4,[-3.962,-1.629,.248])
 ze=tf(M[fr,522],[.39,.74,.25])
 ne=tf(M[fr,50],[.39,-.74,.25])
 return b,U[fr].copy(),paw,ze,ne
memory_start=[
 (0.,'濒死','兹里昂的眼睑颤动，瞳孔里映出光。'),
 (2.042,'伸手','青铜龙王将右前爪伸向部下。'),
 (4.58,'一线之隔','从日晷边仰望，两张脸之间只剩一线天空。'),
 (6.625,'退缩','兹里昂用尽最后的力气，竭力往后缩。'),
 (8.875,'来迟了','两条龙再次分开。风把时光之沙吹散。')]
def memory(j,t,x):
 b,u,paw,ze,ne=conform(t)
 w=.804*x+.196*smooth(.0,1.,x)
 r=lambda a,h:lerp(a,h,w)
 def frame(eye,q,f,foc=None,blur=5.4,tilt=.0,mask=WATCHER|FALLEN,bright=.743):
  cam=camera(V(eye),V(q),f,foc,tilt,u[7,:3],u[7,3],V(q),min(14.,max(1.133,np.linalg.norm(V(eye)-V(q))*.994)),bright,blur,mask|CLIFF|DAIS,t=u[1,0],fog=.020,mode=0,mood=.0)
  u[:11]=cam[:11];u[1,3]=6800.
  u[19]=[smooth(.018,.721,t)*(1.-smooth(10.54,11.25,t)*.854),.084*bell(t,10.824,.191),.311,.0]
  u[14,3]=.452+.337*hold(t,8.116,9.453,10.591,11.41)
  return u,b
 if j==0:
  e=ze+V([r(-.456,-.598),r(-.722,-.879),r(-.143,-.027)])
  u,b=frame(e,ze+V([-.053,.012,-.01]),r(19.083,24.176),ze,6.04,-.024,bright=.927)
  u[11]=[*(ze+V([-.327,-.981,.187])),1.321]
  return u,b
 if j==1:
  q=paw+V([.073,-.153,.088])
  e=q+V([r(1.374,1.073),r(-2.631,-2.19),r(.44,-.217)])
  u,b=frame(e,q,r(29.384,28.21),paw,6.273,tilt=.014,bright=.884)
  u[11]=[*(paw+V([1.414,-1.633,1.323])),8.776]
  return u,b
 if j==2:
  e=V([r(.833,-.052),r(-8.153,-7.332),r(1.392,1.093)])
  q=mix(ne,ze,.494)+Z*.036
  u,b=frame(e,q,33.734,foc=mix(ne,ze,smooth(4.758,6.37,t)),blur=4.36,bright=.797)
  u[11]=[*(paw+V([1.014,-2.033,1.553])),7.163]
  u[12]=[*(ze+V([-.547,-1.851,.139])),3.134]
  return u,b
 if j==3:
  e=V([r(.221,1.511),r(-2.991,-3.312),r(1.271,1.588)])
  q=mix(V([1.274,-.92,1.497]),ze,.791)-V([.261,.0,.081])
  return frame(e,q,27.61,ze,7.9,tilt=-.058*w,bright=.87)
 e=V([r(.747,1.718),r(-9.434,-13.876),r(1.47,3.914)])
 q=V([.21,-.383,r(2.311,2.23)])
 return frame(e,q,31.924,blur=4.381,bright=.827)
def tests():
 fr=[]
 for j,(a,_,_) in enumerate(memory_start):
  z=(memory_start+[(11.25,'','')])[j+1][0]
  for x in [.146,.491,.938]:
   fr.append(memory(j,round(24*lerp(a,z,x))/24,x))
 reportframes('recall','peaks',fr)
if __name__=='__main__':
 from presence import hold
 echo_geo()
 tests()
else:from presence import hold
