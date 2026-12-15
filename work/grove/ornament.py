from unit import *
random_=np.random.default_rng
brass='bb8048';gilt='efd79e';nickel='81a0a4';dusk='382733';walnut='794934';wine='371f29';steel='222b38';ink='2d1722';beech='cd8967';midnight='15202c';patina='47736b';azure='739fa8';wood='a46b46';ivory='f9edc9'
def stamp(g,source,pos=(0,0,0),r=I,scale=1.,shade=1.,bones=False):
 v,f=source
 v=v.copy()
 v[:,:3]=v[:,:3]@r.T*scale+V(pos)
 v[:,4:7]=v[:,4:7]@r.T
 v[:,8:11]*=shade
 if not bones:v[:,3]=v[:,16]=g.id
 g.v.append(v);g.f.append(f+g.n);g.n+=len(v);g.tri+=len(f)
def part():
 g=Skin();g.bone('root');return g
@lru_cache(None)
def lamp(night=False,small=False):
 g=part()
 height=V([-.233,-.189,-.132,-.024,.082,.154,.232,.256])
 r=V([.002,.043,.082,.099,.086,.052,.023,.009])
 p=np.linspace(0,2*pi,25)[None,:]
 q=np.stack([r[:,None]*np.cos(p),r[:,None]*np.sin(p),height[:,None]*np.ones_like(p)],2)
 q[:,:,[0,1]]*=.946
 c=paint(rgb('ff7c25' if not night else '269fcb'),rgb('ffd993' if not night else '8ae5ff'),np.broadcast_to((.13+.87*bell(height,-.031,.137))[:,None],(len(height),25)))
 g.grid(q,c,57,False)
 for i in range(6):
  a=2*pi*i/6
  path=np.stack([r*np.cos(a+.41*height),r*np.sin(a+.41*height),height],1)
  g.tube(path,.005,dusk,3,n=5)
  a+=pi/6
  g.plate(V([0,0,.188]),circle(a)*.146+Z*.032,unit(circle(a)+Z),.054,.024,brass,3)
  if not small:g.plate(V([0,0,-.219]),circle(a)*.084+Z*.041,unit(circle(a)-Z),.029,.014,'9f6137',3)
 for j in [1,4,5]:
  g.ring(Z*height[j],r[j]+.002,.007,brass,3,n=22,m=5)
 orb(g,Z*.212,(.041,.041,.061),brass,3)
 orb(g,-Z*.209,(.051,.051,.031),brass,3)
 g.tube([-Z*.209,-Z*.293,-Z*.389],[.013,.018,.001],gilt,3,n=6)
 return g.arrays()
def hanging(g,p,end,sc=1.,blue=False):
 p=V(p)
 if abs(end-p[2])>.02:
  g.tube([p+Z*.24*sc,V([p[0],p[1],end])],.008*sc,dusk,3,n=5)
  for j in range(3):
   orb(g,p+Z*sc*(.318+.069*j),.017*sc,gilt if j!=1 else patina,3,n=7,m=4)
 stamp(g,lamp(blue,sc<.6),p,I,sc)
def torus(g,h,rad,r,c=brass,k=3,n=96,p0=V(0,0,0)):g.ring(p0+h*Z,rad,r,c,k,n=n,m=6)
def spoke(g,p0,z,a,r0,r1,size,c=brass,k=3):
 g.tube([V(p0)+z*Z+circle(a)*r0,V(p0)+z*Z+circle(a)*r1],size,c,k,n=5)
def rosette(g,level,R,num=8,z=Z,p0=V(0,0,0),rot=I):
 # concentric filigree with a negative-space geometric flower
 p=V(p0)+z*level
 g.ring(p,R,R*.018,'ca8746',3,rot,n=96,m=6)
 g.ring(p,R*.879,R*.009,'dba05a',3,rot,n=96,m=5)
 for j in range(num):
  a=j*pi*2/num
  f=rot@circle(a);l=rot@circle(a+pi/2);wd=R*(2.5/num)
  for s in [-1,1]:
   ps=[p+f*R*v+l*s*wd*x for v,x in [(.061,0),(.236,.27),(.548,.545),(.771,.291),(.86,0)]]
   g.tube(ps,V([.24,.34,.76,.55,.16])*.021*R,brass,3,n=6,q=12)
  orb(g,p+f*R*.914,.028*R,gilt,3,n=8,m=5)
def lancet(x,y,h):return np.array([x,y,h])
def cloth(g,anchor,r,a,h,ws,c,bottom,kind=69,cols=13,rows=8,wave=.05):
 v,u=np.meshgrid(np.linspace(0,1,rows),np.linspace(-1,1,cols),indexing='ij')
 dr=circle(a);side=circle(a+pi/2)
 link=(.171+.829*v)
 rr=r+wave*(np.sin(6.122*u+4.*v+1.64*a)+.34*np.cos(14.12*u-.89*v))*link
 yoff=ws*u*(.998-.047*np.cos(v*4.08))+.176*wave*np.sin(v*3.)
 z=-v*h-bottom*step(.69,1.,v)*(1.-abs(u))
 p=V(anchor)+dr*rr[...,None]+side*yoff[...,None]+Z*z[...,None]
 aux=np.stack([v,u,np.zeros_like(v)],2)
 col=rgb(c)*(.86+.081*np.sin(u*17+v*.914)+.09*v)[...,None]
 g.grid(p,col,kind,False,aux=aux)
 for k in [0,-1]:g.tube(p[:,k],.009,'a27a46',3,n=5)
 g.tube(p[-1],.008,brass,3,n=5)
 return p
def threeleg(g,rad,z,h):
 for j in range(3):
  a=j*2*pi/3
  g.tube([Z*z+circle(a)*rad,Z*(z+h*.385)+circle(a)*rad*.486,Z*(z+h)+circle(a)*rad*.669],[.054,.043,.039],brass,3,n=8,q=12)
def leaflets(g,X0,D,W,col,norm=Z,k=55):
 # Curved lanceolate leaves, six vertices each. X0 base positions.
 P=V(X0).reshape(-1,3);D=V(D).reshape(-1,3);W=V(W).reshape(-1,1)
 n=len(P)
 if n==0:return
 side=unit(np.cross(D,norm));up=unit(np.cross(side,D))
 q=V([[0,0,0],[.34,1,.197],[.38,0,.539],[.34,-1,.197],[.691,.645,.092],[.695,-.643,.092],[1,0,-.384]])
 pts=P[:,None]+D[:,None]*q[None,:,0:1]+(W*side)[:,None]*q[None,:,1:2]+(W*up)[:,None]*q[None,:,2:3]
 aux=np.broadcast_to(q,(n,len(q),3))
 colors=np.asarray(rgb(col) if isinstance(col,str) else col)[...,None,:]*V([.43,.873,.95,.738,.917,.985,1.13])[:,None]
 colors=np.broadcast_to(colors,pts.shape)
 f=np.array([[0,1,2],[0,2,3],[2,1,4],[3,2,5],[4,6,2],[2,6,5]],'i')
 g.mesh(pts,(f[None]+len(q)*np.arange(n)[:,None,None]).reshape(-1,3),colors,k,aux=aux)
def climbing(g,origin,a,L,depth,seed,scale=1.):
 rng=random_(seed)
 seq=np.linspace(0.,1.,int(L*8+5));n=len(seq)
 overhang=rng.uniform(-.52,.15)
 p=V(origin)-seq[:,None]*Z*L+circle(a)*(depth*(np.sin(seq*4.7+overhang)+.614*np.cos(seq*1.96)))[:,None]+circle(a+pi/2)*(.134*np.sin(seq*6.96+seed)+.123*rng.uniform(-1.,1.)*seq)[:,None]
 g.tube(p,np.linspace(.013,.001,n)*scale,'383027',50,n=6)
 s=rng.choice([-1,1],n)
 D=-Z*rng.uniform(.021,.146,(n,1))+circle(a+pi/2)*(s*rng.uniform(.06,.216,n))[:,None]+rng.normal(size=(n,3))*.043
 col=paint(rgb('215049'),rgb('95b459'),rng.random(n))
 leaflets(g,p,D*scale,rng.uniform(.027,.074,n)*scale,col,unit(circle(a)+Z*.392))

