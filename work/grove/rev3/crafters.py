from regalia import *
from vestments import drop,feather,star,ribbon
from drape import weave,lineTrim,lathe
from scipy.ndimage import map_coordinates,gaussian_filter
from PIL import Image
# Actors all have anatomically sculpted garment envelopes with a separate layer for dangling elements.
# Source layouts are square-cropped in UV coordinates, garment centre line x=0, neck y=0.
idx={'Y':0,'A':1,'K':2,'N':3,'S':4}
@lru_cache(None)
def ref2(k):
 i=idx[k]
 tex=np.asarray(Image.open('geo/'+('robes' if i<3 else 'robes2')+'.png').convert('RGB'),float)/255.
 return tex,tex.shape[0]/724.,tex.shape[1]/tex.shape[0]
def uv2(k,X,Y):
 tex,v,cols=ref2(k)
 i=idx[k];x0=(i%3)+.5
 if k=='Y':x0+=.011
 return np.stack(np.broadcast_arrays((x0+X/724.)/cols,Y/724.),-1)
def ripples(k,uv):
 tex,_,_=ref2(k);f=tex.mean(2)
 val=map_coordinates(f,[tex.shape[0]*uv[...,1],tex.shape[1]*uv[...,0]],order=1,mode='nearest')
 mod=(val-gaussian_filter(val,4))*step(.05,.6,val)*.006+(val-.23)*.00168
 return mod
def wrap(g,k,Q,X,Y,mask=1.,col='ffffff',surf=None,loop=False,noflip=True,kind=None):
 uv=uv2(k,X,Y)
 if surf is not None:Q=Q+surf*ripples(k,uv)[:,:,None]
 aux=np.concatenate([uv,np.broadcast_to(mask,uv.shape[:2])[...,None]],2)
 g.grid(Q,col,kind or (45 if idx[k]<3 else 46),loop,aux=aux,flip=not noflip)
 return Q
def at_ring(ang,r,d,h,dy=0):
 x=r*np.sin(ang);y=dy-d*np.cos(ang)
 return np.stack(np.broadcast_arrays(x,y,h),axis=2)
def tapered(t,levels):
 return PchipInterpolator(levels[:,0],levels[:,1:],axis=0)(t)
def profile(a,T,levels,bias=0.):
 # normalized Z, radius, depth, front-back drift
 P=tapered(T,levels)
 return np.stack([a.H+P[...,0]*.001*a.scale,P[...,1]*.001,P[...,2]*.001,P[...,3]*.001],-1)
def getlvl(k):
 if k=='Y':
  return V([[0,-83,45,46,7],[16,-119,51,53,5],[38,-161,54,56,5],[64,-187,65,62,3],[82,-201,104,74,2],[103,-218,154,91,1],[137,-249,186,111,-5],[218,-303,182,131,-9],[288,-356,172,147,-13],[331,-397,164,152,-13],[382,-432,147,142,-13],[468,-490,137,132,-9],[535,-552,125,119,-5],[604,-630,124,121,-3],[723,-705,145,127,-8]])
 if k=='A':
  return V([[0,-129,75,80,8],[47,-169,76,83,3],[80,-197,98,88,2],[110,-214,173,108,-5],[153,-242,197,113,-4],[204,-302,184,132,-12],[266,-353,176,154,-13],[305,-395,173,161,-16],[351,-431,157,149,-13],[415,-470,148,132,-8],[517,-556,134,121,-9],[605,-621,139,124,-8],[723,-704,156,136,-9]])
 return V([[0,-128,75,77,8],[78,-174,82,85,7],[101,-185,133,97,2],[146,-223,201,121,2],[205,-285,205,139,-6],[276,-357,209,156,-17],[346,-411,201,153,-11],[470,-533,179,135,-12],[583,-621,159,124,-9],[723,-709,174,139,-3]])
def flesh(g,a):
 # fully rounded throat, tendons and clavicle, continuous into the bodice
 k=a.k;T=np.linspace(47.,497.,76);L=profile(a,T,getlvl(k))
 ang=np.linspace(-pi,pi,128,endpoint=False)[None,:];t=T[:,None]
 z,w,d,dy=[k[:,None] for k in L.T]
 Q=at_ring(ang,w,d,z,dy)
 Q[:,:,:2]*=(.822+.178*step(47.,69.,t))[:,:,None]
 x=Q[:,:,0];r=abs(x);face=step(1.49,.91,abs(ang))
 tendon=bell(r,.018+.000404*(111.-t),.0091)*bell(t,60,46)*face
 dip=bell(x,0,.016)*bell(t,101,22)*face
 h=.0056*tendon+.008*bell(t,103.-r*126.+6.*np.cos(r*36.),9.6)*face-.00384*dip-.0031*bell(t,139.-r*108.,16)*face
 Q[:,:,1]-=h
 tone0=(.722+.178*step(38.,114.,t)+.027*face-.131*dip+.063*tendon-.061*bell(t,134,23))
 Q[:,:,1]+=face*.009*step(192,276,t)
 g.grid(Q,tone0[...,None]*rgb(a.skin),20,flip=True)
 d=g.v[-1];z=d[:,2];f=step(a.H-.217*a.scale,a.H-.132*a.scale,z)
 hf=step(a.H-.148*a.scale,a.H-.089*a.scale,z)
 g.weight({'chest':1-f,'neck':f*(1.-hf),'head':hf*f},d)
 return Q
def queen(g,a):
 rng=np.random.default_rng(19241);k=a.k;u=a.scale
 O=Z*a.shoulder[2]
 F=flesh(g,a)
 g.bone('chest')
 # Overlapping violet-black underlayer. Small V opening above the heart.
 R=profile(a,np.linspace(92,468,34),getlvl(k))
 z,r,d,dy=[x[:,None] for x in R.T]
 th=np.linspace(-1.668,1.668,59)[None,:]
 U=at_ring(th,.926*r,.974*d,z,dy);U[:,:,1]+=.044*step(a.H-.336,a.H-.26,z)*np.cos(th)
 U[:,:,1]-=.026*step(a.H-.321,a.H-.395,z)*np.cos(th)
 U[:,:,2]-=.084*step(a.H-.436,a.H-.24,z)*np.maximum(0,np.cos(th))
 g.grid(U,'211c2d',23,False,flip=True)
 # shaped cloak with cut neckline
 t=np.linspace(0.,1.,153)[:,None];v=np.linspace(-1,1,159)[None,:]
 hem=V([0,.241,.554,.743,1.])
 depth=PchipInterpolator(hem,[316,184,114,106,100])(abs(v))
 row=depth+(721.-depth)*t
 L=profile(a,row,getlvl(k))
 z,r,d,dy=np.moveaxis(L,-1,0)
 ang=v*2.27
 off=.009+.0069*step(369,139,row)
 ang=ang+.016*np.sin(row*.038+v*.53)*step(.0,.35,abs(v))
 Q=at_ring(ang,r+off,d+off,z,dy)
 w=np.interp(row,[0,191,382,724],[233.,201.,173.,192.])
 x=w*np.sin(v*1.711)
 edge=step(.996,.602,abs(v))
 Q=wrap(g,k,Q,x,382.+(row-depth)/(721-depth)*(716-382)-196*abs(v)*(1.-t),mask=edge*.933, col='dbe6e2',surf=unit(Q-V([0,0,1.37])),noflip=False)
 lineTrim(g,Q[0],a.gold,.00151)
 # double rows of fine fragile chains draped over the exposed neck
 # Fit draped jewellery just outside the collarbones and sternum
 from scipy.interpolate import LinearNDInterpolator
 F=F[:,36:92].reshape(-1,3)
 surface=LinearNDInterpolator(F[:,[0,2]],F[:,1],fill_value=-.077)
 bridges={}
 for l,h in enumerate([-.004,-.044,-.09,-.137]):
  pcent=V([0,-.108-.021*l,h])+O
  for s,sf in sidePairs():
   P=V([[.097,.023,.046],[.096,-.038,.031],[.079,-.075,.016],[.056,-.091,-.003],[.025,-.104,-.011],[.0,-.108,-.004]])
   P[:,2]+=[0.,-.004*l,-.009*l,-.022*l,-.026*l,-.028*l]
   P[:,1]-=V([.0,.0,.009,.017,.021,.021])*l
   P*=V([s,1,1])
   P=samples(P+O,29)
   P[:,2]+=.022
   srf=surface(P[:,[0,2]])
   wt=step(0.,8.,np.arange(len(P)))
   P[:,1]=P[:,1]*(1.-wt)+wt*(srf-.006-.003*l)
   g.tube(P,.000937 if l==3 else .000753,'cbac72',3,n=5)
   if l>0:
    for j in (10,17,23,28):
     if j==28 and s<0:continue
     l0=bridges[(s,l-1)][j];l1=P[j]
     v=chain(g,l0,l1,.000524,'be955d',.0015,n=7)
     lozenge(g,l0*.48+l1*.52-V([0,.002,0]),.00431,.0021,a.gold,3)
   bridges[s,l]=P.copy()
   for j in range(3,28,2):
    c=P[j]
    g.orb(c,V([.00099]*3),a.cream,3,n=6,m=5)
    if l>1 and j%8==3:
     chain(g,c,c-Z*.011,.00043,a.gold,.0,n=3)
     lozenge(g,c-Z*.016,.007,.0026,a.gold,3,ry(s*.22))
  lozenge(g,P[-1],.008,.0046,'debc81',3)
  lozenge(g,P[-1]-Y*.002,.005,.0022,'f2e4c2',3)
 # Magnified folded collar seam draws the eye into the jewel
 for s in [-1,1]:
  P=V([[.136,-.038,.034],[.106,-.101,-.012],[.085,-.154,-.073],[.052,-.175,-.131],[0,-.185,-.209]])*[s,1,1]+O
  r=ribbon(g,P,[.014,.023,.029,.023,.012],'745b45',43,axis=V([[s,-.3,1],[s,-1,.53],[s*.8,-1,.22],[.3*s,-1,.36],[0,-1,0]]),folds=.00123,relief=.0021,density=8.,gold='9e7f52',hem=.001)
  for j in range(7,40,4):
   cen=r[j,11]+V([0,-.002,0]);D=unit(r[min(j+2,39),11]-r[j,11])
   g.plate(cen,-D*.024,-Y,.0056,.00189,'ad8549',3)
 drop(g,O+V([0,-.19,-.209]),.031,a.gold,a.cream,'276549')
def barb(g,a,base,tip,width,rng,up=-Y,curl=.33):
 d=unit(tip-base);U=unit(np.cross(d,up));N=unit(np.cross(U,d))
 t=np.linspace(0,1,14)[:,None,None];v=V([-1.,-.87,-.56,-.09,0,.08,.47,.86,1])[None,:,None]
 w=width*(.083+np.sin(t*pi*.997)**.571)*(1.-t**4.6)
 plane=base+(tip-base)*t+U*np.sin(t*3.1)*width*curl
 curve=(.34-.091*t)*np.sin(t*pi)*width+np.sin(t*pi*1.1)*.013
 Q=plane+v*w*U+N*(.18*w*(1.-np.abs(v)**.7)+curve+np.sin(t*7.)*.16*width*v)
 Q+=d*w*np.abs(v)**1.41*.27+N*np.sin(t*9.611+2.41*curl)*w*.124
 col=rgb(rng.choice(['1f3436','232c3d','24423f','2d3133','21362b','1f3741']))
 lum=V([.67,.831,.94,1.08,1.18,1.062,.92,.87,.74])[None,:,None]
 C=col*(.779+.184*t+.352*np.sin(t*pi*.81))*lum
 C+=rgb(rng.choice(['289488','1c7688','7f548e','89644f','94994b','46846a']))*(t**2.4*lum*.661)
 C=paint(C,rgb('94704e'),step(.893,1.,t[...,0])*.58)
 aux=np.stack(np.broadcast_arrays(t[...,0],v[...,0],t[...,0]*0+rng.uniform(0.,1.155)),-1)
 g.grid(Q,C,34,False,aux=aux)
 Q1=Q[:,4]+N*.00043
 g.tube(Q1,np.linspace(.00086,.000119,len(Q1)),rng.choice(['855c32','715839','586350','959473']),3,n=4)
 return Q1
def plumearm(g,a,s,B,sd):
 rng=np.random.default_rng(526+s)
 p=B+V([-.026*s,.007,-.031])
 g.orb(p,V([.089,.094,.093]),'152226',23,ry(s*.331),n=32,m=20)
 for l in range(5):
  for j in range(22):
   θ=(j/21-.5)*3.761-.231
   n=V(s*cos(θ),sin(θ),.06)
   start=p+n*(.065-.004*l)+Z*(-.034+.028*l)
   end=start+n*(.067+l*.013)+V([s*.036,-.004,-.221+.0276*l])+rng.uniform(-.014,.014,(3,))
   barb(g,a,start,end,rng.uniform(.011,.019),rng,.84*n+Z*.59,curl=sin(j+l))
def plumechest(g,a):
 rng=np.random.default_rng(3843)
 O=a.shoulder[2]*Z
 for s in [-1,1]:
  for layer in range(4):
   for j in range(18):
    t=(j+.6)/18.
    x=.226-.127*t-.017*layer
    y=-.012-np.sin(t*pi*.571)*.151-.009*layer
    z=.032-.171*t*t+.012*layer
    x+=rng.uniform(-.006,.006);z+=rng.uniform(-.009,.007)
    length=rng.uniform(.131,.219)
    b=O+V([s*x,y,z]);end=b+V([s*(.032+.084*(1.-t)),.004-.067*t,-length+.071*layer/4])
    row=barb(g,a,b,end,rng.uniform(.01,.021),rng,unit([s*.34,-1.,.14]),curl=.73*sin(j))
  for j in range(17):
   t=(j+.25)/17.
   b=O+V([s*(.154-.071*t),-.132-.102*t,.011-.175*t+.016*sin(t*15)]) 
   end=b+V([s*(.035+.057*(1.-t)),.016-.024*t,-.136-.034*sin(j)])
   barb(g,a,b,end,.0146,rng,unit([s*.28,-1.,.13]),curl=.658)
  # jewelry at the shoulder seams
  P=V([[.067,-.041,.053],[.096,-.065,.038],[.134,-.092,.012],[.186,-.112,.003],[.224,-.097,.013]])*[s,1,1]+O
  for l in [0,1]:
   q=P.copy();q[:,2]-=np.sin(np.linspace(0,pi,5))*.033*l
   q[:,1]-=.024*l
   for i in range(4):
    ch=chain(g,q[i],q[i+1],.00073,a.gold,.008+.00321*i)
    p=ch[len(ch)//2]
    lozenge(g,p-Z*.01,.011,.0038,a.gold,3,ry(s*.116))
def attire(g,a,B):
 if a.k=='Y':queen(g,a);plumechest(g,a)
 else:
  from panels import sew
  sew(g,a)
def caps(g,a,s,sd):
 if a.k=='Y':plumearm(g,a,s,a.arms[sd][0],sd)
 else:
  from panels import shoulder
  shoulder(g,a,s,sd)
