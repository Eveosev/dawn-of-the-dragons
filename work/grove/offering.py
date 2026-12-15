"""Place clods at the hand surface. Each rigid piece has a free flight, a small bounce and a landing."""
from presence import *
from forest import mosaic
from scipy.spatial.transform import Rotation as Rot
def hand_matrix(b,k):
 p,r=wrist(b,k,'R' if k=='Y' else 'L')
 return mx(p,r)
def distribution():
 rng=np.random.default_rng(8389);n=135
 i=np.arange(n);color=['391e13','432c1f','64412a','724b32','986544','463232','66432b','4d321d','44341f','64412c']
 phase=(np.arange(n)*2.399963)+rng.uniform(-.173,.173,n)
 rf=np.sqrt((np.arange(n)+.35)/n)*1.052
 r=rng.uniform(.0051,.0109,n)*(1.-.43*rf)
 r[::13]*=1.27
 r[::9]*=.713
 r[:9]*=1.333
 r[12:39]*=1.156
 x=np.cos(phase)*rf;z=np.sin(phase)*rf
 # Map the patch of the recipient's left palm from the base of the fingers to the heel.
 Xs=.049*x+.0021;Zs=-.109+.054*z
 ys=np.interp(Zs,[-.18,-.154,-.132,-.109,-.087,-.069,-.041],[.002,.019,.029,.034,.043,.05,.049])-.037*Xs+2.14*Xs**2
 mound=np.maximum(.0,1.-rf**1.68)
 Ys=ys+r*.24+.027*mound*(.45+.629*rng.random(n))
 # fill interior with a layer of secondary clods
 thick=Ys-ys
 Ys[::3]=ys[::3]+r[::3]*.489
 Ys[:5]=ys[:5]+.021
 recv=np.stack([Xs,Ys,Zs],1)
 # Offsets in the smaller hand are compact. Grain is at rest against the curled index finger.
 send=np.stack([-.52*Xs,.023+.012*mound+r*.45,-.076-z*.029],1)
 send[:,1]+=np.clip(send[:,2]+.082,-.01,.036)*.314
 # Earlier clods form the base. The upper layer immediately follows.
 release=229.508+.63*rng.random(n)+(.017+thick)*4.98
 release[::3]-=.081;release[:9]+=.092
 spill=np.arange(n)>123
 recv[spill,0]*=1.117
 recv[spill,2]-=.018
 r[spill]*=.416
 recv[spill,1]-=.009
 # A few crumbs fall away from the open side after bouncing on the palm.
 recv[spill,0]=-.033+.008*rng.normal(size=sum(spill))
 recv[spill,2]=-.129+.013*rng.normal(size=sum(spill))
 for j in range(n):yield 'grain%03d'%j,send[j],recv[j],float(r[j]),float(release[j]),float(phase[j]),bool(spill[j]),color[j%len(color)]
particles=list(distribution())
def geo(g):
 start(g,'林地 / 一捧泥土',SOIL,'earth')
 rnd=np.random.default_rng(1731)
 for j,(name,sp,rp,r,t,p,spill,col) in enumerate(particles):
  g.joint(name,rp,'root',max(.00165,r))
  R=rz(p)@ry(.6*sin(p*8.))
  mosaic(g,rp,r*V([1.36,.857,1.207]),tone(col,1.056),64,j,R,n=10,m=7)
  for k in range(26 if r>=.007 else 12):
   q=rp+unit(rnd.normal(size=3))*V([1.283,.927,1.226])*r
   rr=r*rnd.uniform(.082,.384 if k>=3 else .518)*V([1.23,1.,.83])
   mosaic(g,q,rr,tone(col,rnd.uniform(.537,2.061)),64,k+2+j*.532,rz(p+k),n=6,m=5)
  if j%8==0:
   T=unit(rnd.normal(size=3))*r
   base=rp+T*.817
   g.tube([base+T*.63,base,base+X*.013,base+X*.019+T*.421],[r*.08,r*.159,r*.166,r*.012],'ba8a57',3,n=5)
   if j%48==0:
    g.plate(base+X*.009,T*.946+Y*.012,Y-X,.0057,.0011,'9ca849',55)
@lru_cache(None)
def prepared():
 # Solve release points from the actual pose of the two hands. A little rolling motion at impact.
 p0=[];p1=[];vel=[];r0=[];r1=[];tm=[];duration=[];drift=[];spin=[]
 for j,(name,sp,rp,r,t,p,spill,_) in enumerate(particles):
  b=duet(t);u0=hand_matrix(b,'Y');u1=hand_matrix(b,'S')
  a=tf(u0,sp)
  e=tf(u1,rp)
  v0=np.array([0.,0.,-.09-.115*sin(p**2)])
  tau=(v0[2]+sqrt(v0[2]**2+2.*9.81*max(.005,a[2]-e[2])))/9.81
  v0[:2]=(e[:2]-a[:2])/tau
  dur=.147+.136*abs(sin(5.24*p))
  bounce=.003+.0076*sin(2.89*p)**2
  # settle in the recipient's frame with a small radial drift
  sk=V([cos(p)*.012,sin(p)*.006,0])
  rot=u0[:3,:3]@(rz(pi)@ry(.574*p))
  change=Rot.from_matrix(rot.T@u1[:3,:3]).as_rotvec()
  p0.append(a);p1.append(e);vel.append(v0);r0.append(rot);r1.append(change);tm.append(t);duration.append(tau);drift.append(sk);spin.append((dur,bounce))
 return mapcopy(p0,p1,vel,r0,r1,tm,duration,drift,spin)
def mapcopy(*items):return tuple(np.array(x) for x in items)
offset=np.array([rp for _,_,rp,*_ in particles])
first=np.array([sp for _,sp,*_ in particles])
Ropen=np.array([rz(pi)@ry(.574*p) for _,_,_,_,_,p,*_ in particles])
@lru_cache(None)
def duetBase():return hand_matrix(duet(229.9),'S')
@lru_cache(None)
def bankBase():return hand_matrix(duet(224.342),'Y')
def clods(b,t):
 # Absolute curves. Exporter derives local Blender channels relative to the child's rest matrix.
 y=hand_matrix(b,'Y') if t>224.342 else bankBase();s=hand_matrix(b,'S')
 pos=np.tile(s,(len(particles),1,1))
 q=offset
 if t<231.568:
  p0,p1,v0,r0,delta,t0,T,sk,bd=prepared()
  p=tr(s,q)
  w=t-t0;dt=np.clip(w,0.,T)
  ready=w<0.;fall=(w>=.0)&(w<T)
  after=w-T;settle=1.-step(0.,bd[:,0],after)
  p-=sk*settle[:,None]
  p[:,2]+=bd[:,1]*np.maximum(0.,np.sin(after*pi/.106))*settle
  p[ready]=tr(y,first[ready])-Z*.041*(1.-smooth(224.281,224.558,t))
  p[fall]=(p0+v0*dt[:,None]-Z*4.905*dt[:,None]**2-sk*(dt/T)[:,None])[fall]
  R=np.tile(s[:3,:3],(len(particles),1,1))
  R[ready]=(y[:3,:3]@Ropen)[ready]
  R[fall]=(r0@Rot.from_rotvec(delta*(dt/T)[:,None]).as_matrix())[fall]
  pos[:,:3,:3]=R;pos[:,:3,3]=p-np.einsum('nij,nj->ni',R,q)
 else:
  # The fingers compress the small mound as the hand closes.
  f=smooth(265.266,266.873,t)
  if f>0:
   scale=1.-f*.211
   center=V([0,.043,-.106])
   pos[:,:3,3]+=s[:3,:3]@(center*(1.-scale))
   pos[:,:3,:3]*=scale
 if t>229.61:
  _,_,_,_,_,release,T,_,_=prepared()
  for i in range(124,len(particles)):
   dt=t-release[i]-T[i]-.026
   if dt<=0:continue
   p=particles[i][2]
   loc=tf(pos[i],p)
   aim=tf(duetBase(),p)
   s0=smooth(.0,.032,dt)
   N=min(dt,.243)
   # briefly skitter past the fingers and out of sight.
   Q=aim+V([-.773*N,-.389*N+.216*N*sin(i*24.77),.224*N-4.905*N*N])
   sc0=.00091+.99909*(1.-smooth(.161,.243,dt))
   pos[i,:3,:3]*=sc0
   pos[i,:3,3]=mix(loc,Q,s0)-pos[i,:3,:3]@p
 for j,q in enumerate(particles):b['earth.'+q[0]]=pos[j]
 return b
if __name__=='__main__':
 g=Skin();geo(g);finalize(g,'loam',ao=16,scale=34.1,strength=.626)
 collect('glade3',['wardrobe','grass2','loam'])
 print('fall seconds',np.round(np.percentile(prepared()[6],[0,50,100]),4))
