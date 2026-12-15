from people import *
from scipy.ndimage import gaussian_filter,map_coordinates
# Body and ornaments use metre coordinates. Coiffure control points in mm from the eye plane.
def comb(g,ctrl,r,col,glint,q=14,n=9,guide=Z,fan=.18,fly=0,key=1,style=0):
 # elliptical taper, parallel-transport stored width; fine strand shader runs in u,v
 ctrl=V(ctrl);P=samples(ctrl,q);r=np.asarray(r)
 if not r.ndim:r=np.full(len(ctrl),r)
 if r.ndim==1:r=np.stack([r,r*.687],-1)
 r=np.maximum(.000027,samples(r,q,'pchip'))
 D=unit(np.gradient(P,axis=0));W=np.empty_like(P)
 if abs(D[0]@guide)>.937:guide=X if abs(D[0]@X)<.92 else Y
 W[0]=unit(np.cross(guide,D[0]))
 for i in range(1,q):
  W[i]=unit(W[i-1]-D[i]*(D[i]@W[i-1]))
 U=np.cross(D,W)
 col,glint=map(lambda a:rgb(a) if isinstance(a,str) else a,(col,glint))
 u=np.linspace(0,1,q)[:,None];v=np.arange(n)[None,:]*2*pi/n
 ang=v+fan*(u-.4)+.032*np.sin(4.91*u+key)
 wave=1.+.036*np.sin(4.*ang+key+u*5.45)+.027*np.cos(6.*v+key)
 B=P[:,None,:]+W[:,None,:]*(r[:,0:1]*np.cos(ang)*wave)[:,:,None]+U[:,None,:]*(r[:,1:2]*np.sin(ang)*wave)[:,:,None]
 tone0=np.maximum(0,np.sin(v+.75)**2)*.078+.145*np.abs(np.sin(v*9.44+key))**3
 mix0=tone0+(.056*np.sin(u*5.78+1.46*key)+.106)*np.sin(np.pi*u)**.47
 C=paint(col,glint,mix0)*(.766+.251*np.sin(u*pi)**.32+.073*np.sin(key*48.2))[...,None]
 aux=np.broadcast_to(np.stack(np.broadcast_arrays(u,v/(2*pi)+key,np.full_like(u,style)),axis=-1),B.shape)
 g.grid(B,C,22,aux=aux)
 if fly:
  rng=np.random.default_rng(round(key*1e6)%10000911)
  for _ in range(fly):
   a0=rng.uniform(.25,2.788)+rng.choice([0.,pi])
   a0+=u[:,0]*fan
   wx=(r[:,0]*np.cos(a0));uz=r[:,1]*np.sin(a0)
   lift=rng.uniform(.000385,.00134)*np.sin(u[:,0]*pi)**.8
   if rng.uniform()<.193:lift+=.0031*np.sin(4.45*u[:,0])
   T=P+W*(wx+np.cos(a0)*lift)[:,None]+U*(uz+np.sin(a0)*lift)[:,None]
   rr=rng.uniform(.000105,.000317)*(.064+np.sin(u[:,0]*pi)**.72)
   g.tube(T,rr,mix(col,glint,rng.uniform(.008,.40)),22,n=4)
def cap_shape(a):
 v,f,w=baseHead(a.gen)
 sz=V([80,95,110]);center=V([0,-5,0])
 h=(v-center)/sz;direction=unit(h)
 r=np.linalg.norm(h,axis=-1)
 p=np.arccos(direction[:,2]);t=np.arctan2(direction[:,0],-direction[:,1])
 sel=(p<2.58)&(r>.58)&(abs(v[:,0])<79.3)&((p<1.46)|(abs(t)>1.64))
 tree=cKDTree(direction[sel]);vals=r[sel]
 def sample(t,p,thick=0):
  t,p,thick=np.broadcast_arrays(t,p,thick)
  d=np.stack([np.sin(p)*np.sin(t),-np.sin(p)*np.cos(t),np.cos(p)],-1)
  dist,i=tree.query(d,k=9)
  ra=vals[i].mean(-1)
  ra=np.minimum(1.093,ra)
  return a.deform(center+d*(ra[...,None]*sz))+d*thick[...,None]
 return sample
def line(a,tt):
 t=abs(np.arctan2(np.sin(tt),np.cos(tt)))
 l=np.interp(t,[0,.24,.5,.76,1.05,1.28,1.58,1.77,2.18,2.57,3.15],[1.021,.944,.997,1.022,1.147,1.53,1.672,1.822,2.17,2.32,2.34])
 if a.k=='K':l-=.196*step(1.218,.493,t)
 if a.k=='N':l-=.21*step(1.508,.6,t)
 if a.k=='S':l-=.065*step(1.05,.35,t)
 if a.k=='A':l+=.047*step(.63,0,t)
 return l+.017*np.sin(12.*tt)+.0075*np.sin(23*tt)
def flexHair(g,a,start,loose=None,tip=-290):
 for mesh in g.v[start:]:
  dz=(mesh[:,2]-a.H)/a.mm
  # gentle spring and wind; near the nape reduce exaggerated twisting
  r=step(-61,-201,dz);s=step(-195,tip,dz)
  if loose=='front':
   r=step(-63,-233,dz);s=step(-197,-312,dz)
  g.weight([('head',1.-r),('tresses' if loose!='front' else 'lock',r*(1.-s)),('tail' if loose!='front' else 'lock',r*s)],mesh)
def plait(g,a,points,rads,col,glint,turns,th=.58,n=6,side=X):
 u=a.mm;q=int(turns*13+6);P=samples(a.point(points),q);v=np.linspace(0,1,q)
 d=unit(np.gradient(P,axis=0));U=unit(np.cross(side,d));B=unit(np.cross(d,U))
 rr=samples(V(rads),q,'pchip')[:,None]*u
 for j in range(3):
  ang=(2*pi*(j/3.+v*turns))[:,None]
  path=P+rr*(.626*np.sin(ang)*B+.485*np.sin(2*ang)*U)
  comb(g,path,rr*V(th,th*.922),col,glint,n=n,q=q,fan=.465,key=3+j*1.538)
def haircap(g,a,sample,rng):
 u=a.mm;k=a.k;pitch={'Y':8,'A':10,'N':6,'K':10,'S':4}[k]
 t=np.linspace(-pi,pi,96,endpoint=False)[None,:];z=np.linspace(.003,1.,32)[:,None]
 p=z*line(a,t)
 P=sample(t,p,1.185+3.81*np.sin(z*pi))
 g.grid(a.point(P),tone(a.hair,.83),22,aux=np.stack(np.broadcast_arrays(z,t*3.,z*0.),axis=2),flip=True)
 # layered clumps follow the cranium then gather into different silhouettes
 for s,sf in sidePairs():
  for j in range(32):
   t0=.05+(j+.44)*pi/32+rng.uniform(-.04,.04)
   gap=1.0+abs(t0-1.4)/3.
   ini=line(a,t0*s)
   a0=sample(t0*s,ini+.01,.463)
   t1=.92+t0*.68
   if t0>2.3:t1=t0+.12
   if k=='K':
    end=V([39*s,-12,105])+V([s*23,83,13])*np.sin(t0)
    end+=V([s*rng.uniform(-6,9),rng.uniform(-14,27),rng.uniform(-9,24)])
   elif k=='S':end=V([s*(4+20*np.sin(t0)),76,60])
   elif k=='N':end=V([s*(7+22*np.sin(t0)),97,34])
   else:end=V([s*(4+43*np.sin(t0)),91,2])
   mid=(.331+.29*np.sin(t0*.55))*ini
   T=V([t0,t0+.026,t0+.074,t0+.262,t1,t1*.47+pi*.53])*s
   Q=V([ini,ini-.069,ini-.241,.537*ini,.41+.23*t0,.578+.26*t0])
   z0=samples([-.514,3.,6.,10,10.,7],len(T))*pitch/10
   # side hair sweeps rearwards rather than over the crown
   if t0>.39:
    T=(t0+V([0,.061,.187,.47,.91,1.461])*(pi-t0)/1.91)*s
    Q=ini+(.887+.07*t0-ini)*V([0,.052,.153,.388,.68,.93])
    Q-=V([0,.049,.139,.201,.1,0])*smooth(1.63,.37,t0)
   if k=='A' and t0<1.14:
    z0[2:]+=V([3.,8.,7.,4.])
   if t0<.416:
    T=V([t0,t0+.016,t0+.12,t0+.47,t0+1.93,2.945])*s
    Q=V([ini,ini-.116,ini-.343,.402,.26,.704])
    z0*=.49
   if k=='K' and t0<1.056:
    T+=V([0,.005,.027,.128,.394,.255])*1.24
    Q=V([ini,ini-.078,ini-.281,.38,.236,.149])
    z0+=V([0,1.88,5.,10.,11.2,9.6])
    end=V([s*(4+33*t0)+22,31+25*t0+rng.uniform(-11,24),124-15*t0+rng.uniform(-7,15)])
   path=sample(T,Q,z0);path[0]=a0
   path=np.vstack([path,end])
   if k=='K' and t0>1.066:
    path[-2:]=V([[s*53.,78.,33.],[s*rng.uniform(22,64),109.,rng.uniform(-8.,65.)]])
   if t0>2.56:path=path[:5]
   # External ear and temple must stay clear of the swept-back hair.
   if 1.31<t0<1.91:
    path[:,0]=np.clip(path[:,0],-76.11 if k!='S' else -90.,76.11 if k!='S' else 90.)
    path[0,2]+=5.;path[1,2]+=4.
   path[1:-1]=.155*path[:-2]+.69*path[1:-1]+.155*path[2:]
   wid=rng.uniform(.79,1.31)
   rr=V([2.2,5.7,7.6,9.6,10.8,8.2,.2])[:len(path)]*wid;rr[-1]=.28
   col=mix(rgb(a.hair),rgb(a.hl),rng.uniform(.0,.3) if k=='N' else rng.uniform(0,.125))
   comb(g,a.point(path),u*np.stack([rr*1.268,rr*(.952 if k=='K' else .669)],axis=1),col,a.hl,q=21,n=9,guide=unit(a0),fan=.51*s,fly=1 if t0<1.76 else 0,key=rng.random()*13)
  # fine hairs along the front widow's peak
  for j in range(61):
   t0=(j+rng.uniform(-.5,.55))*.0233
   ini=line(a,t0*s)+rng.uniform(.019,.083)
   T=s*(t0+V([0,.0,.049,.14,.205])*(.51+t0))
   q=ini-V([0,.057,.131,.31,.424])*(1.08-.323*t0)
   path=sample(T,q,V([-.45,1.29,3.8,7.5,10.]))
   col=mix(rgb(a.hair),rgb(a.hl),rng.uniform(.0,.48))
   g.tube(a.point(path),u*V([.06,.279,.501,.381,.06])*rng.uniform(.59,1.4),col,22,q=9,n=4)
def nape(g,a,rng):
 k=a.k;u=a.mm
 g.joint('tresses',a.point([0,83,-86]),'head',.102,-Z)
 g.joint('tail',a.point([0,130,-217]),'tresses',.115,-Z)
 g.joint('lock',a.point([0,-54,-98]),'head',.124,-Z)
 g.bone('head')
 if k=='K':
  for s,_ in sidePairs():
   for j in range(12):
    f=(j+.5)/12
    t0=1.76+f*1.26
    tx=s*78*np.sin(t0);ty=-83*np.cos(t0)
    pp=[[tx*.81,ty*.74,47],[tx,ty,23],[tx+3*s,ty+7,-12],[tx*.9+6*s,ty+6,-51],[tx*.77+11*s,ty+11,-77+12*f+rng.uniform(-7,16)]]
    comb(g,a.point(pp),u*V([1,10,9.2,7.9,.24]),a.hair,a.hl,q=15,n=8,guide=unit(V(tx,ty,0)),fan=-s*.54,key=2*j+.7)
  return
 beg=len(g.v)
 if k in 'NS':
  j=k=='S';w=1.33 if j else .938
  col=a.hair;hi=a.hl
  P=V([[0,74,55],[0,108,56],[4,131,19],[12,114,-86],[14,126,-165],[8,163,-272],[-3,189,-366],[-19,192,-429],[-29,185,-457]])
  if not j:P[:,2]=P[:,2]*.74-21;P[:,1]*=.943
  plait(g,a,P,V([19,28,26,23,19,15,12,10,8])*w,col,hi,4.135 if j else 3.691,n=12)
  for pos in [1,7]:
   d=unit(P[pos+1]-P[pos-1])
   R=triad(d)[:,[1,2,0]]
   rad=(30 if pos==1 else 10)*u*w
   for h in [-4.5,0,4.5]:g.ring(a.point(P[pos]+d*h),rad,2.3*u,a.gold if not j else '704c36',3 if not j else 23,R=R,n=31,m=6)
  for t in np.arange(16)*2*pi/16:
   L=P[7];X0=V([sin(t),cos(t),0])*w
   pp=[L+X0*6.,P[8]+X0*12.,P[8]+X0*11.+V([-6,0,-22]),P[8]+X0*7+V([-13.,9.,rng.uniform(-59,-38)])]
   comb(g,a.point(pp),u*V([2,6.3,4.1,.05]),col,hi,q=8,n=7,key=t)
 else:
  for s,sf in sidePairs():
   for j in range(25):
    t=(j+.435)/25
    X0=s*(32+49*np.cos(1.58*t));Y0=37+t*61
    L=rng.uniform(-343,-244) if k=='A' else rng.uniform(-480,-337)
    L+=43*(1-t)
    r=V([6.,17.,21.,23.,19.,14.,8.,.14])*rng.uniform(.84,1.19)
    y=V([Y0*.57,Y0,Y0+14,Y0+24,Y0+58,Y0+93,Y0+104,Y0+123])
    x=V([X0*.731,X0,X0*1.11,X0*1.17,X0*1.23,X0*1.3,X0*1.28,X0*1.12])
    z=V([69.,44,1,-67,-141,-178+.09*L,.806*L,L])
    wiggle=7.8 if k=='Y' else 16.
    phi=rng.uniform(0,pi*2)
    x+=np.sin(phi+np.arange(8)*2.115)*wiggle;y+=np.sin(1.2+phi+np.arange(8)*2.6)*wiggle
    p=np.stack([x,y,z],1)
    col=mix(rgb(a.hair),rgb(a.hl),rng.uniform(0.,.168))
    comb(g,a.point(p),np.stack([r,r*.731],1)*u,col,a.hl,q=28,n=11,guide=X,fan=s*1.393,fly=1,key=phi)
   if k=='Y':
    for j in range(2):
     points=V([[s*85,15+21*j,49],[s*96,52+16*j,23],[s*98,62+21*j,-58],[s*108,89+25*j,-126],[s*125,111+19*j,-199],[s*116,151+13*j,-293]])
     plait(g,a,points,[5,7,7,6,4,2],a.hair,a.hl,5.27,n=6)
     g.orb(a.point(points[-1]),u*V(5,5,11),a.gold,3)
 flexHair(g,a,beg)
 # Temple locks / sideburns and free strands.
 for s,sf in sidePairs():
  g.bone('head')
  path=V([[58,-52,64],[70,-43,29],[73,-32,-1],[69,-31,-31],[66.5,-31,-63]])
  if k=='S':path[:,:2]*=1.153
  if k=='N':path[:,1]+=5.6
  path[:,0]*=s
  for j in range(10):
   delta=rng.uniform(-4,4)
   P=path+V([s*j*.256,j*1.35,delta])
   P[-1,2]+=rng.uniform(-8.,14.)
   P[0]=V([s*43,-50,53]);P[1]+=[-s*1.,3.,3.]
   comb(g,a.point(P),u*V([1.1,5.3,5.7,3.2,.14]),a.hair,a.hl,q=13,n=7,guide=X,fan=s*.19,key=j*2.61,fly=1)
  if k in 'SN':continue
  start=len(g.v)
  pp=V([[50,-64,62],[62,-65,37],[70,-52,-5],[71,-41,-48],[80,-54,-101],[89,-72,-159],[101,-106,-207],[96,-133,-271],[71,-139,-341]])
  pp[:,0]*=s
  pp[:3,0]-=V([6.3,3.5,1.9])*s
  if k=='A':
   pp[:,0]+=s*3.7*np.cos(np.arange(len(pp))*2.51);pp[:,2]-=7.
   if s==-1:pp[4:,2]*=.732
  if k=='Y' and s<0:
   pp[:,1]+=V([0,7,12,22,30,50,70,60,60])
   pp=pp[:6]
  for j in range(6 if k=='Y' else 12):
   path=pp.copy()
   path[:,0]+=s*(j*.83+np.sin(np.arange(len(pp))*1.5+j*.78)*(4.8 if k=='Y' else 7.4))
   path[:,1]+=np.sin(j*1.83)*6+np.sin(np.arange(len(pp))*1.5+j*1.34)*5.05
   path[0]=V([48*s,-52,54])
   path[1]+=V([-2*s,2.,2])
   path[-1,2]+=rng.uniform(-16,29)
   r=V([1.,7.,6.4,5.1,5.3,5.8,4.,3.76,.146])[:len(pp)]*rng.uniform(.64,1.36);r[-1]=.17
   if k=='A':r*=1.43
   comb(g,a.point(path),r*u,a.hair,a.hl,q=25,n=8,guide=-Y,fan=.95*s,fly=1,key=j*.995)
  flexHair(g,a,start,'front')
def beard(g,a,rng):
 if a.k not in 'SN':return
 s0=a.k=='S';u=a.mm;front=fn(a.gen)
 def start(x,z,off=.0):
  return a.deform([x,front(x,z)+off,z])
 hue=lambda:mix(rgb(a.hair),rgb(a.hl),rng.uniform(.012,.109 if s0 else .37))
 g.bone('jaw')
 # Layered whiskers follow the ramus onto the chin. Overlap half of each row.
 for sign,sf in sidePairs():
  for j in range(24):
   t=(j+.3)/24
   x=sign*(1.+61*t)
   z=-92+48*t**2.33
   r=start(x,z,1.37)+V(0,.5,rng.uniform(-4,3))
   offset=(9+14*(1.-t)) if not s0 else 5+10*(1.-t)
   tip=u*(30+75*(1.-t)) if not s0 else 0.
   P=V([r,r+V([2*sign,-6,-16]),r+V([sign*1.21,-9,-33]),[r[0]*.63,-115+51*t-(19 if s0 else 0),-147+19*t],[r[0]*.51,-98+33*t-(26 if s0 else 0),-171+19*t+rng.uniform(-12,6)]])
   if s0:
    P[1:,    2]+=V([0,3,6,18])
    P[3:,0]*=1.42
   if abs(x)<18:P[-2:,1]-=8
   comb(g,a.point(P),u*V([.71,6.3,7.128,6.91,.19])*rng.uniform(.81,1.28),hue(),a.hl,q=14,n=8,guide=-Y,fly=1,key=6.7*t)
  for j in range(48):
   t0=(j+.8)/48;xx=sign*(.6+t0*51.4)
   z=-85.2+28*t0**2
   r=start(xx,z,.72)
   m=-8.5*(1.-t0)
   L=rng.uniform(-33,-16) if s0 else rng.uniform(-71,-41)
   end=V([r[0]*.938+sign*2.,r[1]+m*.86+5.6*t0,r[2]+L])
   comb(g,a.point([r,r+V([sign*1.48,-5.,-10]),.46*r+.54*end+V([sign*1.32,-9.36,-1.23]),end]),u*V([.19,3.89,4.14,.17]),hue(),a.hl,q=9,n=6,guide=-Y,key=3+t0*2.7)
  for j in range(144):
   f=rng.uniform(0,1)
   x=sign*(1+f*63.25);z=-84.5+42*f**2+rng.uniform(-4,3.1)
   st=start(x,z,.03);d=rng.uniform(27,63)
   # short wisps upstream of the long beard locks; irregular endings
   t0=V([sign*rng.uniform(-2.1,1.2),rng.uniform(-4.8,-1.6),-8])
   t1=V([-sign*3.26*f,-9.6+f*4,-20.])
   t2=V([-sign*31*f,-13.1+f*11,-d])
   if not s0:t2[2]-=10.
   q=V([st,st+t0,st+t1,st+t2])
   rr=V([.106,.825,.847,.06])*rng.uniform(.42,1.46)
   comb(g,a.point(q),rr*u,hue(),a.hl,q=8,n=5,guide=-Y,key=rng.uniform(0,5))
  # moustache leaves the philtrum and lip centre clear
  g.bone('head')
  for j in range(0 if s0 else 24):
   a0=j/23;x=.34+16.61*a0
   z=-55.3-4.7*a0+rng.uniform(-1.91,1.34)
   r=start(x*sign,z,-.406);c=start((18.26+7.1*a0)*sign,-62.7-4*a0,-5.72)
   pt=start((27.94+6*a0)*sign,-78.5,-8.3)
   if s0:
    P=V([r,.52*r+.48*c+V([-1.5*sign,-8.,-1.24]),c+V([0,-4.44,0]),pt+V([8*sign,3,11.9])])
    rr=V([.16,2.88,2.22,.11])
   else:
    P=V([r,.49*r+.51*c+V([-2.1*sign,-5.47,.34]),c,pt,pt+V([2.94*sign,-1.3,rng.uniform(-32.,-18.)])])
    rr=V([.36,2.311,3.426,3.13,.1])
   comb(g,a.point(P),u*rr,hue(),a.hl,q=11,n=6,guide=-Y,fly=1,key=1.267*j)
  g.bone('jaw')
 if not s0:
  for j in range(3):
   ox=(j-1)*17
   P=V([[ox,-109,-117],[ox,-115,-142],[ox*.84,-106,-169],[ox*.52,-91,-201],[ox*.41,-87,-224]])
   plait(g,a,P,[9,11,9,6.83,3.11],rgb(a.hair),a.hl,1.38,n=7)
  for j in range(3):g.ring(a.point([0,-94,-194-4*j]),[19*u,10*u],2.01*u,a.gold,3,rx(.25),36,7)
def hairstyle(g,a):
 g.group(a.k+' · '+people[a.k]+' / 发束',maskOf[a.k],a.k+'.');g.bone('head')
 rng=np.random.default_rng(ord(a.k)*71)
 samp=cap_shape(a)
 haircap(g,a,samp,rng);sprays(g,a,samp,rng);nape(g,a,rng);beard(g,a,rng)
 # Preserve space behind the helix instead of allowing locks to cross through it.
 for data in reversed(g.v):
  if data[0,7]==20:break
  if data[0,7]!=22 or int(data[0,16])!=g.bindex('head'):continue
  w=(data[:,:3]-a.eyes)/a.mm;x,y,z=w.T
  width=89 if a.orc else 73
  sh=step(-10.,5.,y)*step(39.,12.,y)*step(21.,-2.,z)*step(-70.,-38.,z)
  dx=np.maximum(0,abs(x)-width)
  dz=sh*step(width-1,width+4,abs(x))
  data[:,0]-=a.mm*np.sign(x)*dx*sh
  data[:,2]+=a.mm*dz*.313*np.clip(6-z,0,11.)
 crown(g,a)
def sprays(g,a,samp,rng):
 # Additional flow strands traverse the coarse locks, following the parietal ridge
 k=a.k;u=a.mm
 if k=='S':nr=37
 elif k in 'AY':nr=76
 else:nr=59
 for s,_ in sidePairs():
  for i in range(nr):
   t0=(i+.22)*1.688/nr
   ini=line(a,t0*s)
   lift=V([0.,1.36,5.69,9.4,11.1,12.8,10.2,5.6])
   T=t0+(2.691-t0)*V([0,.041,.121,.255,.394,.562,.75,1.0])
   Q=(.972-ini)*V([0,.012,.052,.116,.211,.327,.732,1])+ini
   Q+=V([.028,.0,-.121,-.211,-.279,-.291,-.108,0.])*smooth(1.44,.05,t0)
   if k=='K':Q[4:]-=V([.119,.148,.06,.007])
   if k=='A':lift+=V([0,1.1,3.,4.,5,5,3,0])
   Q[0]+=.018;Q-=rng.uniform(-.029,.059);Q-=max(0.,t0-1.24)*.67
   P=samp(T*s,Q,lift*rng.uniform(.724,1.413))
   P[1:-1]=.18*P[:-2]+.64*P[1:-1]+.18*P[2:]
   c=mix(rgb(a.hair),rgb(a.hl),rng.uniform(.0,.189 if k!='N' else .548))
   r=V([.14,.77,1.57,2.1,2.3,2.04,1.2,.07])*rng.uniform(.384,1.65)
   comb(g,a.point(P),r*u,c,a.hl,q=16,n=5,guide=unit(P[1]),fan=.47,key=i*.482,fly=int(i%4==0))
 # asymmetrical sweep over the centre line
 for j in range(20 if k in 'YA' else 9):
  t=j/19.;start=-.43+t*.71
  p0=line(a,start);L=(13 if k=='A' else 8 if k=='Y' else 4.71)
  T=V([start-.064,start-.02,start+.14,start+.38,start+.82,start+1.226,start+1.866,start+2.382])
  Q=V([p0-.034*t,p0-.053-.05*t,.776-t*.10,.683-t*.275,.601-t*.24,.521-t*.171,.667,.812])
  Z0=V([-2,4.,L+1,L+5,L+7,L+4,6,1.])+rng.uniform(-3.6,2.7)
  P=samp(T,Q,Z0)
  col=mix(rgb(a.hair),rgb(a.hl),rng.uniform(.02,.192))
  comb(g,a.point(P),u*rng.uniform(.57,1.15)*V([.1,2.48,3.71,4.64,5.21,4.67,3.31,.06]),col,a.hl,22,7,guide=unit(P[1]),fan=.773,fly=j%2,key=4.1*j)

def brooch(g,c,face,up,w,h,col,gem,detail=1,angle=0):
 face=unit(face);u=unit(np.cross(up,face));v=unit(np.cross(face,u));rotmat=np.column_stack((u,v,face))@rz(angle);u,v=rotmat[:,0],rotmat[:,1]
 rad=.093*w
 g.orb(c,V(w*.88,h*.88,w*.24),tone(col,.5),3,rotmat,n=14,m=8)
 g.ring(c,[w,h],rad,col,3,rotmat,n=26,m=6)
 g.ring(c+face*w*.067,[.791*w,.799*h],rad*.61,col,3,rotmat,n=25,m=5)
 if detail:
  for s in [-1,1]:
   for e in [-1,1]:
    p=[c+s*u*(w*.165)+e*v*(h*1.32),c+s*u*(w*.369)+e*v*(h*1.061),c+s*u*(w*.951)+e*v*h*.485,c+u*s*(w*1.303)]
    g.tube(p,rad*V([.047,.471,.702,.24]),col,3,n=5,q=10)
   g.orb(c+s*v*h*1.11,V(.091*w,)*3,col,3,n=9,m=6)
 g.orb(c+face*w*.169,V(.669*w,.75*h,.354*w),gem,28,rotmat,n=18,m=10)
 g.orb(c+face*w*.478-v*.173*h-u*.112*w,V(.113*w,.313*h,.01*w),'acdaed',6,rotmat,n=7,m=4)
def crown(g,a):
 k=a.k;u=a.mm;c=a.gold
 g.group(k+' · '+people[k]+' / 头饰',maskOf[k],k+'.');g.bone('head')
 front=fn(a.gen)
 for s,sd in sidePairs():
  # ear cuff follows the extended auricle below its point
  p,f,_=baseHead(a.gen);x,y,z=p.T
  sel=(s*x>67)&(z>-45)&(z<-25)&(y> -30)&(y<11)
  v=a.deform(p[sel])
  ear=v[(v[:,0]*s+.124*v[:,1]-.127*v[:,2]).argmax()]
  co=a.point(ear+V([-s*3.6,-2.,-6.9]))
  R=rz(s*.68)@rx(pi*.5)
  if k!='S' or s<0:
   g.ring(co,[5.61*u,8.12*u],1.13*u,c,3,R=R,n=34,m=8)
   if k in 'YA':
    g.ring(co-Z*11.*u,[3.61*u,5.8*u],.644*u,c,3,R=R,n=27,m=6)
    brooch(g,co-Z*u*22.,unit([.66*s,-1.,.08]),Z,4.14*u,7.76*u,c,a.stone if k=='Y' else 'dc4658',0)
  if k=='K':
   for i in range(3):
    g.orb(co+u*V([s*(3.08*i),2.54*i,6.+i*3.6]),V(2.5,1.7,2.5)*u,c,3,n=10,m=7)
   continue
  if k=='S':
   if s==-1:g.ring(co+V([-3,2,4])*u,[5.2*u,7.1*u],.86*u,c,3,R=R,n=31,m=6)
   continue
  if k=='N':
   # repeated three ring motif from the dragon, now on a narrow braided temple lock
   pts=V([[56*s,-45,53],[71*s,-55,27],[81*s,-42,-22],[77*s,-25,-48],[71*s,-17,-76]])
   plait(g,a,pts,[2.,4.28,4.41,4.,2.2],a.hair,a.hl,2.11,n=7)
   D=unit(pts[2]-pts[1]);R=triad(D)[:,[1,2,0]]
   for j in range(3):
    H=a.point(pts[2]-D*(j*7.9+2.))
    g.ring(H,5.809*u,1.822*u,c,3,R=R,n=31,m=8)
    g.ring(H+D*2*u,5.929*u,.586*u,'f2d793',3,R=R,n=31,m=5)
   continue
  # Fine wire headdress whose band descends towards the central gemstone
  def meridian(x,z,off):
   return a.deform(np.column_stack([x*s,front(x,z)-off,z]))
  fx=V([0,8,20,34,45,54,61,66.,71.])
  cx=samples(fx,39,'pchip')
  z0=V([32.,35.,42.,46.,45.,41.,40.,40.,43.] if k=='Y' else [33,36,45,49,47,40,39,44,51])
  cz=samples(z0,39)
  path=meridian(cx,cz,1.431+6.6*(cx/72.)**5)
  for off,ratio,cl in [(0,1.356,c),(4.35,.493,c),(-3.22,.478,c)]:
   delta=off+1.07*np.sin(.146*cx)
   pt=path.copy();pt[:,2]+=delta;pt[:,1]+=off*.12
   g.tube(a.point(pt),u*ratio,cl,3,n=7)
  for j in range(3,30,4):
   b=path[j];d=unit(path[j+1]-path[j]);facing=unit(V([s*abs(b[0])*.016,-1,.293]))
   g.plate(a.point(b),u*(d*8.+Z*(3.+j*.109)),facing,1.91*u,.91*u,c,3)
   if j%8==3:g.orb(a.point(b)+facing*1.48*u,V(1.12,1.12,1.12)*u,a.cream,3,n=9,m=6)
  curve=V([[43,-90,46],[61,-83,41],[77,-65,30],[85,-47,26],[90,-19,28],[91,5,42],[91,31,58]])
  curve[:,0]*=s
  if k=='A':
   curve[:,0]+=s*V([0,3,6,9,10,12,13])
   curve[:,2]+=V([0,2,7,15,20,31,41])
  g.tube(a.point(curve),u*V([.34,1.64,2.6,3.,3.2,1.95,.16]),c,3,n=9,q=29)
  pts=samples(curve,25)
  for j in range(8):
   h=pts[6+j*2];d=unit(pts[7+j*2]-pts[5+j*2])
   direction=unit(d*.818+Z*(.44 if j%2 else 1.57)+X*s*.19)
   N=unit(V([s*1.,-.58+j*.068,.195]));len0=14.+8*sin((j/8)*pi)
   if k=='A':len0*=1.655
   g.plate(a.point(h),direction*u*len0,N,4.11*u,1.867*u,c if j%2 else a.silk,3,0)
   g.tube([a.point(h)+N*1.77*u,a.point(h)+direction*u*len0],u*V([1.28,.12]),'ecce99',3,n=6)
  if k=='Y':
   cp=a.point(curve[3]+V([s*3.,0.,0.]))
   g.ring(cp,[11.6*u,16.1*u],1.32*u,c,3,R=rz(s*1.187)@rx(pi*.5),n=32,m=7,ab=(.012,5.426))
   brooch(g,cp,V([s,-.476,.016]),Z,4.83*u,8.44*u,c,'4aada5',0)
  else:
   root=V([0,-103.,41.])
   for j in range(3):
    delta=V([(6+j*8.57)*s,j*1.76,4.61+j*1.74])
    pp=a.point([root+delta,root+delta+V([s*(2.9+4.*j),4.,10]),root+delta+V([s*(6.9+3.55*j),7,19.4-4.132*j])])
    g.tube(pp,u*V([.63,2.6,.13]),c,3,q=12,n=7)
 if k in 'AY':
  center=a.point([0,-103.68,36.6 if k=='A' else 35.7])
  brooch(g,center,[0,-1,.16],Z,(8.61 if k=='A' else 5.43)*u,(13.6 if k=='A' else 10.2)*u,c,'d54942' if k=='A' else '43967b')
  if k=='Y':
   g.orb(center-u*Z*14.,V(1.35,1.35,2.63)*u,'dbd3b2',3,n=12,m=8)

