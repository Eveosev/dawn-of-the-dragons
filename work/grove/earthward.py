from skin import *
from panels import sewn,edge,lozenge
from drape import weave,lineTrim,lathe
# Heavy woven cowl, raw linen lining and a carved wooden prayer necklace.
def twill(g,P,C,flows=(1.,1.),mix0=.76,circular=False,k=47):
 n,m=P.shape[:2]
 t,u=np.meshgrid(np.linspace(0,1,n),np.linspace(0,1,m,endpoint=not circular),indexing='ij')
 g.grid(P,C,k,circular,aux=np.stack([t*flows[0],u*flows[1],np.full_like(t,mix0)],-1))
def seam(g,P,w=.00268,c='996343',k=24):
 g.tube(P,w,c,k,n=6)
def cord(g,P,r,c='906035',tw=11.,bands=True):
 n=int(18.*tw);C=samples(P,n);f=unit(np.gradient(C,axis=0))
 side=unit(np.cross(f,-Y))
 if abs(f[0]@Y)>.912:side[0]=triad(f[0])[:,1]
 for i in range(1,n):side[i]=unit(side[i-1]-f[i]*(f[i]@side[i-1]))
 b=unit(np.cross(side,f))
 g.tube(C,r*.871,tone(c,.675),24,n=9)
 for j in range(3):
  th=2*pi*(j/3.+np.linspace(0.,tw,n))[:,None]
  v=np.sin(th)*side+np.cos(th)*b
  g.tube(C+r*.617*v,.536*r,tone(c,.889+.093*j),24,n=6)
  g.tube(C+r*1.14*v,.086*r,tone(c,1.349),23,n=4)
 if bands:
  for i in [int(.21*n),int(.378*n),int(.653*n),int(.79*n),int(.961*n)]:
   D=f[i];R=triad(D)[:,[1,2,0]]
   g.tube([C[i]-.892*r*D,C[i]+.892*r*D],r*1.243,'684232',24,n=18)
   for j in [-1,0,1]:g.ring(C[i]+D*.581*r*j,1.219*r,.127*r,'cc904f' if j else '996536',3,R,n=21,m=6)
def cowl(g,a):
 S=a.shoulder[2];O=Z*S
 # The large cloth loop drapes under its own weight toward the chest.
 ang=np.linspace(-pi,pi,175)[None,:];t=np.linspace(0.,1.,77)[:,None]
 weight=.5+.5*np.cos(ang);across=np.sin(ang)
 wf=.332+.344*t
 d=.122*weight**3.4+.038*weight**8
 crest=bell(t,.23,.224)
 radius=.151+.173*t-.031*t*t+.014*crest
 fleck=np.sin(15.36*ang-2.42*t+.52*np.cos(5*ang))
 w=.011*np.sin(22.*t+1.62*np.cos(3*ang)+.36*fleck)+.0057*fleck*np.sin(t*8.56)
 w+=.00428*np.sin(t*37+ang*18.47)
 x=(radius+.102*np.sin(t*pi*.604)+.991*w)*across
 y=.071-(.193+.171*t+.989*w)*np.cos(ang)-.116*weight**2.1*(1.-t)**.947
 z=.088+.036*crest-.198*t-.069*t**2-d-.041*np.sin(3*ang+.623)*weight-.093*(1.-weight)**2*t+.631*w
 z+=.064*bell(abs(across),.83,.47)*(1.-.989*t)
 # separate the collapse at the neck from the overhanging shoulder seam
 cloak=np.stack([x,y,z+S],2)
 v=np.cos(ang)
 T=np.broadcast_to(t,x.shape);A0=np.broadcast_to(ang,x.shape)
 ink=step(.46,.165,t)*.163+.83+.154*np.cos(21*t+np.sin(ang))+.074*fleck
 color=rgb('854634')*ink[...,None]
 color=paint(color,rgb('dec399'),step(.96,.994,T)*.876)
 color=paint(color,rgb('cbb08d'),step(.019,.011,T)*.984)
 color=paint(color,rgb('613c31'),step(.79,.88,T)*step(.97,.91,T))
 twill(g,cloak,color,(1.243,3.971),.421)
 for ix,w,c,k in [(0,.0067,'ba9364',24),(2,.0026,'543323',24),(6,.0024,'deba85',23),(58,.0018,'d5a46c',23),(71,.0022,'b08859',24),(75,.0043,'976333',24),(76,.0038,'c9a368',23)]:
  seam(g,cloak[ix],w,c,k)
 # bias-cut lower folds around shoulder
 for s in [-1,1]:
  U=V([[.036,.206,.037],[.153,.11,.11],[.219,-.023,.101],[.227,-.106,.081],[.193,-.172,.038],[.164,-.213,-.015],[.091,-.249,-.061],[.021,-.259,-.091]])
  U[:,0]*=s
  for j in range(3):
   v=np.linspace(0.,1.,len(U));P=U.copy()
   P[:,0]+=s*j*.0433*(1.-.25*v);P[:,2]-=j*.0496*v+.016*j
   P[:,1]-=.023*j
   xx=V([.041,.065,.069,.068,.067,.063,.056,.045])
   Q=sewn(g,a,P+O,xx,[s*217.,109.],[s*274.,243.],58.,curl=.43-.166*j,thick=.019,hem='725034',fold=.0053,col='edcf9b' if j==0 else 'c29177')
   # consistent fabric pass
   for k0 in range(len(g.v)-1,-1,-1):
    ar=g.v[k0]
    if int(ar[0,7])==46:
     ar[:,7]=47;ar[:,8:11]=rgb('aa8562' if j==0 else '8c5036' if j==1 else '683729')
     ar[:,12:15]=np.column_stack([np.repeat(np.linspace(0.,1.,len(Q)),Q.shape[1]),np.tile(np.linspace(0.,.31,Q.shape[1]),len(Q)),np.full(len(ar),.548)])
     break
   seam(g,Q[:,3],.00251,'b48d60' if j==0 else 'b56d48',23)
   seam(g,Q[:,32],.00191,'5d3426',23)
  b=O+V([[s*.107,.151,.066],[s*.235,-.006,.113],[s*.281,-.141,.036],[s*.273,-.219,-.046],[s*.234,-.257,-.122],[s*.18,-.291,-.233],[s*.186,-.262,-.353],[s*.161,-.24,-.455]])
  cord(g,b,.0163,'603729',9.86,True)
  # pale linen bands and raw selvedge fringes
  vt=np.linspace(0,1,68)[:,None];q=np.linspace(-1,1,37)[None,:]
  path=samples(b[2:],68)
  v1=.072*q
  Q=path[:,None,:]+X*s*(.019+v1)[:,:,None]-Y*(.0018*np.cos(q*9.-vt*3.65)+.0043*np.sin(14.*q+1.36*vt)-.006-v1*.35)[:,:,None]
  Q[:,:,2]+=.018*q+.008*np.sin(vt*13.+q*2.54)
  Q[:,:,2]-=step(.72,1.,vt)*(.062+.061*q)
  C=paint(rgb('b69d72'),rgb('6a4734'),(step(.83,.971,abs(q))+.571*bell(abs(q),.71,.046))+np.zeros_like(vt))
  twill(g,Q,C,(1.113,.225),.428)
  for ix in [1,6,32,35]:seam(g,Q[:,ix],.00199,'c29860' if ix<12 else 'a4754e',23)
  rng=np.random.default_rng(3307+s)
  for ix in range(35):
   a0=Q[-1,ix]
   L=rng.uniform(.012,.063)
   g.tube([a0,a0-Z*.01-Y*.004,a0-Z*.017+X*.006,a0-Z*L+X*rng.normal()*.005],[.0008,.0024,.0029,.00011],tone('af8c64',rng.uniform(.58,1.28)),23,n=4,q=7)
def bead(g,p,d,r,col):
 R=triad(d)[:,[1,2,0]]
 n=46;m=31
 theta=np.linspace(-1.286,1.286,m)[:,None];phi=2.*np.pi*np.arange(n)[None,:]/n
 x=np.cos(theta)*np.sin(phi)
 y=np.cos(theta)*np.cos(phi)
 z=np.sin(theta)+np.zeros_like(x)
 T=np.stack([x,y,z],2)
 T*=1.+(.0093*np.sin(6*phi+theta*3.5)+.0094*np.sin(5*theta+phi*2.)+.007*np.sin(12*phi)*np.cos(5*theta))[...,None]
 P=p+T*V([r,r,r*.931])@R.T
 g.grid(P,col,48,True,norm=unit(T@R.T),aux=T)
 for s in [-1,1]:
  cap=p+d*.869*r*s
  g.orb(cap,[r*.473,r*.473,r*.156],'744931',3,R,n=24,m=8)
  for j in range(3):
   g.ring(cap+d*(.099*j-.098)*r*s,r*(.482-.063*j),r*(.032 if j else .052),'c59452' if j!=1 else '613626',3,R,n=29,m=6)
  if r>.04:
   for j in range(9):
    xy=R@V(cos(j*pi*2/9),sin(j*pi*2/9),0)
    g.orb(cap+xy*.44*r-s*d*.086*r,[.0028,.0028,.0031],'d6b681',3,R,n=6,m=4)
def necklace(g,a):
 O=Z*a.shoulder[2]
 b=V([[0,-.378,-.211],[.116,-.361,-.192],[.199,-.331,-.124],[.234,-.29,-.02],[.229,-.201,.073],[.206,-.105,.129],[.146,.041,.126],[.0,.142,.129]])
 b[:,:]*=V([.922,.961,.934])
 knots=O+np.vstack([b[:0:-1]*V(-1,1,1),b])
 path=samples(knots,263)
 g.tube(path,.0143,'51301e',24,n=11)
 for i,p in enumerate(knots[1:-1],1):
  d=unit(knots[i+1]-knots[i-1])
  u=abs(i-7)
  col=['763126','742c1d','673023','712e20','68241a','6d301f','622c21'][u]
  r=[.047,.044,.046,.046,.041,.04,.038][u]
  bead(g,p,d,r,col)
  if i<13:
   p1=knots[i+1];dist=np.linalg.norm(p1-p)
   b0=(p+p1)*.5;R=triad(unit(p1-p))[:,[1,2,0]]
   w=.0178
   g.orb(b0,[w,w,w*.877],'3f2822',24,R,n=11,m=8)
   g.ring(b0,w,.00196,'cf984d',3,R,n=13,m=5)
 Q=knots[7]
 # a shallow bronze saddle and a chipped stone token
 g.tube([Q-Z*.038,Q-Z*.067+Y*.011,Q-Z*.094+Y*.031],[.01,.014,.012],'57301e',24,n=8)
 for j in range(3):
  g.ring(Q+V([0,.021+j*.009,-.063-j*.016]),[.012,.017],.00373,'bd8144',3,rx(1.76)@ry(.422*j),n=16,m=5)
 mid=Q+V([0,.054,-.129])
 lozenge(g,mid,.054,.033,'71624d',36)
 for j in [0,1]:
  G=mid+V([[0,0,.066],[.041,0,.009],[.029,0,-.018],[0,0,-.064],[-.029,0,-.018],[-.041,0,.009],[0,0,.066]])*(1.-.176*j)
  edge(g,G,'d39351',.00332)
def cloth(g,a):
 from panels import jacket
 g.bone('chest');start=len(g.v)
 jacket(g,a)
 for ar in g.v[start:]:
  if ar[0,7]==46:
   ar[:,7]=47;ar[:,8:11]=rgb('6e493b');ar[:,14]=.411
   ar[:,12:14]*=2.647
 cowl(g,a);necklace(g,a)

def biceps(g,a,s,sd):
 B,E,W=a.arms[sd]
 # muscular upper arm, deltoid, bicep, elbow, wrapping
 arm='arm.'+sd;lo='fore.'+sd;hand='hand.'+sd
 g.bone(arm)
 t=np.linspace(-.306,1.927,145)[:,None];v=np.linspace(0,2*pi,97,endpoint=False)[None,:]
 circle=np.stack([np.cos(v),np.sin(v),np.zeros_like(v)],2)
 levels=V([[-.306,.029],[-.249,.091],[-.082,.137],[.026,.151],[.153,.154],[.228,.148],[.345,.134],[.472,.127],[.576,.122],[.663,.127],[.756,.119],[.842,.106],[.942,.092],[1.,.094],[1.128,.096],[1.291,.102],[1.563,.092],[1.781,.077],[1.897,.054],[1.927,.019]])
 R=PchipInterpolator(*levels.T)(t)
 ds=np.sin(v);dx=np.cos(v)
 outer=step(.27,.97,s*dx)
 front=step(.63,-.83,ds)
 triceps=bell(t,.518,.284)*(1.-front)
 bic=bell(t,.605,.199)*front
 delta=.011*outer*bell(t,.104,.182)-.014*bell(t,.393-.113*s*dx-.087*ds,.047)*outer
 delta+=.027*bic+.016*triceps-.011*outer*bell(t,.646,.27)
 delta-=.013*bell(t,.969,.046)*front
 delta+=.017*bell(t,.927,.073)*(1.-front)
 delta+=.00192*bell(ds,.325+.146*np.sin(t*14.),.029)*bell(t,.528,.38)*outer
 axis=B+(E-B)*np.minimum(1.,t)+(W-E)*np.maximum(0,t-1.)
 shift=Y*(.026*bell(t,.954,.185)-.02*bell(t,.551,.281))-X*(s*.042*step(.062,-.288,t))
 P=(axis+shift)[:,None]+circle*(R+delta)[:,:,None]
 tone0=(.77+.157*front+.046*np.sin(15*v+t*4.)+.113*outer+.056*triceps+.096*bic)
 tan=bell(t,.076,.33)*.056+bell(t,1.,.076)*.092
 # broad muscle groups, small varicosities and old scars
 inner=np.sin(45*v+5*t+1.83*np.sin(t*23.+v*11.))*.33+np.sin(17*v-21*t)*.5+.15*np.cos(25*v-34*t)
 scar=bell(t,.213+.18*s*dx-.137*ds,.014)*step(.04,.76,front)*outer
 pigment=.036*inner+scar*.097+.053*bic-.091*bell(t,.36-.154*outer,.19)*front
 colour=rgb(a.skin)*(tone0-tan+pigment)[...,None]
 g.grid(P,colour,20)
 V0=g.v[-1];x,y,z=V0[:,:3].T
 shoulder=step(B[2]-.142,B[2]+.073,z)*step(.425,.189,s*x)
 elbow=step(E[2]+.113,E[2]-.087,z);wrist=step(W[2]+.077,W[2]+.004,z)
 g.weight([('chest',shoulder),(arm,(1.-shoulder)*(1.-elbow)),(lo,elbow*(1.-wrist)),(hand,wrist)])
 # weathered wrappings beyond the sleeveless mantle
 for nb,(frac,rad,ht,col) in enumerate([(.461,.133,.034,'674534'),(.526,.138,.049,'553629'),(.592,.14,.029,'71503b'),(.652,.139,.033,'573428'),(.747,.133,.042,'77452b')]):
  th=v
  tt=np.linspace(0,1,10)[:,None]
  dz=ht*(.5-tt)+.0112*np.cos(th+nb*.83)+.012*s*np.cos(th+2.31)
  tf=frac-dz/(B-E)[2]
  a0=(tf+.306)*144/(1.927+.306)
  i0=np.floor(a0).astype(int);j0=np.arange(v.size)[None,:]
  Q=P[i0,j0]+(a0-i0)[...,None]*(P[i0+1,j0]-P[i0,j0])
  Q+=circle*(.00561+.00317*(nb%2)+.00116*np.sin(6*th+nb)+.0021*np.sin(tt*pi))[:,:,None]
  k0=len(g.v)
  g.grid(Q,col,24)
  for k in [0,-1]:
   lineTrim(g,Q[k],'c68a4e' if nb in [1,3] else '8a6247',.00237,True)
  for ar in g.v[k0:]:
   z=ar[:,2]
   eb=step(E[2]+.113,E[2]-.087,z)
   g.weight([(arm,1.-eb),(lo,eb)],ar)
 # Hanging coarse linen tails on the loose wrap
 for j in range(4):
  control=B+V([[.144,-.019,-.208],[.166,-.023,-.252],[.148,-.036,-.306],[.141,-.003,-.357],[.147,.021,-.395]])*V(s,1.,1.)
  control+=Y*(.029*j-.043);control[:,2]+=j*.008
  q=samples(control,19);u=np.linspace(-1,1,10)
  P=q[:,None]+Y*(.017*u[None,:,None])+X*(.008*np.cos(u*1.79))[None,:,None]
  P[:,:,2]-=.012*(1.-abs(u))
  twill(g,P,'a18160' if j%2 else '735338',(.31,.089),.317)
  for h in (0,-1):seam(g,P[:,h],.00193,'9d784a',23)
def sleeve(g,a,s,sd):
 from hands import fingers
 B,E,W=a.arms[sd];lo='fore.'+sd;hand='hand.'+sd
 biceps(g,a,s,sd)
 g.bone(lo)
 anchor=V([.041,.139,.209,.228,.321,.573,.729,.828,.882,.937])
 r=V([.087,.107,.114,.113,.114,.104,.091,.093,.096,.088])
 path=E+(W-E)*anchor[:,None]
 Q=weave(g,path,r,'463129',24,n=45,q=42,folds=.0031,up=Y)
 for i in [4,6,9,32,34,38,41]:lineTrim(g,Q[i],'bd8b53' if i in (4,38) else '774930',.00519 if i%2==0 else .00274,True)
 for k in range(5):
  p=Q[np.arange(4,36),(k*9+np.round(np.linspace(0,10.,32)).astype(int))%45]
  g.tube(p,.0042,'9f6941',24,n=6)
 c=E+(W-E)*.839;d=unit(W-E);R=triad(d)[:,[1,2,0]]
 for j in range(16):
  th=j*pi/8.;r=V(cos(th),sin(th),0);T=V(-sin(th),cos(th),0)
  bead(g,c+R@r*.102,R@T,.0184,'85321f' if j%4 else '815a35')
 g.bone(hand);u=a.handscale
 g.orb(W+Z*.019*u,V(.036,.041,.052)*u,a.skin,20,n=31,m=18)
 for j in range(3):
  g.ring(W+Z*(.0137+.00714*j)*u,V(.034,.042)*u,.007*u,'69432e',24,n=33,m=7)
 fingers(g,a,s,sd)

HOOD=1<<23
def hood(g,a):
 g.group('S · 萨尔 / 仪式兜帽',HOOD,'S.')
 g.bone('head')
 st=len(g.v)
 # Cross-sections follow the forehead, temples, back-swept ears, and loose fabric at the nape.
 arc=np.linspace(-1.,1.,189)[None,:]
 t=np.linspace(0.,1.,79)[:,None]
 f=np.abs(arc);handed=np.sign(arc)
 tau=t+.017*np.cos(arc*9.+t*8.)*np.sin(t*pi)
 def spline(*q):
  seq=V(q);return PchipInterpolator(np.linspace(0.,1.,len(seq)),seq,axis=0)(f)
 c0=spline([0,-134,92],[45,-132,86],[81,-114,56],[97,-102,12],[108,-96,-36],[101,-103,-87],[92,-133,-126],[88,-161,-181],[74,-176,-201])
 c1=spline([0,-88,124],[49,-85,114],[91,-86,76],[115,-68,24],[132,-48,-28],[137,-41,-78],[125,-84,-114],[107,-116,-167],[76,-162,-209])
 c2=spline([0,-3,139],[73,-3,123],[115,-1,91],[146,-1,42],[154,4,-18],[149,1,-66],[147,-5,-110],[151,-22,-136],[138,-74,-174])
 c3=spline([0,102,102],[79,92,94],[132,76,63],[162,61,43],[166,59,-7],[158,62,-43],[158,62,-88],[163,43,-115],[168,46,-139])
 c4=spline([0,146,57],[53,142,48],[93,131,21],[114,122,-20],[126,116,-45],[131,116,-77],[141,113,-95],[151,109,-136],[162,118,-161])
 c5=spline([0,177,-37],[38,167,-54],[57,163,-62],[87,151,-75],[112,146,-85],[120,143,-117],[129,141,-134],[123,142,-161],[146,139,-189])
 c6=spline([0,168,-185],[24,168,-184],[46,166,-179],[63,168,-182],[77,171,-182],[101,164,-183],[109,164,-184],[125,156,-181],[148,134,-185])
 Q=CubicSpline([0.,.143,.341,.496,.653,.819,1.],np.concatenate([c0,c1,c2,c3,c4,c5,c6],axis=0),axis=0)(t[:,0])
 Q[:,:,0]*=handed;Q[:,:,1]-=8.*bell(t,.025,.04)
 Q[:,:,2]+=(4.42*np.sin(arc*8.11+.8)+2.4*np.sin(arc*17.324))*step(.5,.0,t)
 Q[:,:,2]+=bell(t,.213,.083)*3.87
 # gravity folds follow the width of the front band. Vary the tension near the clavicle.
 norm=unit(np.cross(np.gradient(Q,axis=1),np.gradient(Q,axis=0)))
 rel=np.sin(t*29.+1.93*np.sin(arc*4.+1.13*t)+.54*np.sin(3.142*arc))
 pleat=.76*np.cos(arc*24.+3.61*t)+.246*np.sin(51.*arc-4.176*t)
 c=2.74*rel+2.441*pleat+.99*np.sin(58.*t+9.7*arc)+step(.37,.94,f)*10.67*np.cos(32.831*t+3.84*arc)
 c+=3.26*bell(t,.039,.019)+1.453*np.sin(86.*t+1.61*np.sin(4*arc))*step(.314,.06,t)
 c+=step(.17,.57,f)*(3.1+8.1*step(.56,.883,f))
 Q+=c[:,:,None]*norm
 P=a.point(Q)
 v=np.broadcast_to(t,P.shape[:2]);ab=np.broadcast_to(arc,v.shape)
 color=paint(rgb('704632'),rgb('5c3729'),step(.528,.93,v))
 color=paint(color,rgb('bb9871'),step(.15,.11,v)*step(-.012,.016,v))
 color=paint(color,rgb('7f492c'),step(.125,.142,v)*step(.204,.178,v))
 color=paint(color,rgb('d9b481'),(bell(v,.059,.006)+bell(v,.088,.007))*.9)
 twill(g,P,color,(1.043,1.41),.674)
 for j in [0,1,4,6,9,11,14,16]:
  seam(g,P[j],.0038 if j in (0,11) else .00141,'563125' if j in (0,4,9,11,16) else 'dbb57f',24)
 for j in [2,8,13]:
  for k in range(2,len(P[0])-4,3):
   g.tube([P[j,k],P[j+1,k+1]+norm[j,k]*.00161,P[j,k+2]],.000762,'d0b27b' if j==13 else '633623',23,n=5)
 for sid in [0,-1]:
  g.tube(P[:,sid],.0054,'9b6c47',24,n=6)
 for ar in g.v[st:]:
  x,y,z=((ar[:,:3]-a.eyes)/a.mm).T
  h=step(-152.,-57.,z);l=step(-162.,-113.,z)
  w=h*.974+.026*l
  g.weight([('head',w),('neck',l-w),('chest',1.-l)],ar)

