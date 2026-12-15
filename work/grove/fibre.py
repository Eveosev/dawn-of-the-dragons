from costume import *
def locks(g,src,num,rng,kind,loose=1.):
 # Fine filaments follow the same 3D guides as the combed clumps.
 # Each fibre is a narrow, slightly rolled 3D ribbon with a radial normal.
 for seg in src:
  if seg[0,7]!=22 or len(seg)<85:continue
  if np.all(seg[:7,12:14]==0):continue
  n=np.count_nonzero(seg[:,12]==seg[0,12])
  if n<5 or n>30 or len(seg)%n:continue
  grid=seg.reshape(-1,n,24)
  if grid.shape[0]<7:continue
  q=min(42,grid.shape[0])
  grid=grid[np.linspace(0,len(grid)-1,q).astype(int)]
  main=grid[:,:,:3].mean(1);w=grid[:,:,:3]-main[:,None,:]
  rr=np.linalg.norm(w,axis=-1).mean(-1)
  count=max(2,round(num*min(1.41,rr.mean()*150)))
  if rr.max()>.04 or rr.max()<.001:continue
  t=np.linspace(0,1,q)[None,:]
  rn=lambda *v:rng.uniform(*v,(count,1))
  bias=rn(.0,n)+(t-.5)*rn(-1.4,1.34)+rn(.018,.215)*np.sin(t*rn(5,13)+rn(0,6.28))
  i=np.floor(bias).astype(int);fc=(bias-i)[...,None]
  ix=np.arange(q)[None,:]
  R=w[ix,i%n]*(1-fc)+w[ix,(i+1)%n]*fc
  normal=unit(R);side=unit(np.cross(normal,unit(np.gradient(main,axis=0))))
  noisy=rn(.0,1.)**1.79*loose
  wave=np.sin(t*rn(4,14)+rn(0,6.28))*noisy
  drift=rn(-1.,1.)*noisy*.016*t**2.5
  lift=rn(.00047,.001421)+noisy*.0035+(.000944+noisy*.009)*np.sin(t*pi)**.68*(1.+.83*wave)
  path=main[None,:,:]+R*rn(1.,1.16)[...,None]+normal*lift[...,None]+side*(wave*.005+drift)[...,None]
  av=rn(.000055,.000176)*(.46+.91*np.sin(t*pi)**.72)*(1-t**6*.88)
  theta=rn(0,3.14)+t*rn(-1.,1.)
  W=(np.cos(theta)[...,None]*side+np.sin(theta)[...,None]*normal)*av[...,None]
  p=np.stack([path-W,path+W],axis=2)
  gcol=grid[ix,i%n,8:11]*rn(.78,1.55)[...,None]
  cs=gcol*rn(.87,1.093)[...,None]+rn(.0,.103)[...,None]
  c=np.broadcast_to(cs[:,:,None,:],p.shape)
  norm=np.broadcast_to(normal[:,:,None,:],p.shape)
  qaux=np.stack(np.broadcast_arrays(t,rn(.0,3.),V([kind])),axis=-1)
  aux=np.broadcast_to(qaux[:,:,None,:],p.shape)
  f=gridfaces(q,2)[None,:,:]+(np.arange(count)*q*2)[:,None,None]
  g.mesh(p,f,c,22,aux=aux,norm=norm)
  if rr.max()>.00371:
   count=min(max(2,count//2),9)
   group=normal[:count]*.42+side[:count]*.58
   wid=rn(.00162,.0051)*(.176+.82*np.sin(t*pi)**.724)*(1.-t**6*.921)
   tail=rn(-.008,.008)*t**3
   pos=path[:count]+(tail+.00149*np.sin(t*rn(3,12)+rn(-1,3)))[...,None]*group
   p=np.stack([pos-group*wid[...,None],pos+group*wid[...,None]],axis=2)
   aux=np.stack(np.broadcast_arrays(t[:,:,None],np.array([0,1])[None,None,:],rn(.58,69.)[...,None]),axis=3)
   f=gridfaces(q,2)[None,:,:]+(np.arange(count)*q*2)[:,None,None]
   g.mesh(p,f,c[:count],32,aux=aux,norm=norm[:count])
def flow(g,a,path,rr,col=None,fan=.53,q=19,up=-Y,key=1):
 u=a.mm
 comb(g,a.point(path),np.array(rr)*u,col if col is not None else a.hair,a.hl,q=q,n=9,guide=up,fan=fan,key=key)
def ferrule(g,a,p,d,r,h,col=None):
 c=a.gold if col is None else col;u=a.mm;R=triad(unit(d))[:,[1,2,0]]
 v=a.point(p)
 for j in (-1,0,1):
  g.ring(v+R[:,2]*h*u*.47*j,r*u,(1.06 if j else .91)*u,c,3,R,n=24,m=5)
 g.tube([v-R[:,2]*h*u*.46,v+R[:,2]*h*u*.46],r*u,tone(c,.81),3,n=17)
 for t in np.arange(9)*2*pi/9:
  q=v+R[:,:2]@V([cos(t),sin(t)])*u*r
  g.orb(q,V([1.33,1.43,h*.238])*u,a.cream,3,R,n=6,m=4)
def grow_crest(g,a,rng,samp):
 k=a.k;u=a.mm
 if k=='S':
  for s,sd in sidePairs():
   for j in range(5):
    x=s*(8+15*j)
    t=j/5.
    pp=[[x,-81+t*34,54-25*t],[x*1.01,-67+t*35,76-18*t],[x*1.136,-46,106-49*t*t],[x*1.16,27,106-19*t],[x*.67,82,79],[x*.52,109,52],[x*.42,107,15]]
    plait(g,a,pp,[5.1,8.9,10,10,9,9,.5],a.hair,a.hl,2.69,n=7)
 elif k=='N' or k=='K':
  # broad asymmetric ribbon above the forehead
  for j in range(22):
   f=(j+.3)/22;x=-47+f*93
   wave=sin(f*6.46+.1)
   if k=='N':
    p=[(x,-60+12*abs(x)/50.,58),(x-4,-71+10*abs(x)/50,74),(x+5,-71,86+wave*9),(x+8,-50,105+wave*13),(x+8,-14,113+wave*9),(x-8,34,110),(x-15,75,94+wave*12),(x-6,103,66+wave*19)]
   else:
    p=[(x*.68+9,-67+f*8,61),(x*.7+14,-85+8*f,73),(x*.89+1,-88,86+wave*8),(x-14,-69,99+wave*14),(x-29,-47,103+wave*8),(x-31,12,93),(x-42,61,65),(x-41,77,21+wave*21)]
   P=V(p)+rng.uniform(-4.4,4.4,(len(p),3))
   flow(g,a,P,[.31,2.7,5.15,6.4,7.2,6.,4.,.1],mix(rgb(a.hair),rgb(a.hl),rng.uniform(.15,.562 if k=='N' else .259)),fan=1.26,q=21,key=25+j*.329)
 elif k in 'YA':
  for s,sf in sidePairs():
   for j in range(13):
    f=j/12
    p=[[s*(1+f*8),-85+f*11,53],[s*(7+f*15),-86+f*7,63],[s*(27+f*11),-76+f*2,76+f*12],[s*(53+11*f),-55+12*f,75+9*f],[s*75,-17+9*f,52+21*f],[s*82,34,40+11*f],[s*54,65,21]]
    p=V(p)+rng.uniform(-3.4,3.4,(7,3))
    flow(g,a,p,[1.,3.7,7,8.4,8.3,6,.2],mix(rgb(a.hair),rgb(a.hl),rng.uniform(.0,.196)),q=17,up=Z,key=f*51+s)
def lengths(g,a,rng):
 k=a.k;u=a.mm;gen=a.gen
 g.joint('tresses',a.point([0,83,-86]),'head',.102,V(0,0,-1))
 g.joint('tail',a.point([0,130,-217]),'tresses',.115,V(0,0,-1))
 g.joint('lock',a.point([0,-54,-98]),'head',.124,V(0,0,-1))
 g.bone('head');i0=len(g.v)
 hl={'N':.485,'A':.29,'K':.155,'S':.181,'Y':.15}[k]
 shade=lambda:mix(rgb(a.hair),rgb(a.hl),rng.uniform(.009,hl))
 if k=='S':
  # Thick central plait. The braid runs down the outside of the rough hood.
  pp=[[0,76,74],[0,105,64],[0,128,29],[0,127,-31],[0,139,-87],[0,142,-124],[0,158,-185],[9,152,-218],[17,136,-295],[12,118,-337]]
  plait(g,a,pp,[16,29,27,25,26,27,23,19,15,9],a.hair,a.hl,3.91,n=9)
  ferrule(g,a,[0,117,48],[0,.71,-1],31,17,'977854')
  ferrule(g,a,[14,123,-309],[0,-.231,-1],17,14,'977854')
  for j in range(13):
   ang=2*j*pi/13
   off=V([cos(ang),sin(ang),0])
   p=V([[14,125,-307],[12,114,-329],[25,114,-353],[19,122,rng.uniform(-398,-354)]])+off*V([8,12,13,14])[:,None]
   flow(g,a,p,[2,7,6,.1],shade(),q=10,key=j)
 else:
  ext={'K':-224,'N':-177,'Y':-495,'A':-451}[k]
  for j in range(62 if a.fem else 56):
   f=(j+.5)/(62 if a.fem else 56)
   ang=f*pi-.5*pi
   x=sin(ang);y=cos(ang)
   q=np.linspace(0,1,10)
   z=ext*rng.uniform(.79,1.11)
   X=x*V([65,79,85,89,97,122,136,152,158,164])*(1.1 if k=='K' else 1.05)
   Y=y*V([55,78,88,90,102,93,87,96,80,74])+V([.0,0,9,12,21,35,65,74,89,87])
   if k in 'KN':Y+=V([0,0,1,3,8,7,2,11,22,46]);X[-5:]*=1.05
   else:Y[-6:]+=V([22,38,40,36,19,9])
   Z=np.interp(q,[0,.2,1],[70,2,z])
   noise=(.24+.76*q)
   amp=(8.3 if k in 'NK' else 14.7)
   X+=np.cos(q*17.3+f*10.+rng.uniform(-.43,.45))*noise*amp
   Y+=np.sin(q*16.5+f*17.4+rng.uniform(-.74,.591))*noise*amp
   p=np.stack([X,Y,Z],axis=1)+rng.uniform(-5,5,(10,3))
   p[2:,1]+=step(47.,81.,abs(p[2:,0]))*V([31,36,31,26,12,8,4,2])
   if k=='N':
    p[:,2]+=V([0,2,3,4,5,10,13,27,45,84])*rng.uniform(.0,.844);p[:,1]+=V([0,1,8,9,26,39,61,78,102,117])*rng.uniform(.36,1.36)
    p[2:,2]+=24.*np.sin(2.9+f*32.+np.arange(8)*1.14)*rng.uniform(.13,.629)
   rr=V([1.5,8,10,11,10,9,8,7.,4,.12])*rng.uniform(.79,1.381)
   flow(g,a,p,rr,shade(),fan=rng.uniform(-1.83,1.56),q=24 if a.fem else 18,up=unit(V([x,y,.3])),key=48*f)
  # strong windswept side wisps
  if k in 'NK':
   for s,side in sidePairs():
    for j in range(31):
     y0=rng.uniform(-31,53);z0=rng.uniform(37,74)
     X=V([54,69,73,78,91,97,105])+rng.uniform(-9,5,(7,))+rng.uniform(.0,1.)*np.arange(7)*2.6
     Y=np.linspace(y0+21,122+rng.uniform(-21,71),7)
     Z=np.linspace(z0,rng.uniform(-119,1) if k=='N' else rng.uniform(-186,-99),7)
     Z+=np.sin(np.arange(7)*1.351+j*.3)*(10.81 if k=='N' else 7.8)
     if k=='N':
      Y+=V([0,10,18,25,44,62,95])*rng.uniform(.43,1.4)
      Z+=V([0,4,12,24,31,37,44])*rng.uniform(.1,1.56)
     flow(g,a,np.stack([s*X,Y,Z],axis=1),V([2,6,7,7,6,3.5,.17])*rng.uniform(.369,1.11),shade(),q=16,key=j-.1437,up=V([s,0,0]))
 locks(g,g.v[i0:].copy(),6,rng,2,.85);flexHair(g,a,i0)
 g.bone('head');i0=len(g.v)
 if k in 'AYK':
  for s,sd in sidePairs():
   n=43 if k=='A' else 27 if k=='Y' else 8
   length=-435 if k=='A' else -402 if k=='Y' else -218
   for j in range(n):
    f=(j+.5)/n;z0=length*rng.uniform(.768,1.17)
    if k=='K':
     p=[[s*48,-41,71],[s*62,-39,62],[s*71,-38,35],[s*68,-44,-7],[s*74,-38,-37],[s*79,-59,-74],[s*69,-60,-112],[s*79,-51,z0]]
     rr=V([.9,6,6.1,6,4.,5.,3,.1])
    else:
     zoff=0 if k=='Y' else 11
     p=[[53,-47,56],[63,-47,39],[70,-37,13],[71,-33,-10],[65,-59,-56],[89,-57,-108],[83,-89,-153],[113,-122,-200],[137,-144,-247],[132,-150,-289],[151,-144,-341],[137,-141,-398],[165,-139,-434]]
     p=V(p);p[:,0]+=V([0,2,4,12,15,16,21,34,53,60,61,61,61])*(f-.43)+zoff*f
     p[:,1]+=V([1,1,2,6,5,8,4,8,13,21,22,23,24])*(f-.5)*1.18
     p[:5,2]*=.759+(.241*z0/-434)
     p[5:,2]=np.linspace(-112.,z0,len(p)-5)
     p[2:8,1]-=V([6,4,5,8,13,14])
     wave=rng.uniform(-.91,.87)+f*6.
     p[:,0]+=np.sin(np.linspace(0,21,len(p))+wave)*V([1,2,3,5,4,9,13,13,20,22,23,24,27])
     p[:,1]+=np.cos(np.linspace(0,24,len(p))+wave)*V([1,2,3,4,6,9,9,10,15,17,18,15,13])
     p[:,0]*=s
     p[6:,1]-=V([6,16,24,24,29,34,33])+17*(.5-f)
     if k=='Y':p[5:,0]+=s*V([-2,-11,-24,-23,-19,-32,-32,-39])
     p[1:-1]=p[:-2]*.141+p[1:-1]*.718+p[2:]*.141
     rr=V([1.,6,6,5,5,5.,6,6,6,5,4.72,3,.11])
    p=V(p)+rng.uniform(-1.81,1.81,np.shape(p))
    flow(g,a,p,rr*rng.uniform(.26,1.063),shade(),fan=s*1.871,q=61 if a.fem else 17,key=f*41)
   # fine loose wisps bending across the cheekbones
   for j in range(8):
    phi=rng.uniform(-.55,.51)
    q=[[s*35,-75,65],[s*53,-75,55],[s*59,-72,26],[s*69,-69,9],[s*64,-72,-15],[s*61,-76,-31],[s*67,-75,-58],[s*69,-74,-89]]
    C=V(q)
    C[:,0]+=s*7.2*np.sin(phi+np.arange(len(C))*1.32+.49*j);C[:,1]+=rng.uniform(-5.,3.)
    C[2:,2]*=rng.uniform(.62,1.12)
    C[:2,1]+=V([11,8])
    C[1:,1]-=V([5.,6.,6.,11.,12.,11.,8.])
    flow(g,a,C,V([.27,.51,.994,.831,1.02,.72,.47,.04])*rng.uniform(.21,1.46),shade(),q=24,key=j)
  if k=='K':
   for j in range(23):
    d=rng.uniform(-7,6);F=V([[28,-72,64],[16,-93,80],[-13,-103,78],[-28,-114,52],[-47,-109,23],[-64,-99,-5],[-76,-74,-27],[-83,-64,-77]])
    F[:,0]+=d+np.arange(len(F))*rng.uniform(-1.3,.74)
    F[:,2]+=rng.uniform(-9,13)
    F[2:-1]+=rng.uniform(-5,5,(5,3))
    flow(g,a,F,V([.8,4.,5.2,6.,4.4,3.,2.,.08])*rng.uniform(.37,1.29),shade(),q=24,fan=.38,key=j)
 if k in 'NAYS':
  for s,side in sidePairs():
   if k=='N':p=[[s*44,-49,65],[s*66,-35,53],[s*74,-25,32],[s*75,-14,-13],[s*79,-26,-49],[s*82,-33,-82],[s*95,-66,-123],[s*98,-85,-152],[s*105,-101,-189]]
   elif k=='S':p=[[s*47,-62,66],[s*73,-53,59],[s*84,-32,28],[s*92,-28,-14],[s*97,-30,-62],[s*107,-46,-106],[s*112,-105,-149],[s*105,-142,-191],[s*81,-177,-226],[s*72,-186,-259]]
   else:p=[[s*46,-64,64],[s*72,-55,38],[s*78,-53,-48],[s*82,-81,-103],[s*96,-108,-146],[s*106,-142,-187],[s*115,-177,-244],[s*112,-206,-317],[s*141,-214,-380]]
   rad=11.6 if k=='S' else 9.21 if a.fem else 6.4
   rads=rad*(.781+.19*np.sin(np.linspace(0,pi,len(p))));rads[-1]=1.
   plait(g,a,p,rads,a.hair,a.hl,5.47 if not a.fem else 8.39,n=8)
   for ix in ([2,4,7] if k in 'NY' else [3,6,8] if k=='S' else [2,5,7]):
    ferrule(g,a,p[ix],V(p[ix+1])-V(p[ix-1]),rad*1.068,rad*1.68)
 locks(g,g.v[i0:].copy(),8,rng,3,.841);flexHair(g,a,i0,loose='front')
def whiskers(g,a,rng):
 k=a.k;u=a.mm;orc=a.orc
 if k not in 'NS':return
 if k=='S':
  from shaman import beard
  return beard(g,a,rng)
 g.bone('head')
 front=fn(a.gen)
 start=len(g.v)
 def shade():
  return mix(rgb(a.hair),rgb(a.hl),rng.uniform(.06,.701 if k=='N' else .416))
 if k=='N':
  for s,sf in sidePairs():
   for j in range(44):
    f=j/44;xx=3+23*f;zz=-65.8+3.*sin(f*1.45*pi)
    base=a.deform([s*xx,float(front(xx,zz))-.45,zz])
    pp=V([[0,1,1],[s*1.34,-.7,-.4],[s*5,-.38,-2.7],[s*12,2.1,-4.7],[s*21,7,-18.2]])*.789
    pp[-1]+=V([s*2,1.,rng.uniform(-7,0)])
    flow(g,a,base+pp,[.21,1.11,1.26,.864,.05],shade(),q=15,key=j,up=Z)
 mid=len(g.v)
 g.bone('jaw')
 for j in range(85 if not orc else 81):
  x=rng.uniform(-34.,34.) if not orc else rng.uniform(-23.,23.)
  z=-91.9-5.51*np.sin(x*.16)+rng.uniform(-5.,4.)
  basis=a.deform([x,float(front(x,z))-.74,z])
  d=sin(x*.075);w=rng.uniform(.6,1.21)
  if k=='N':
   P=V([basis,basis+V([d*1.3,-5.,-7]),[x*1.19,-117+abs(x)*.272,-118],[x*1.02,-118+abs(x)*.17,-141],[x*.662,-124+abs(x)*.07,-165],[x*.27-5,-137,-187*w-11]])
   P[-1,2]=min(-179,P[-1,2]);rr=V([.77,1.51,2.18,2.41,1.36,.063])*rng.uniform(.393,1.204)
  else:
   P=V([basis,basis+V([d,-5.9,-5.]),[x*1.35,-140+abs(x)*.381,-118],[x*.91,-141+abs(x)*.11,-145],[x*.72,-143,-164],[x*.63-2,-139,-176]])
   rr=V([.5,3.2,6.,7.1,5.28,1.21])*rng.uniform(.671,1.172)
  P[2:]+=rng.uniform(-6.1,6.1,(len(P)-2,3))
  flow(g,a,P,rr,shade(),q=16,fan=-.33*d,key=j)
 if orc:
  pp=V([[0,-139,-128],[0,-144,-152],[-1,-144,-179],[-3,-147,-202],[-6,-147,-233],[-4,-154,-259],[1,-166,-276]])
  plait(g,a,pp,[14,19,18,16,15,11,6],a.hair,a.hl,2.364,n=8)
  for ix in [2,5]:ferrule(g,a,pp[ix],V(pp[ix+1])-pp[ix-1],18 if ix==2 else 13,15)
  for i in range(12):flow(g,a,pp[-1]+V([[0.,0.,18],[0.,0.,0],[i*.76,0,-19],[i,9,-24]])+rng.uniform(-6,6,(4,3)),[1.,5.,4.,.08],shade(),q=8,key=i)
 locks(g,g.v[mid:].copy(),12,rng,4,1.)
 for j in g.v[mid:]:
  if k=='N':j[:,8:11]*=.716
  d=step(-99,-181,(j[:,2]-a.H)/u)
  g.weight([('jaw',1.-.78*d),('lock',.78*d)],j)
def tresses(g,a):
 k=a.k;rng=np.random.default_rng(ord(k)+1129)
 g.group(k+' · '+people[k]+' / 发束',maskOf[k],k+'.');g.bone('head')
 start=len(g.v);sampler=cap_shape(a)
 haircap(g,a,sampler,rng);sprays(g,a,sampler,rng)
 grow_crest(g,a,rng,sampler)
 locks(g,g.v[start:].copy(),8,rng,1,1.27)
 lengths(g,a,rng)
 whiskers(g,a,rng)
 for h in g.v[start:]:
  if h[0,7] not in (22,32):continue
  x,y,z=((h[:,:3]-a.eyes)/a.mm).T
  m=step(73,82,abs(x))*step(-7,11,y)*step(72,41,y)*step(41,4,z)*step(-62,-32,z)
  h[:,1]+=(m*a.mm*26.)
  if k=='N':
   # hold the loose side locks beneath the temple braid
   h[:,2]-=step(71,107,abs(x))*step(14,66,y)*step(78,11,z)*a.mm*37


 from wind import curls
 curls(g,a)
 from groom3 import gather
 gather(g,a,start)
