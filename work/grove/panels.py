from crafters import *
# The cut pattern is a curved surface from throat to belt. All ornament follows the same coordinates in mm.
@lru_cache(None)
def pattern(k):
 # t (paint reference), relative height of seam, width at armpit, outside depth, y centre, half front panel on atlas
 return PchipInterpolator(*[(lambda x:x[:,0])(V(x)) if i==0 else V(x)[:,1:] for i in range(2) for x in [{
 'A':[[0,-122,76,77,6,112],[42,-160,74,80,2,117],[89,-184,99,96,1,141],[115,-201,158,111,-4,177],[137,-213,183,122,-7,192],[188,-261,208,132,-9,211],[241,-308,202,153,-11,218],[288,-350,194,168,-16,216],[336,-398,183,177,-16,208],[393,-446,169,158,-16,190],[461,-506,162,145,-13,172],[562,-576,155,137,-8,168],[648,-639,159,138,-7,171],[725,-708,168,157,-3,181]],
 'N':[[0,-126,79,83,6,87],[68,-161,105,97,5,106],[115,-189,185,134,4,193],[154,-213,234,158,-13,237],[222,-272,248,183,-11,259],[287,-324,241,184,-13,263],[370,-392,221,171,-17,246],[463,-474,206,166,-13,212],[545,-554,179,158,-9,184],[626,-623,176,149,-8,182],[725,-702,185,162,-7,196]],
 'K':[[0,-114,89,78,6,97],[53,-145,82,83,6,94],[94,-166,93,95,3,119],[110,-181,133,103,6,161],[159,-210,193,135,-2,196],[207,-246,211,146,-4,219],[298,-323,223,169,-8,224],[396,-398,217,167,-12,217],[489,-472,206,157,-16,197],[596,-566,189,142,-11,182],[650,-621,184,146,-8,180],[724,-702,186,154,-5,184]],
 'S':[[0,-123,132,130,5,86],[58,-154,157,136,6,118],[106,-172,219,177,2,177],[148,-186,297,214,8,241],[182,-217,326,244,-6,269],[273,-311,332,262,-18,265],[359,-387,317,247,-17,253],[436,-447,286,238,-15,237],[550,-535,277,232,-11,231],[621,-601,271,227,-9,223],[726,-707,292,231,-7,244]]
 }[k]]],axis=0)
def on(a,x,y,extra=0.):
 k=a.k
 x,y=np.broadcast_arrays(x,y)
 p=pattern(k)(np.clip(y,0,725.))
 z,r,d,dy,w=np.moveaxis(p,-1,0)
 h=a.H+.001*a.scale*z
 theta=np.clip(x/w,-2.,2.)*1.247
 radial=np.stack([np.sin(theta),-np.cos(theta),np.zeros_like(h)],-1)
 if k=='N':h+=.008+.023*bell(y,184,112)
 if k=='A':
  h-=.0062*np.sin(.022*y)*np.cos(theta*3.1)
  dip=bell(y,327,81)*(.0115*bell(abs(x),66.,49)-.011*bell(x,0,30.))
  dip+=bell(y,245-abs(x)*.45,26)*.008
  h+=np.sin(theta)**2*.0054*bell(y,272,113)
 elif k=='N':
  # cowl falls in oblique pleats
  f=y-x*.383-.00227*(x-44.)**2
  h+=.021*step(91,201,y)*step(481.,211.,y)*np.sin(theta)*.84
  dip=(.0092*np.cos(f*.103)+.0034*np.sin(y*.153+x*.017))*step(604,388,y)*step(57,124,y)
  dip+=.0026*np.sin(x*.117+.018*y)
 elif k=='K':
  dip=.004*np.sin(x*.144+.017*y)+.0021*np.sin(y*.098+.061*x)+.0082*bell(y,.99*x+326.,27)
 else:
  dip=.0098*np.sin(y*.091+np.sqrt(x**2+36.)*.071)+.0041*np.cos(x*.193-y*.032)
 h+=.0023*np.sin(x*.061+y*.016)
 return np.stack([.001*r*np.sin(theta),.001*(dy-d*np.cos(theta)),h],-1)+radial*(dip+extra)[...,None]
def jacket(g,a):
 k=a.k;g.bone('chest')
 # Upright shirt, with shaped V down from the clavicle or satin gorget.
 v=np.linspace(-1.,1.,209)[None,:];t=np.linspace(0.,1.,207)[:,None]
 first={'A':11.,'K':9.,'N':17.,'S':24.}[k]
 start=first+{'A':67,'N':124,'S':116,'K':129}[k]*np.exp(-((abs(v)/.316)**2.19))
 if k=='K':start+=42.*np.abs(v)
 row=start+(721.-start)*t
 rad=pattern(k)(row)[:,:,-1]
 x=v*rad*1.526
 Q=on(a,x,row)
 # Bias off-shoulder toward the back at the sleeve seam
 blend=step(.816,.618,abs(v))
 xx=x.copy()
 if k=='K':xx+=81*step(-86,-165,x)*step(338,289,row)
 mat=wrap(g,k,Q,xx,row,blend*.981,col='fff9f1' if k=='N' else 'f6f6fd',surf=unit(Q-V([0,0,a.H-.416])),noflip=False)
 P=mat[0];q=mat[1]
 lineTrim(g,P,'b2854e' if k in 'AN' else '544439' if k=='S' else '6e6155',.00123*a.scale)
 if k!='S':
  lineTrim(g,q,a.gold,.00064)
 return mat

def line(g,a,points,col,w=.00123,off=.0028,kind=3,n=7,q=60,pepper=False):
 xx=samples(points,q)
 p=on(a,xx[:,0],xx[:,1],off)
 g.tube(p,w,col,kind,n=n)
 if pepper:
  for i in range(0,len(p)-1,3):g.orb(p[i],V([1.,1.,1.])*w*1.29,a.cream,3,n=6,m=4)
 return p
def edge(g,Q,col,rad=.002,kind=3,scallop=None):
 g.tube(Q,rad,col,kind,n=6)
 if scallop:
  for j in range(2,len(Q)-1,scallop):
   q=Q[j];d=Q[j+1]-Q[j-1]
   d=unit(d);g.tube([q-.00136*d,q+.00136*d],rad*1.39,col,kind,n=6)
def piece(g,a,points,w,d=.006,q=80,n=21,knot=.002,trim=None,nat=.0,vshift=.0,rng=None,c='ffffff',roll=0.):
 # Sew on a strip of cloth sampled in register with the coat, raise the crown of each fold.
 pp=samples(points,q);unit2=unit(np.gradient(pp,axis=0))
 norm=np.stack([-unit2[:,1],unit2[:,0]],axis=-1)
 if np.ndim(w)>0:w=samples(w,q,'pchip')
 else:w=np.broadcast_to(w,len(pp))
 t=np.linspace(0,1,q)[:,None]
 v=np.linspace(-1,1,n)[None,:]
 R=pp[:,None,:]+norm[:,None,:]*(w[:,None]*v)[...,None]
 x=R[:,:,0];y=R[:,:,1]
 val=knot+(.856+.144*np.sin(11.*t+1.18*v))*d*np.maximum(0,1.-v**2)**.57
 val+=.81*roll*d*v
 val+=nat*(.0036*np.sin(6.4*v+t*5.21)+.0024*np.sin(.143*y+.036*x))
 Q=on(a,x,y,val)
 xt=x.copy()
 if a.k=='K':xt+=26.*step(-50,-119,x)*step(314.,279.,y)
 Q=wrap(g,a.k,Q,xt,y+vshift,.967,c,surf=unit(Q-V(0,0,a.H-.321)),noflip=True)
 if trim is not None:
  for h in [0,-1]:edge(g,Q[:,h],trim,.00094 if a.k!='S' else .00161,24 if a.k in 'NS' else 3,scallop=6 if a.k=='A' else None)
 return Q
def shoulder(g,a,s,side):
 k=a.k;B=a.arms[side][0];t=np.linspace(0,1,84)[:,None];u=a.scale
 # Cupped shoulder pieces sweep from the base of the standing collar to a flared tip
 if k=='A':
  levels=V([[0,.107,.028,.041,.014,106,76],[.12,.156,.055,.098,.021,149,96],[.35,.201,.035,.131,.022,195,128],[.61,.24,-.012,.141,.012,239,177],[.87,.273,-.088,.129,.003,287,253],[1,.296,-.154,.127,-.012,313,338]])
 elif k=='N':
  levels=V([[0,.081,.061,.084,.031,82,68],[.25,.164,.069,.144,.018,146,106],[.53,.225,.018,.172,.013,209,144],[.77,.262,-.081,.158,.011,267,218],[1,.315,-.286,.143,.003,328,396]])
 elif k=='K':
  levels=V([[0,.071,.044,.065,.036,90,81],[.17,.127,.05,.12,.018,153,122],[.5,.232,.012,.161,.012,234,157],[.7,.286,-.026,.146,.003,283,206],[1,.339,-.136,.16,.013,332,256]])
 else:
  levels=V([[0,.148,.041,.119,.032,117,84],[.13,.223,.084,.18,.031,156,59],[.42,.309,.035,.25,.018,217,124],[.71,.392,-.043,.242,.018,278,189],[1,.45,-.268,.191,.016,330,372]])
 x,z,r,dd,x0,y0=np.moveaxis(tapered(t,levels),-1,0)
 va=np.linspace(-1,1,119)[None,:];th=va*2.083
 drape=1. if k in 'NS' else .49 if k=='K' else .075
 f1=np.abs(np.sin(th))
 dy=np.sin(th)
 fl=(.0087*np.sin(th*8.7+1.87*t)+.00352*np.sin(th*14.+2.833*t))*drape*t
 depth=r+fl
 Q=np.stack([s*(x+(.08+.83*t**2)*r*(np.cos(th)-1.)*.24-.021*f1**3),dd+dy*depth,z-(1.-np.cos(th))*depth*(.761+.136*t)],-1)+Z*B[2]
 uvx=s*(x0+dy*(41.+18.*t))
 uvy=y0+(1.-np.cos(th))*136.+dy*14.
 if k=='K':
  Q[:,:,2]+=.066*t**2*(1.-np.abs(np.cos(th)))+.041*t**1.31
  uvy=uvy-13.
  uvx=s*(x0+dy*(29.+66.*t))
 if k=='N':uvx=s*(x0+dy*(61.-23.*t))
 if k=='A':uvy+=16.8*(1.-np.cos(th))
 uvy=np.clip(uvy,7,718)
 uvx=np.clip(uvx,-358,358)
 # neutralize through the back seam of the stole
 mask=step(.98,.571,va)*step(356,332,abs(uvx))*step(337,306,abs(uvx)-.301*uvy)
 if k=='K':uvx=s*np.maximum(211.,abs(uvx))
 uvy=uvy+.951*np.maximum(0.,abs(uvx[0:1])*(.52 if k!='K' else .617)+23.-uvy[0:1])*(1.-t)
 Q=wrap(g,k,Q,uvx,uvy,mask*.965,'edeae4',unit(Q-(B+V([0,0,-.097]))),noflip=s<0)
 pauldron(g,a,s,B)
 if k in 'AK':
  for j in ([2,6,32,37,61,64,82] if k=='A' else [3,79,82]):
   edge(g,Q[j],a.gold if k=='A' else '675747',.00173 if j!=82 else .00256,3,7)
  for j in [3,31,-5]:
   edge(g,Q[:,j],a.gold,.00166)
 if k=='A':
  # ridge of thin chased ridges above overlapping lames
  for i in [30,55,79]:
   P=Q[i];normal=unit(P-B+Z*.099)
   for j in range(11,108,4):
    p=P[j];n=normal[j]
    d=P[j+2]-P[j-2]
    g.plate(p-d*.36+n*.0016,d*.774,n,.00382,.00314,'c69550',3)
    g.orb(p+n*.00671,V([.00175]*3),'e4c88a',3,n=6,m=5)
  root=Q[28,24]
  for j in range(5):g.plate(root,Y*(-.035-.005*j)+Z*(.012-.0185*j)+X*(s*.029),-Y,.0101,.0056,'b8884a',3)
  g.orb(root-Y*.013,[.013,.004,.016],'7d2a2b',28,n=12,m=8)
 elif k=='K':
  for s1 in [22,37]:
   center=Q[51,s1]
   g.orb(center+Z*.002,[.0024]*3,'a89471',3,n=8,m=5)
   for sn in [-1,1]:
    P=Q[np.arange(5,82),np.clip(np.round(np.arange(77)*sn*.387+s1).astype(int),1,116)]
    edge(g,P,'b69356',.000411)
  # embroidered stellar meridians
  for i in range(3):
   th=np.linspace(0,6.284,77);r0=9.+i*6.
   from scipy.ndimage import map_coordinates as mapc
   P=np.stack([mapc(v,[54.+np.cos(th)*r0,29.+np.sin(th)*r0*.657],order=1) for v in np.moveaxis(Q,-1,0)],-1)
   edge(g,P,'bd9255',.000831)
 elif k in 'NS':
  rng=np.random.default_rng(457+s)
  for ix in ([27,54,82] if k=='N' else [57,72,82]):
   P=Q[ix];n=unit(P-B+Z*.066)
   kind='78533e' if k=='N' else '76472d' if ix==57 else '91816a'
   edge(g,P,kind,.00363,23)
   for j in range(10,92):
    d=P[j]+n[j]*.0031
    pp=V([d,d+n[j]*.003-Z*.009,d-Z*rng.uniform(.014,.033)*u+X*rng.uniform(.0,.016)*s])
    g.tube(pp,[.00176,.00133,.00028],tone(kind,rng.uniform(.77,1.31)),23,n=4)
   if k=='S' and ix==57:
    for j in [0,1,2]:edge(g,Q[ix-j*2],['be9c77','492e1f','a7855c'][j],.00186,23)
 # Side coverage where the torso and arm separate
 if k in 'S':
  t=np.linspace(0.,1.,59)[:,None];v=np.linspace(-1.,1.,62)[None,:]
  l=.819 if k=='N' else .77 if k=='K' else .983
  x=t**.73*.044+r[-1]*.193
  x=x+.012*np.sin(v*19.-3.2*t)+.0092*np.cos(2.14*t+v*27.)+.012*np.cos(t*14.+4.*v)
  radius=.111 if k=='N' else .106 if k=='K' else .174
  th=v*2.384
  Q=V(B)+np.stack([s*(x+radius*np.cos(th)*(.671+.341*t)),np.sin(th)*(radius+.035*t),np.broadcast_to(-(.058+.337*t)*l*u+s*0.01*v,t.shape[:1]+v.shape[1:])],-1)
  wrap(g,k,Q,s*(283.+v*53.),319.+t*398.,.836,'e1dfd8',unit(Q-B),noflip=s<0)

def clockwork(g,a):
 x=124.;y=347.;Q=on(a,x,y,.0347)+V([-.009,-.079,.082]);begin=len(g.v)
 R=rz(.287)@rx(1.485)@rz(.099)
 def at(x,y,z):return Q+R@V([x,y,z])
 side,up,F=R.T
 # the dial is a slightly convex enamel disc, the ring in front casts a second shadow
 for r,d,c in [(.086,.0,'774a21'),(.081,.004,'36231e')]:
  g.orb(Q+d*F,V([r,r,.009]),c,24,R,n=64,m=12)
 r=np.linspace(.0001,.0848,61)[:,None];th=np.linspace(0,2*pi,140,endpoint=False)[None,:]
 x1=r*np.cos(th);y1=r*np.sin(th)
 pts=Q+np.stack([x1,y1,.0136+(.085-r)*.097+th*.0],-1)@R.T
 wrap(g,a.k,pts,178.+x1*1065.,291.-y1*1065.,.971,'ffeace',F,loop=True)
 for i,r in enumerate([.013,.027,.038,.057,.064,.076,.083,.086,.0884]):
  g.ring(Q+F*(.018 if r>.041 else .0225),r,.00171 if i in (3,5,6) else .00077, a.gold if i not in (3,6) else 'ecd4a8',3,R,n=89,m=6)
 for j in range(96):
  t=j*pi/48
  v=side*cos(t)+up*sin(t)
  P=Q+F*.0192+v*.064
  g.tube([P,P-v*(.0152 if j%8==0 else .0071 if j%4==0 else .0031)],.000521,'d1ac68',3,n=5)
  if j%4==0:
   z=Q+v*.081+F*.021
   g.orb(z,[.00181]*3,'c49c60',3,n=8,m=5)
  if j%12==0:
   q=Q+F*.024+v*.073
   for i in range(3):
    l=R@V([-sin(t),cos(t),0])*.0021*(i-1)
    g.tube([q+l-v*.00413,q-l*.66+v*.003],.000641,'f4e1a6',3,n=5)
   g.orb(q-F*.0042,[.0041]*3,'463124',3,n=8,m=5)
 for j,t in enumerate([.371,1.246,2.318]):
  r=R@rz(t)
  g.ring(Q+F*.024,.047+.011*j,.00124 if j else .0026,'c49752',3,r@rx(.205+.135*j),n=63,m=7)
  D=r[:,0];N=r[:,1];q=Q+F*(.029+.0032*j)
  P=q+.0731*D
  g.tube([P,q-.079*D],.00267,a.gold,3,n=7)
  for j1 in [-1,1]:
   g.tube([P+j1*N*.0031,q+j1*N*.0031-D*.071],.000976,a.cream,3,n=6)
  g.plate(q+.063*D,D*.022,F,.0073,.0033,'d1a566',3)
  g.ring(P,.0064,.002,a.gold,3,R,n=12,m=5)
 g.orb(Q+F*.039,[.011,.011,.007],'ba8049',3,R,n=18,m=9)
 g.ring(Q+F*.0416,.0112,.00146,'ecc890',3,R,n=24,m=5)
 g.orb(Q+F*.046,[.0044,.0044,.003],'683421',28,R,n=9,m=6)
 # suspension lugs
 for angle in [1.071,1.976,-2.06,-1.012]:
  d=R@V([cos(angle),sin(angle),0])
  P=Q+.081*d+F*.017
  g.ring(P,.00884,.0021,a.gold,3,R,n=23,m=6)
  for j in range(4):
   J=R@(rz(angle)@rx(j*.94))
   g.ring(P+d*.011*(1+j),[.009,.006],.0017,a.gold,3,J,n=18,m=5)
 for v in g.v[begin:]:v[:,:3]=Q+(v[:,:3]-Q)*.789
 for i in [-1,1]:
  c=at(.026*i,.068,.007)
  P=on(a,166+22*i,119,.026)
  edge(g,samples([c,c+Z*.011,(c+P)*.5-Z*.009,P],26),'6a4537',.0082,24)
  g.ring(c,.0087,.0021,'c29048',3,R,n=16,m=5)
 L=chain(g,at(-.042,-.042,.015),on(a,-14,601,.034),.0026,a.gold,.081,n=36)
 for i,p in enumerate(L[3:34:2]):g.ring(p,.0074,.00167,'915c34',3,R@ry(i*.7),n=14,m=5)
def elder(g,a):
 for s in [-1,1]:
  P=V([[66.,25.],[65,55],[37,96],[4,129]])*V([s,1])
  piece(g,a,P,[8,12,14,2],.0124,knot=.0007,trim='b48957')
  for j in (-1,1):
   P=V([[241,106],[219,175],[206,295],[215,421],[224,563]])*[s,1]+V([j*11,0])
   piece(g,a,P,[16,21,13,19,23],.012,nat=.849,trim='543623')
 lengths=[
  ([[-164.,94],[-129,162],[-97,194],[-18,201],[49,156],[127,76]],[16,27,29,25,28,14],.016),
  ([[-212,123],[-156,209],[-81,246],[11,221],[136,110],[158,78]],[13,19,24,23,19,9],.029),
  ([[-171,161],[-153,226],[-105,276],[-32,285],[87,182],[171,103]],[12,17,19,24,15,6],.023),
  ([[-203,100],[-181,188],[-144,277],[-112,327],[-62,327],[81,219],[168,91]],[10,17,23,18,27,22,12],.015),
  ([[-178,171],[-161,277],[-110,363],[-63,377],[67,269],[143,166]],[7,19,26,24,29,11],.014),
  ([[-194,226],[-137,388],[-95,418],[25,337],[97,239]],[8,21,24,19,11],.009),
  ([[-177,359],[-104,453],[-24,404],[141,165]],[9,23,32,7],.016)]
 for j,(p,w,d) in enumerate(lengths):
  Q=piece(g,a,p,w,d,knot=.0054,nat=.71,roll=.29 if j%2 else -.313)
  if j in [0,2,5]:
   edge(g,Q[:,1],['a47635','632f19','94622f','885941','9e6638','502e35'][j],.00143,23)
   edge(g,Q[:,2],'b38d62',.000633,3)
 # leather baldric
 Q=piece(g,a,[[-111,629],[-51,526],[53,397],[119,318],[208,151],[232,104]],[17,24,23,24,29,14],.008,knot=.012,trim='523321')
 for i in range(9,len(Q)-8,4):
  for j in [3,18]:
   c=Q[i,j];g.orb(c,[.0016]*3,'bb8f5b',3,n=6,m=5)
 eldercloak(g,a)
 clockwork(g,a)
 # knotted coarse woven cords to the left of the cowl
 for j in range(2):
  a0=V([[-165,125],[-201,202],[-217,314],[-177,448],[-158,553],[-184,647]])
  a0[:,0]+=j*22.
  p=line(g,a,a0,'3c261d',.0061,.023,24)
  side=unit(np.cross(np.gradient(p,axis=0),-Y));up=unit(np.cross(side,np.gradient(p,axis=0)))
  v=np.linspace(0,34.,len(p))[:,None]
  for h in range(3):
   t=v+2*pi*h/3
   P=p+side*(.0061*np.cos(t))+up*(.00715*np.sin(t*2))
   g.tube(P,.0036,'543829' if not h else '8e624a',24,n=6)
  for ix in [11,22,34,45]:
   d=unit(p[ix+1]-p[ix-1])
   g.tube([p[ix]-.011*d,p[ix]+.011*d],.0114,'946a46',3,n=13)
   for i in [-1,0,1]:g.ring(p[ix]+.01*i*d,.0121,.00174,'d8b986',3,triad(d)[:,[1,2,0]],n=15,m=5)
def sew(g,a):
 g.bone('chest')
 jacket(g,a)
 if a.k=='N':elder(g,a)
 elif a.k=='A':crimson(g,a)
 elif a.k=='K':lapis(g,a)
 elif a.k=='S':ashes(g,a)

def sewn(g,a,ctrl,w,tex0,tex1,textureWidth=50.,curl=.0,n=38,q=110,col='ffffff',thick=.013,hem='ae8043',fold=.0031):
 P=samples(ctrl,q);W=samples(w,q,'pchip')
 v=np.linspace(-1,1,n)[None,:];t=np.linspace(0,1,q)[:,None]
 D=unit(np.gradient(P,axis=0))
 Axis=unit(P*V([1,1,0])+V([0,-.042,.081]))
 Axis=unit(Axis-D*(Axis*D).sum(1)[:,None])
 side=unit(np.cross(Axis,D))
 phi=curl*np.cos(3.1*t)
 side1=side*np.cos(phi)+Axis*np.sin(phi);N=Axis*np.cos(phi)-side*np.sin(phi)
 theta=v*1.543
 h=thick*np.cos(theta)+fold*(.621*np.sin(8*v+t*21)+.369*np.cos(18*v+t*11.+.33*np.sin(t*13.))+np.sin(4*v-7*t))
 Q=P[:,None,:]+(np.sin(theta)*W[:,None])[:,:,None]*side1[:,None,:]+h[:,:,None]*N[:,None,:]
 p=tex0[0]+(tex1[0]-tex0[0])*t
 r=tex0[1]+(tex1[1]-tex0[1])*t
 Q=wrap(g,a.k,Q,p,r-textureWidth*v,.943,col,N[:,None,:],noflip=True)
 if hem:
  for j in [0,-1]:
   edge(g,Q[:,j],hem,.0014,23)
   edge(g,Q[:,j+1 if j>=0 else -2],'9b7047',.00067,3)
 return Q
def eldercloak(g,a):
 O=Z*a.shoulder[2]
 # Golden inner stole at the throat with open weave and indigo outer wrap.
 P=V([[-.068,.064,.024],[-.113,-.008,.105],[-.108,-.076,.092],[-.074,-.134,.051],[-.031,-.166,.017],[.034,-.174,.026],[.11,-.147,.057],[.152,-.093,.092],[.152,-.016,.11],[.114,.072,.067]])
 for j in range(4):
  p=P.copy();h=np.sin(np.linspace(0,pi,len(p)))**1.64
  p[:,1]-=h*(.014*j+.011);p[:,2]-=h*.037*j
  p[:,0]-=h*j*.022
  p+=O
  c=['fff2cf','fff0bd','ffebc6','fceecf'][j]
  Q=sewn(g,a,p,V([.027,.036,.053,.048,.041,.042,.036,.047,.042,.03])*(.647 if j==0 else 1.),[-151.,129.+j*14],[-42.,181.+j*14],31.,curl=.286*j,col=c,thick=.014,fold=.0033)
  if j<2:
   for ix in range(21,82,6):
    edge(g,Q[ix:ix+3,-3],'d6b07b',.000729,23)
 for j in range(3):
  P=V([[.038,.073,.079],[.167,.018,.088],[.209,-.087,.043],[.163,-.168,-.008],[.09,-.214,-.074],[.005,-.239,-.127],[-.091,-.228,-.184],[-.153,-.208,-.217],[-.197,-.168,-.193],[-.203,-.11,-.136],[-.191,-.071,-.061],[-.169,.077,.024]])
  u=np.linspace(0,1,len(P));w=np.sin(u*pi)
  P[:,1]-=.011*j*w;P[:,0]-=j*.012*w;P[:,2]-=.044*j*w
  Q=sewn(g,a,P+O,[.033,.048,.041,.046,.041,.049,.046,.04,.037,.041,.043,.038],[41.,264.+21.*j],[-111.,447.+21.*j],34.,curl=.185+.136*j,col='f2d0b6' if j==1 else 'f8ddcc',thick=.014,hem='724534',fold=.0046)
  for k in [3,8,21,32]:
   edge(g,Q[:,k],'7d5335' if k!=21 else '543032',.00072,24)
 for s in [-1,1]:
  P=V([[.095,.02,.082],[.141,-.011,.085],[.203,-.023,.051],[.238,-.049,.012],[.263,-.079,-.055],[.269,-.077,-.111]])*[s,1,1]
  for j in range(3):
   p=P.copy();p[:,1]-=.029*j
   Q=sewn(g,a,p+O,[.041,.048,.044,.037,.029,.027],[-213.-j*15.,141.],[-276.,164.+j*23],32.,curl=.31,thick=.014,hem='794a31')

def crimson(g,a):
 k='A';O=a.shoulder[2]*Z
 # raised wave of burnished metal across the gorget and fillets below the pauldrons
 for s in [-1,1]:
  for j in range(4):
   an=V([[106,31],[103,62],[83,93],[44,109],[7,138]])*V([s,1])
   an[:,0]+=V([0,8,11,8,2])*s*j
   an[:,1]+=V([9,9,11,14,7])*j
   Q=piece(g,a,an,[2,7,9,7,2],.0054,knot=.0046,trim='c19861',q=46)
   if j==1:edge(g,Q[:,10],a.cream,.00067)
  for j in range(2):
   points=V([[0.,208.],[34,183],[82,154],[135,151],[169,129],[189,81]])
   points[:,0]*=s
   points[:,1]+=j*V([65,71,65,59,44,18])
   Q=piece(g,a,points,[2,8,17,12,8,1],.0086,knot=.0012,trim='b38553',n=21,q=75)
   edge(g,Q[:,2],'d7a161',.00081)
   for i in range(11,62,4):
    q=Q[i,11];d=Q[i+2,12]-Q[i-2,10];w=Q[i,9]-Q[i,15];N=unit(np.cross(d,w))*s
    g.plate(q-.4*d,.75*d,N,.0038,.0022,'a56f42',3)
    g.orb(q-Y*.002,V([.00166]*3),'d6a554',3,n=6,m=5)
  for pos in ([[.0,461],[39,431],[91,416],[137,428],[163,456]],[[2,573],[31,518],[81,478],[112,471],[163,497]],[[9,637],[42,613],[66,554],[134,513],[152,476]]):
   piece(g,a,V(pos)*V([s,1]),[3,6,8,7,3],.006,knot=.003,trim='b28751',n=17,q=57)
  # Embossed ridgeline along the cast relief
  cn=V([[44,416],[95,394],[142,359],[142,321],[119,293],[89,291],[55,314]])*V([s,1])
  Q=piece(g,a,cn,[2,6,12,14,12,15,2],.011,knot=.0013,q=48)
  edge(g,Q[:,16],'986c48',.00121)
  for ix in [2,9]:
   for l in range(4,41,5):
    q=Q[l,ix];D=unit(Q[l+2,ix]-q)
    g.plate(q,-D*.013,-Y,.00346,.00242,'a06d41',3)
 for i in [0,1,2]:
  q=on(a,0.,139.+79.*i,.0124)
  w=[.021,.013,.009][i]
  drop(g,q,w,'dfbd80','975f35','952129' if not i else 'd59145')

def pauldron(g,a,s,B):
 k=a.k;u=a.scale
 q=np.linspace(.0,1.,85)[:,None];th=np.linspace(-pi,pi,96,endpoint=False)[None,:]
 w=.096 if k=='A' else .112 if k=='K' else .123 if k=='N' else .167
 st=V([0,.037,.14,.24,.41,.547,.779,1])
 p=PchipInterpolator(st,V([[.041,.787],[.463,.751],[.877,.498],[1.,.126],[1.026,-.671],[.99,-.957],[1.,-1.29],[.886,-1.872]]),axis=0)(q)
 r=p[:,:,0]*w;h=p[:,:,1]*w
 ang=th+.144*q
 r=r+.0026*np.sin(ang*8.+q*5.6)*q+(.0041 if k!='A' else .001)*np.sin(q*26.+np.sin(3.*th))*(1.-q)
 Q=np.stack([s*(r*np.sin(th)+.017*q),.0-1.031*r*np.cos(th),h-w*(.1+.186*q)*np.cos(th*2.+.6)+.009*np.sin(th*3.)],-1)+B
 x0={'A':219.,'N':232.,'S':237.,'K':211.}[k]
 y0={'A':103.,'N':104.,'S':115.,'K':145.}[k]
 x=s*(x0+np.sin(th)*68.+q*25.)
 y=y0+q*(331. if k=='A' else 296.)-np.cos(th)*15.
 if k=='K':x=s*np.maximum(207.,abs(x))
 y=y+np.maximum(0.,abs(x[:1])*(.59 if k!='K' else .647)+37.-y[0:1])*(1.-q)
 wrap(g,k,Q,x,y,step(356.,334.,abs(x))*.957,'f6eff1',unit(Q-B),True,noflip=s>0)
 if k=='A':
  for i in (18,23,38,41,61,63,82):
   edge(g,Q[i],a.gold,.0021 if i not in (41,63) else .00089,3,6)
  for i in range(36,76,3):
   L=Q[38,i]
   d=unit(L-B+Z*.0164)
   g.orb(L+.002*d,V([.00248]*3),'d2ad73',3,n=9,m=5)
 else:
  for j in [33,57,81]:
   edge(g,Q[j],a.silk if k!='S' else '74533b',.0027,23)

def sapphired(g,a,q):
 # Geometric brooch: a square sapphire in two rotated bezels
 R=rz(-.109)@rx(1.252)
 N=R[:,2]
 for i in range(2):
  th=np.linspace(.0,2.*pi,5)+i*.785
  P=V(q)+np.stack([np.cos(th),np.sin(th),np.zeros(len(th))],1)*(.042-.004*i)@R.T
  h=N*.009*i
  for j in range(4):
   p1=P[j]+h;p2=P[j+1]+h
   g.plate(p1,p2-p1,N,.0084,.0041,'857674',3)
   g.tube([p1,p2],.00214,'b9c6d3',3,n=7)
   g.plate(.734*p1+.266*p2,.656*(p1-q),N,.0046,.0011,a.cream,3)
   g.plate(p1-.44*(p1-q),.781*(p1-q),N,.0079,.0027,'aeb8bc',3)
   for k in range(3):g.orb(mix(p1,p2,.25+.25*k)+N*.0029,V([.00158]*3),'c6b3a4',3,n=6,m=5)
 for j in range(3):
  th=np.arange(5)*pi*.5
  f=V([np.cos(th),np.sin(th),th*0.]).T
  edge(g,q+N*(.012+.0022*j)+f*(.039-.0031*j)@R.T,'b6b5b3' if j!=1 else '51453e',.00168,3)
 x=V([.034,.033,.031,.026,.018,.0001])[:,None]
 z=V([.005,.014,.019,.023,.025,.026])[:,None]
 th=np.arange(16)[None,:]*pi/8+V([0,.027,.101,.113,.03,.0])[:,None]
 x=x/(np.abs(np.cos(th))+np.abs(np.sin(th)))
 x=x*(1.+.017*np.sin(5.*th+z*21.8))
 G=q+np.stack([x*np.cos(th),x*np.sin(th),z+0.*th],-1)@R.T
 g.grid(G,'182967',28,flat=True)
 edge(g,G[2],'ceb58a',.00085,3)
def lapis(g,a):
 O=a.shoulder[2]*Z
 # A funnel neck cut away over the throat, with its hem held by two concentric braids
 for s in [-1,1]:
  P=V([[.019,.069,.129],[.112,.062,.15],[.168,.044,.15],[.185,.001,.134],[.157,-.055,.127],[.115,-.087,.099],[.092,-.105,.047],[.095,-.126,-.027],[.123,-.133,-.112],[.161,-.118,-.217],[.203,-.073,-.397]])*V([s,1,1])+O
  T=V([[.021,.146,-.136],[.083,.148,-.112],[.124,.141,-.078],[.192,.09,-.098],[.197,-.069,-.123],[.169,-.104,-.14],[.156,-.142,-.151],[.188,-.117,-.214],[.189,-.102,-.286],[.194,-.099,-.398],[.186,-.074,-.471]])*V([s,1,1])+O
  t=np.linspace(0,1,92)[:,None];v=np.linspace(0,1,54)[None,:]
  X0=samples(P,92);X1=samples(T,92)
  evalv=X1-X0
  axis=unit(np.cross(np.gradient(X0,axis=0),evalv))*s
  Q=X0[:,None,:]+evalv[:,None,:]*v[:,:,None]+axis[:,None,:]*(.008*np.sin(pi*v)+.0043*v*np.sin(11.137*t+7.53*v))[:,:,None]
  x=s*(103.+86.*v+91.*step(.631,1.,t));y=36.+t**3*473.+v*201.
  wrap(g,'K',Q,x,y,.951,'cce0ff',axis[:,None,:],noflip=s>0)
  for ix in [0,2,6,11]:edge(g,Q[:,ix],'5c4534' if ix!=2 else 'ceb18c',.00152 if ix==0 else .000733,3)
  edge(g,Q[:,0],'242338',.0032,24)
  edge(g,Q[:,1],'ae9771',.00083,3)
  for j in range(51,88,3):
   p=Q[j,2];g.orb(p,[.00131]*3,'b7996a',3,n=6,m=4)
  for i in [21,33,46,59]:
   for j in [7,11,15]:
    p=Q[i,j];g.orb(p,[.00141]*3,'bb9966',3,n=6,m=4)
    g.tube([p,Q[i+5,j+6]],.000451,'aa8951',3,n=4)
 # Small cloth folds at the crook of the neck, colder, then the open fronts.
 for j in range(5):
  s=1 if j%2==0 else -1
  P=V([[.077,.029,.062],[.063,-.038,.073],[.056,-.081,.039],[.024,-.099,.013],[-.015,-.117,-.031],[-.063,-.117,-.086],[-.083,-.108,-.144]])*V([s,1,1])
  P[:,2]-=j*V([.009,.011,.016,.018,.025,.021,.023])
  P[:,1]-=j*V([0,.003,.006,.009,.011,.014,.016])
  sewn(g,a,P+O,[.012,.021,.019,.024,.026,.023,.019],[-41.,89.+14*j],[.0,267.],26.,thick=.007,hem='493d35',fold=.00241)
 for s in [-1,1]:
  path=V([[.093,-.045,.081],[.103,-.079,.013],[.109,-.153,-.087],[.114,-.176,-.139],[.112,-.181,-.201],[.114,-.171,-.341],[.118,-.149,-.459]])*V([s,1,1])
  Q=sewn(g,a,path+O,[.011,.023,.031,.038,.052,.044,.032],[s*91,143.],[s*121,593.],41.,curl=.234,thick=.011,fold=.0036,hem='493a31')
  for j in [4,6,24,26]:
   edge(g,Q[:,j],'694c38' if j%4 else 'b59552',.00079,3)
 for j in [1]:
  P=piece(g,a,[[-193,143],[-143,203],[-67,322],[15,426],[107,549],[172,629]],[14,23,25,26,24,11],.009,knot=.036+j*.0031,trim='674738',n=26)
  if j:
   for i in range(12,72,2):
    for h in [3,22]:
     r=P[i+1,h]-P[i,h];g.tube([P[i,h],P[i,h]+r*.42],.000833,'c39268',24,n=5)
   for i in [30,40,50,61]:
    q=P[i,12];g.ring(q,.0041,.00139,'92866f',3,rx(1.39),n=16,m=5)
    g.orb(q,[.003,.001,.003],'130f0f',24,n=8,m=4)
   for i in (41,):
    G=V([P[i,0],P[i,-1],P[i+4,-1],P[i+4,0],P[i,0]])-Y*.006
    edge(g,G,'b7a58c',.00287)
 Q=on(a,-122.,244.,.048)-Y*.001+Z*.001
 sapphired(g,a,Q)

def ashes(g,a):
 O=Z*a.shoulder[2]
 rng=np.random.default_rng(97251)
 # narrow linen shirt with the V hem behind a folded red and ochre hood
 for s in [-1,1]:
  P=V([[.046,.102,.012],[.164,.041,.095],[.194,-.057,.103],[.181,-.129,.067],[.146,-.186,.006],[.119,-.22,-.061],[.054,-.272,-.109],[.0,-.286,-.13]])
  P[:,0]*=s
  for j in range(3):
   u=np.linspace(0.,1.,len(P))
   p=P.copy()
   p[:,0]+=s*j*.0325*(1.-.52*u);p[:,2]-=j*u*.045
   p[:,1]-=j*.012
   Q=sewn(g,a,p+O,[.034,.064,.049,.041,.052,.049,.041,.027],[s*259.,143.],[s*210.,256.],41.,curl=.459-.21*j,thick=.017,hem='5b3c28',fold=.0044,col='eacdb9')
   for j0 in [6,9,22]:
    edge(g,Q[:,j0],'7f533b' if j0!=9 else 'a27353',.00111,24)
  H=V([[.062,.167,.043],[.219,.037,.078],[.261,-.082,.044],[.249,-.186,-.008],[.172,-.229,-.116],[.162,-.244,-.179],[.18,-.214,-.346],[.183,-.208,-.454]])
  H[:,0]*=s
  q=samples(H+O,66);d=unit(np.gradient(q,axis=0))
  u=unit(np.cross(d,-Y));v=unit(np.cross(u,d))
  g.tube(q,.0114,'69422a',24,n=13)
  for i1 in range(4):
   th=np.linspace(.0,11.6*pi,len(q))[:,None]+i1*pi/2.
   path=q+u*(.0096*np.cos(th))+v*(.0089*np.sin(th))
   g.tube(path,.0063,'a0724b' if i1%2 else '543b2b',24,n=7,twist=.616)
   g.tube(path-Y*.005,.00093,'c69b72',23,n=5)
  for r in [18,25,33,48,59]:
   R=triad(d[r])[:,[1,2,0]]
   g.tube([q[r]-.017*d[r],q[r]+.017*d[r]],.018,'724a32',3,n=13)
   for m in range(4):
    g.ring(q[r]+(.0102*m-.0158)*d[r],.0183,.00196,'c79259',3,R,n=22,m=5)
 # Necklace of polished, vein-cut earth stones
 knots=O+V([[-.17,-.114,.066],[-.155,-.228,-.024],[-.128,-.297,-.106],[-.053,-.336,-.172],[.053,-.336,-.172],[.128,-.297,-.106],[.155,-.228,-.024],[.17,-.114,.066]])
 knots[:,2]+=.012
 knots[0,1]+=.034;knots[-1,1]+=.034
 knots[3:5,1]-=.008
 g.tube(knots,.010,'654027',24,n=14,q=28)
 for r,center in enumerate(knots[1:-1]):
  d=unit(knots[r+2]-knots[r]);R=triad(d)[:,[1,2,0]]
  h=1.036 if r in (2,3) else .999 if r in (1,4) else .963
  size=V([.051,.051,.051])*h
  # chamfered facets in lapis and smoke amber
  T=sphgrid(16,11);T=T*(1.+rng.uniform(-.037,.036,T.shape))
  T=T@rz(.359*r).T@ry(.214*r).T
  P=center+(T*size)@R.T
  g.grid(P,['6a5c49','67504a','594d52','756355','504657','68574c'][r],36,flat=True)
  for s in [-1,1]:
   ring=center+d*.046*s*h
   g.orb(ring,[.023,.021,.009],'946239',3,R,n=14,m=6)
   g.ring(ring-d*.003*s,.021,.00293,'bc904f',3,R,n=16,m=5)
   for j in range(3):g.ring(ring+.009*s*d,.014+.00214*j,.0014,'c1985c',3,R,n=13,m=5)
 P=knots[3:5].mean(0)
 for j in range(6):
  th=rx(1.32)@ry(-.89+j*.312)
  g.ring(P-Z*.032,V([.018,.029]),.00531,'6e4c32' if j%2 else '755641',24,th,n=23,m=6)
 Q=P-Z*.124
 for j in range(2):
  G=Q+V([[0,.0,.069],[.04,.0,.021],[.027,0,-.011],[.0,.0,-.065],[-.027,0,-.011],[-.04,0,.021],[.0,0,.069]])*(1.-.222*j)
  edge(g,G,'b17545',.00452)
  for i in [1,2,3,4,5]:g.orb(G[i],[.006]*3,'a77a49',3,n=8,m=5)
 lozenge(g,Q,.053,.031,'5a4433',3)
 for i in range(5):
  g.ring(Q-Y*.014+Z*.027*(i%2),[.012,.026],.00134,'ddad6a',3,rx(1.44)@rz(i*.612),n=16,m=5)
 # Damp rawhide wraps falling over the robe
 for j in range(4):
  s=(-1)**j;P=V([[-.169,-.168,-.044],[-.119,-.262,-.146],[-.013,-.288,-.231],[.087,-.249,-.317],[.142,-.218,-.348]])*[s,1,1]
  P[:,2]-=.039*j
  P[:,1]+=.009*j
  Q=sewn(g,a,P+O,[.037,.052,.056,.05,.022],[-129.,373.],[.0,563.],39.,curl=.536,thick=.013,hem='553321',fold=.00421,col='cfbba1')

