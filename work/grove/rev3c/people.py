from skin import *
from story import OUT,PREV,people
from types import SimpleNamespace
from scipy.sparse import csr_matrix
from scipy.sparse.csgraph import dijkstra
from scipy.interpolate import LinearNDInterpolator,RegularGridInterpolator
from scipy.spatial import cKDTree
ids='YNAKS'
coords={'Y':(1.712,1.01,.193,.145,.280,.242,.905),'A':(1.764,1.026,.219,.149,.286,.256,.940),'N':(1.795,1.062,.226,.153,.305,.262,.969),'K':(1.771,1.008,.223,.148,.291,.251,.948),'S':(1.958,1.336,.335,.242,.376,.320,1.073)}
# skin, eye, hair mass, glints, outer robe, silk accent, clasp, ribbon, highlight, lips
colors={
 'Y':'a28c9f 9df8d6 112124 347373 182b2f 2d5245 dabc7e 90be9d f3dfbc 87485a',
 'A':'be8366 ffa21c 491418 9e3925 41151a 7b2426 d49e56 f3b84e f7e2b8 962d42',
 'N':'996e54 74b4c8 73665f e0d5c8 412635 925e2a c69751 268895 f8d999 864338',
 'K':'bf907e 76cefc 151622 2f3d60 1b203a 213661 acb7c1 5cb1df e3efff 9e5653',
 'S':'747a4f 94c5d8 181617 51483e 43382f 85472f a87b46 577a83 dfbd82 50593a'}
maskOf={k:1<<i for i,k in enumerate(ids)}
class Actor:
 def __init__(self,k):
  self.k=k
  self.H,self.scale,self.sw,self.depth,self.arm,self.fore,self.hip=coords[k]
  self.fem=k in 'YA'
  self.orc=k=='S'
  self.gen='F' if self.fem else 'M'
  self.skin,self.eye,self.hair,self.hl,self.coat,self.silk,self.gold,self.stone,self.cream,self.lip=colors[k].split()
  self.eyes=Z*self.H
  self.mm=self.scale*.001
  self.pc=V(0,0,self.hip)
  self.ch=V(0,0,self.hip+(self.H-self.hip)*.42)
  self.ck=self.H-self.scale*.162
  self.shoulder=V(self.sw,.002,self.H-(.224 if k!='S' else .191)*self.scale)
  self.neck=V(0,.014,self.H-self.scale*.143)
  self.head=V(0,0,self.H-self.scale*.057)
  self.handscale=(.91 if self.fem else .976 if k!='S' else 1.387)*self.scale**.49
  self.girth=1 if k!='S' else 1.56
  self.brow=V(0,-.102,.01)*self.scale+self.eyes
  self.arms={}
  for sign,sf in [(1,'L'),(-1,'R')]:
   B=self.shoulder*[sign,1,1];E=B+V(sign*.026,0,-self.arm)
   W=E+V(sign*.012,-.003,-self.fore)
   self.arms[sf]=(B,E,W)
 def point(self,q):
  return self.eyes+self.mm*V(q)
 def deform(self,u):
  Q=np.array(u,dtype=float);x,y,z=np.moveaxis(Q,-1,0);a=abs(x);s=np.sign(x)
  f=step(-42,-93,y);ear=step(65,81,a)*bell(z,-12,28)*bell(y,2,26)
  tem=step(-53,-76,y)*bell(a,48,21)
  nose=bell(a,0,15)*bell(z,-32,26)*step(-93,-116,y)
  brow=bell(z,15,9.8)*bell(a,27,23)*f
  jaw=step(-22,-98,z)*step(-174,-115,z)
  muzzle=bell(z,-70,28)*bell(a,0,37)*step(-45,-88,y)
  lip=bell(z,-69,13)*bell(a,0,31)*f
  cheek=bell(z,-27,19)*tem
  eye=bell(z,0,14)*bell(a,32,20)*step(-30,-72,y)
  chin=bell(z,-101,17)*bell(a,0,28)*f
  X=x.copy();Y=y.copy();Z=z.copy()
  if self.k=='Y':
   X=x*(.995-.059*jaw-.019*chin+.038*cheek-.184*nose+.171*lip+.045*eye)
   Y=y+2.06*nose-2.35*cheek-2.38*lip+.284*brow+.166*tem*bell(z,-52,14)
   Z=z-.06*z*jaw+.91*lip+2.33*eye*(a-32)/13+1.16*cheek+2.16*nose+.094*(z+67.)*lip
  if self.k=='A':
   X=x*(1.044+.032*jaw+.069*cheek-.071*nose+.044*muzzle+.057*lip)
   Y=y-.84*nose-2.65*chin-2.5*lip-2.35*brow-2.42*cheek
   Z=z+2.64*chin-.33*nose+1.1*eye*(a-33)/13+1.43*brow+.084*(z+67.36)*lip
  if self.k=='N':
   X=x*(.997-.057*jaw+.056*cheek+.1*nose+.045*lip)
   Y=y-6.46*nose-4.23*brow+1.36*lip-2.74*chin+5.11*bell(z,-48,19)*tem-2.87*cheek
   Z=z-3.88*nose-2.4*lip+.051*z*jaw+1.06*eye*(a-32)/13
  if self.k=='K':
   X=x*(.986+.035*jaw+.07*cheek-.113*nose-.041*muzzle+.025*lip)
   Y=y+1.28*nose-2.82*brow-2.34*cheek-1.93*chin+.825*tem*bell(z,-47,16)
   Z=z-.019*z*jaw+1.26*nose+2.7*muzzle+.91*eye*(a-32)/13
  if self.orc:
   X=x*(1.253+.263*jaw+.142*cheek+.811*nose+.257*muzzle-.02*eye+.093*step(-114,-157,z))
   Y=y-8.7*cheek+13.8*nose-15.7*brow-18.9*muzzle-21.9*chin-9.1*jaw-4.143*lip
   Z=z+6.94*nose+.9*lip-3.86*brow+1.86*eye*(a-32)/12-8.35*chin-.1*step(14,76,z)*z
  # distinct, upswept helix following the upper margin of the existing auricle
  ew={'Y':1.067,'A':.924,'N':1.03,'K':.52,'S':.69}[self.k]
  ear=step(71 if self.fem else 75,86 if self.fem else 89,a)*step(-43,-16,z)*step(9 if self.fem else 15,-5.2 if self.fem else .8,z)*step(-27,-9,y)*step(44,17,y)
  top=step(-29,2.48,z)
  mask=ear*(.331+.669*top)*(.793+.207*step(-7,14,y))
  X+=s*48.1*ew*mask;Y+=ew*(48*mask+8.1*ear);Z+=ew*(45.8*mask-6.6*ear)
  return np.stack([X,Y,Z],axis=-1)
A={k:Actor(k) for k in ids}
@lru_cache(None)
def baseHead(gen):
 v,f=surf(gen);v*=1000
 # normed size for facial feature modelling in mm
 x,y,z=v.T
 f=f[(v[f,2].min(axis=1)>-135.8)&(np.max(abs(v[f,0]),axis=1)<108)]
 sel=np.unique(f.ravel());v=v[sel];f=np.searchsorted(sel,f)
 x,y,z=v.T
 # The diagonal geodesic follows the top of the inside of each lip, even through tight folds.
 ed=np.vstack([f[:,0:2],f[:,1:3],f[:,[2,0]]])
 a,b=ed.T
 adj=csr_matrix((np.linalg.norm(v[a]-v[b],axis=1),(a,b)),shape=(len(v),len(v)))
 h=z+(67.336 if gen=='F' else 71.23)+.00247*x*x
 def dist(seed):return dijkstra(adj,directed=False,indices=np.flatnonzero(seed),min_only=True)
 region=(abs(x)<26)&(y<-80)
 top=dist(region&(h>3.7)&(h<7.1));low=dist(region&(h<-3.7)&(h>-7.1))
 side=step(.19,-.19,np.nan_to_num(low-top))
 return v,f,side
def mesh_front(v):
 x,y,z=v.T
 sel=(y<-22)&(abs(x)<76)&(z>-121)&(z<102)
 # splat into a sub-millimetre facial depth buffer
 dx=.45;L=188;H=265;q=np.full((int(L/dx),int(H/dx)),1e3)
 np.minimum.at(q,(np.clip(np.rint((x[sel]+94)/dx).astype('i'),0,len(q)-1),np.clip(np.rint((z[sel]+137)/dx).astype('i'),0,q.shape[1]-1)),y[sel])
 from scipy.ndimage import minimum_filter,gaussian_filter,map_coordinates,distance_transform_edt
 idx=distance_transform_edt(q>500,return_distances=False,return_indices=True)
 q=gaussian_filter(q[tuple(idx)],2.0)
 def sample(x,z):
  x,z=np.broadcast_arrays(x,z)
  return map_coordinates(q,[(x.ravel()+94)/dx,(z.ravel()+137)/dx],order=1,mode='nearest').reshape(x.shape)
 return sample
@lru_cache(None)
def fn(gen):return mesh_front(baseHead(gen)[0])
def sidePairs():
 return [(1,'L'),(-1,'R')]
def weights(g,a,p,lower):
 x,y,z=p.T;ab=abs(x);female=a.fem
 c=67.36 if female else 71.18
 h=z+c+.00232*ab*ab
 front=step(-39,-86,y)
 jaw=step(-39,-97,z)*step(33,-69,y)
 w=step(41,20,ab)*step(28,11,abs(h))*front
 jaw=jaw+(lower-jaw)*w
 throat=step(-87,-159,z)*step(-97,-29,y)
 jaw*=1-throat
 # Eye blink from a close fitting upper and lower hood, with independently keyed eyebrows.
 d=ab-32.86;zf=z+.3-.028*d
 ext=step(21.1,10.6,abs(d))*step(-74,-86,y)
 lid=step(14.28,5.04,abs(zf))*ext
 u=step(-1.2,1.22,zf)*lid
 l=lid-u
 brow=step(18.59,4.98,abs(z-18.3))*step(36,13,abs(ab-34))*front*(1-lid)
 # mouth corners and lip pursing
 corner=bell(ab,20 if female else 23,10.8)*bell(h,.0,12.25)*front
 upper=bell(h,4.,8.2)*step(25,9,ab)*front*(1-lower)
 bottom=bell(h,-4.,8.2)*step(25,9,ab)*front*lower
 arr=g.v[-1];arr[:,16:24]=0
 def byside(label):
  return np.where(x>0,g.bindex(label+'.L'),g.bindex(label+'.R'))
 joints=np.stack([np.ones_like(x)*g.bindex('head'),np.full_like(x,g.bindex('jaw')),byside('lid'),byside('lowerlid'),byside('brow'),byside('corner'),np.full_like(x,g.bindex('toplip')),np.full_like(x,g.bindex('btmlip')),np.full_like(x,g.bindex('neck'))],-1)
 jaw=jaw*(1.-bottom)*(1.-.69*corner)
 W=np.stack([np.zeros_like(x),jaw,u,l,brow,corner*.92,upper,bottom,throat],1)
 W[:,0]=np.maximum(0.,1.-W.sum(1));ind=np.argsort(-W,axis=1)[:,:4]
 arr[:,16:20]=np.take_along_axis(joints,ind,1)
 arr[:,20:24]=np.take_along_axis(W,ind,1)
 arr[:,20:24]/=arr[:,20:24].sum(1)[:,None];arr[:,3]=arr[:,16]
 return arr
def mouth_and_skin(g,a):
 k=a.k;fem=a.fem;gen=a.gen
 v,f,lower=baseHead(gen);x,y,z=v.T;ab=abs(x);front=step(-57,-94,y);fac=step(-60,-105,y)
 w=a.deform(v)
 taper=step(-112,-135,z)*step(-92,-53,y)*(1. if k=="Y" else .39)
 w[taper>0,0]*=(1.-.186*taper[taper>0]);w[taper>0,1]*=(1.-.177*taper[taper>0])
 # Lids, labial folds, blush and thin-skin colour. Concentrate colour variation away from broad highlights.
 def dot(xx,zz,sx,sz):return bell(ab,xx,sx)*bell(z,zz,sz)
 h=z+(67.36 if fem else 71.18)+.00235*ab*ab
 upperB=7.54 if fem else 6.87
 ht=(upperB-1.74*bell(ab,0,4.31)+1.23*bell(ab,6,4.14))*np.clip(1.-(ab/(25.5 if fem else 27))**1.64,0.,1.)
 hb=(10.25 if fem else 8.84)*np.clip(1.-(ab/(24 if fem else 27))**1.82,0.,1.)
 lip=front*step(ht+2.35,ht-1.72,h)*step(-hb-2.43,-hb+1.93,h)*step(28.1 if fem else 30,18.8,ab)
 d=(ab-32.83)/15.9;shape=np.sqrt(np.maximum(0,1.-d*d))
 upper=(4.93 if fem else 3.73)*shape +.31+1.16*d
 eyeFront=step(-76,-91,y)
 liner=bell(z-upper,.28,1.55 if fem else 1.)*step(1.36,.89,abs(d))*eyeFront
 socket=dot(32.,1.87,22,13)*eyeFront
 eyeShadow=dot(33.,6.03,18.56,6.32)*front
 redness=dot(47,-28,15,16)*step(-38,-69,y)+.49*dot(0,-36,19,10)*fac
 nostril=dot(10.7,-38.4 if fem else -39.6,5.05,3.1)*fac
 nostril*=step(-123,-109,y)
 beard=(step(-46,-83,z)+.76*step(26,61,ab)*step(-18,-44,z))*front
 ear=step(67,79,ab)*step(-59,-27,z)*step(9,-8,z)
 c=np.broadcast_to(rgb(a.skin),v.shape).copy()
 c*=1.+.019*np.sin(ab[:,None]*.241+z[:,None]*.197)*np.sin(z[:,None]*.124)
 c*=1.-.111*step(-90,-135,z)[:,None]
 c=paint(c,c*[1.108,.803,.83] if not a.orc else c*[.964,.864,.86],np.minimum(1.,.742*redness+.68*ear))
 c=paint(c,rgb('261721' if k!='S' else '1d2118'),.76*nostril)
 c=paint(c,rgb('391b29' if not a.orc else '323725'),socket*.30)
 c=paint(c,rgb({'Y':'304544','A':'642e34','K':'4b3941','N':'583829','S':'302b20'}[k]),eyeShadow*(.69 if fem else .30))
 c=paint(c,rgb('170f19'),liner*(.953 if fem else .675))
 if not fem:c=paint(c,rgb(a.hair),np.minimum(1,beard)*(.18 if k=='K' else .31))
 c=paint(c,rgb(a.lip),lip*(.906 if fem else .648))
 c*=1.-np.minimum(1.,.71*bell(h,0,1.78)*step(31,15,ab)*front+.092*dot(0,-51,3,7)*front)[:,None]
 # give the cheek, chin, nose and undereye their life lines
 crease=front*dot(30,-14,12,6)*.35
 if k in 'NS':
  wr=np.zeros_like(x)
  for dz in [26,32,39,47]:
   zp=dz+1.41*np.sin(.147*ab+.25*dz)+.095*ab
   wr+=bell(z-zp,0,.762)*step(51,17,ab)
  for j in [-1,0,1,2]:
   wr+=bell(z,-4.-j*2.3+(.05-.122*j)*(ab-44),.753)*bell(ab,51,8)
  wr+=bell(z,-7.43-.225*(ab-32)+.032*(ab-35)**2,1.4)*bell(ab,33,13)
  for j in [0,1]:wr+=bell(ab,4.8+j*5+.103*(z-19),1.18)*bell(z,19,9)
  cheekLine=bell(ab,18+(-z-39)*.47-.0075*(z+53)**2,1.79)*bell(z,-54,17)
  wr=(wr+.856*cheekLine)*step(-53,-96,y)
  w[:,1]+=wr*(.87 if k=='N' else .45)
  c*=1.-np.minimum(.624,wr*(.215 if k=="N" else .127))[:,None]
 elif k=='Y':
  # subtle dotted constellation carried from the outer corner down either cheek
  for i,(dx,dz) in enumerate([(47,-12),(50,-16),(53,-20),(53,-25),(49,-23),(45,-20)]):
   c=paint(c,rgb('4c4760'),dot(dx,dz,.742,.881)*step(-35,-67,y)*.51)
 elif k=='A':
  for j in range(4):c=paint(c,rgb('96392f'),dot(46+j*2,-9-j*1.89,1.21,1.02)*step(-38,-68,y)*.67)
 if k=='S':
  # faint diagonal scar left cheek
  mark=bell(x,40+(z+28)*.37,1.96)*bell(z,-35,16)*step(-32,-72,y)
  w[:,1]+=mark*1.57;c*=1.-.284*mark[:,None]
 # crop inner gum skin to a deeper shade on cavity-facing faces only
 n=normals(v,f);inner=step(-111,-94,y-.0146*ab*ab)*step(31,21,ab)*step(23,10,abs(h))
 c=paint(c,rgb('3e1a24'),inner*.914)
 c=paint(c,rgb('402324'),step(-100,-91,y)*dot(9.58,-38,3.92,2.91)*step(-70,-86,y)*.53)
 from pigment import facemap
 # Recess the last two neck loops into the fitted collar. Avoid a cut edge under the chin when the head turns.
 skirt=step(-111.,-134.,v[:,2])*(1. if k=="Y" else .0)
 w[:,:2]*=1.-.294*skirt[:,None]
 w[:,1]+=6.5*skirt
 uv,blend,c=facemap(a,v,w,c,lip,fn)
 if k!='Y':
  from nape import seam
  return seam(g,a,v,f,w,c,uv,blend,lambda:weights(g,a,v,lower))
 g.mesh(a.point(w),f,c,30 if fem else 31,aux=np.column_stack([uv,blend]))
 weights(g,a,v,lower)
def at(a,p):return a.point(a.deform(p))
def features(g,a):
 gen=a.gen;k=a.k;fem=a.fem;A=a.scale;u=a.mm
 # Intra-oral undercut. Paired dental arches, palate and tongue.
 H=-(67.4 if fem else 71.25);d=-106.6 if fem else -103.5
 g.bone('head')
 g.orb(at(a,(0,-84,H)),np.array([28.5,12.5,16.7])*u,'240f14',26,n=22,m=16)
 for i,base in enumerate(('head','jaw')):
  g.bone(base);c='d9c2a6' if not a.orc else 'bd9b74'
  for j in range(12):
   t=(j-5.5)*.202
   pos=at(a,[np.sin(t)*26,d+28*(1.-np.cos(t))+2*i,H+(1 if not i else -1)*(6.34 if i else 1.37)+.04*np.cos(2*t)])
   if k=='S':pos+=Y*(.002 if i else .0034)
   r=V(3.01 if not i else 2.88,2.57,5.71 if not i else 4.21)
   g.orb(pos,r*u*V(1.49 if a.orc else 1.,1.,1.),c,27,rz(t),n=9,m=8)
  if i:g.orb(at(a,(0,-92,H-12.)),V(20,9,6.1)*u,'8b3f43',26,n=18,m=8)
 for s,sd in sidePairs():
  if a.orc:
   g.bone('jaw')
   base=at(a,(23.8*s,-109.8,H-8.1));pts=base+u*V([[0,8,-7],[4*s,-3,-6],[8.5*s,-10,1],[10.1*s,-13.1,12],[9.65*s,-12,24],[7.5*s,-8.1,33],[6.4*s,-5.3,41]])
   g.tube(pts,u*V([6.,8.72,8.34,6.94,4.92,2.16,.24]),'c4aa7f',27,n=26,q=24,shade=True)
   b0=at(a,(13.4*s,-117.,H-4.1))
   pp=b0+u*V([[0,5.6,-3],[1.5*s,-1.,1],[1.7*s,-2.8,5.1],[1.21*s,-2.8,10.42],[.78*s,-.7,13.]])
   g.tube(pp,u*V([2.9,3.51,2.103,1.26,.141]),'d4ba9a',27,n=11,q=16)
  g.bone('eye.'+sd)
  q=sphgrid(64,44)
  center=V(s*32.88,-(81.61 if fem else 81.82),0.)
  # keep image-space eyes small, slightly flatten their lateral bulge
  pts=a.point(a.deform(center+q*V(13.53,12.53,12.67)))
  g.grid(pts,a.eye,21,aux=q)
  # Sculpted eyebrows aligned to the deformed brow ridge
  front=fn(gen)
  def brow(x,z,yoff):
   y=front(x,z)+yoff
   return at(a,np.stack([s*x,y,z],axis=-1))
  bx=V([11.5,15.9,22.,32,41,48,55,61,66]) if fem else V([10.6,15.8,21.4,30,39,47,55,62,66.])
  bz=V({'Y':[13,14.3,16.3,19.8,21.,19.7,18.4,18.6,20.7],
        'A':[11.5,12.8,15.,20.5,22.8,22.4,19.7,19.2,20.7],
        'K':[10.2,11,12.8,16.2,18.1,18.5,15.4,13.9,11.8],
        'N':[14.3,14.6,14.8,18,19.6,18.5,16.1,15.3,14.7],
        'S':[11,11.4,12,16,18,18.9,16.8,14.6,12.5]}[k])
  bx=samples(bx,26);bz=samples(bz,26)
  P=brow(bx,bz,-.615);B=brow(bx,bz+2.,-.634)-P
  g.bone('brow.'+sd)
  rad=samples([.12,.88,1.,.932,.831,.647,.414,.245,.008],26,'pchip')
  width={'Y':2.55,'A':2.84,'N':4.61,'K':3.88,'S':5.56}[k]
  bc='533438' if k=='A' else '251d22' if k=='K' else a.hair
  # fine taper, small crowning strands
  for n in range(0):
   u0=(n/8-.5)*2
   G=P+B*rad[:,None]*u0*width/2
   G[:,0]+=s*.00192*u0
   G[:,1]+=np.abs(u0)*.00073
   rr=(.63+.37*(1.-abs(u0)))*rad*width*u*.31
   c=tone(bc,1.+.22*u0)
   if k=='N':c=mix(c,rgb(a.hl),.24+.22*u0)
   g.tube(G,rr,c,22,n=6)
  rng=np.random.default_rng(512+s)
  for n in range(143 if k in "NS" else 9):
   d0=rng.uniform(-1.,.89);t0=rng.uniform(0.,.82);t1=min(1.,t0+rng.uniform(.115,.229))
   uu=np.linspace(t0,t1,5);x0=uu*25.
   Q=np.stack([np.interp(x0,np.arange(len(P)),v) for v in P.T],-1)
   D=np.stack([np.interp(x0,np.arange(len(P)),v) for v in B.T],-1)
   w=np.interp(x0,np.arange(len(P)),rad)
   Q+=D*(np.linspace(d0,d0*.48+.6,5)*w*width*.61)[:,None]
   Q[:,1]-=(.94-.44*abs(d0))*u*w*width*.61
   Q[:,0]+=s*(uu-.05)*.00165
   col=mix(rgb(bc),rgb(a.hl),rng.uniform(.005,.44) if k!='N' else rng.uniform(.38,.84))
   g.tube(Q,u*V([.148,.216,.19,.117,.021]),col,22,n=4)
  # eyelash line follows the naturally curved edge, per anatomical template
  if fem:
   t=np.linspace(-.97,1.071,25)
   xx=32.9+14.87*t
   zz=5.5*np.maximum(0,1.-t*t)**.658 +.35+1.1*t
   rr=.53+step(-.98,.93,t)*.63
   yy=front(xx,zz+.47)-.56
   g.bone('lid.'+sd)
   for j in range(6,25):
    r=at(a,[s*xx[j],yy[j],zz[j]]) 
    v0=V(s*.412*(t[j]+.73),-.9,.45);v1=V(s*(.7+1.3*t[j]),-1.16,.94+.34*t[j])
    g.tube([r+Y*u*.7,r+u*v0,r+u*(v1*1.87),r+u*(v1*2.53+Z*1.05)],u*V([.526,.346,.212,.04])*rr[j],'271c26',22,n=5)
def headJoints(g,a):
 g.joint('root',(0,0,0),None,.14,Y)
 g.joint('hip',a.pc,'root',.14)
 g.joint('chest',a.ch,'hip',.19)
 g.joint('neck',a.neck,'chest',.075)
 g.joint('head',a.head,'neck',.118)
 g.joint('jaw',at(a,[0,-15,-30]),'head',.055,(0,-1,-.7))
 g.joint('toplip',at(a,[0,-112,-64]),'head',.005,-Y)
 g.joint('btmlip',at(a,[0,-109,-77]),'jaw',.006,-Y)
 for s,sd in sidePairs():
  g.joint('corner.'+sd,at(a,[s*21,-103,-69]),'head',.009,X*s)
  g.joint('brow.'+sd,at(a,[s*33,-98,17]),'head',.016,X*s)
  center=at(a,[s*32.88,-(81.61 if a.fem else 81.82),0])
  g.joint('eye.'+sd,center,'head',.013,-Y)
  g.joint('lid.'+sd,center,'head',.012,(0,-1,.32))
  g.joint('lowerlid.'+sd,center,'head',.011,(0,-1,-.26))
def facial(a,b,H,op=1.,blink=0.,look=(.0,-.04),brow=.0,frown=0.,jaw=0.,roundness=0.,smile=.0,asym=0.,spread=.0,breath=.0):
 k=a.k;u=a.mm
 T=lambda n,p:b.__setitem__(k+'.'+n,p)
 T('head',H)
 J=H@about(at(a,[0,-15,-30]),rx(max(0.,jaw)*.126),off=u*V(0,-jaw*1.95,-jaw*.865))
 T('jaw',J)
 T('toplip',H@mx(u*V(0,-roundness*2.74,1.65*jaw+.289*spread-.41*roundness)))
 T('btmlip',J@mx(u*V(0,-roundness*2.21,-.71*jaw+.67*roundness)))
 for s,sd in sidePairs():
  center=at(a,[s*32.88,-(81.61 if a.fem else 81.82),0])
  T('eye.'+sd,H@about(center,rz(look[0]-s*.024)@rx(-look[1]),off=u*V(0,5.1*smooth(.57,1.,blink),-.345*blink)))
  bl=1.-(1.-blink)*(op*(.904 if a.fem else .978))
  T('lid.'+sd,H@about(center,rx((.556 if a.fem else .534)*bl-.375*look[1]*(1.-bl)),off=u*V(0,-1.26*bl,-.82*bl)))
  T('lowerlid.'+sd,H@about(center,rx(-(.328 if a.fem else .379)*bl-.118*look[1]*(1-bl)-.071*smile*(1-bl)),off=u*V(0,-.93*bl,.537*bl)))
  C=at(a,[s*33,-98,17])
  T('brow.'+sd,H@about(C,ry(s*(.126*brow-.219*frown+.112*s*asym)),u*V(-s*frown*1.65,-.61*abs(brow),brow*4.22-2.71*frown+asym*s*1.23-.659*bl)))
  T('corner.'+sd,H@mx(u*V(s*(2.7*spread-3.87*roundness+2.45*smile),2.16*smile-roundness*2.66-.85*jaw,4.66*smile-jaw*3.95+.351*asym*s)))
def modelHead(g,a):
 k=a.k;g.group(k+' · '+people[k]+' / 面部',maskOf[k],k+'.')
 headJoints(g,a);g.bone('head')
 mouth_and_skin(g,a);features(g,a)
def headTests(build='study',who=ids,cams=4):
 g=Skin();fr=[]
 for k in who:
  a=A[k];modelHead(g,a)
  if not build.startswith('study'):
   from costume import hairstyle
   hairstyle(g,a)
  for j,cam in enumerate([(0,-.516,.005),(.314,-.41,.016),(.15,-.38,-.023),(-.244,-.357,.035)][:cams]):
   b={}
   facial(a,b,mx(),op=.89 if j!=1 else 1,blink=1. if j==2 else .0,look=(.115 if j else 0.,-.087 if j==1 else .03),brow=.44 if j==3 else -.02,frown=.64 if j==1 else .155,jaw=(0.,.78,.0,.41)[j],smile=(.09,-.21,.01,.67)[j],spread=.22)
   eye=a.eyes+V(cam)*a.scale
   u=camera(eye,a.eyes+V(0,-.028,-.017)*a.scale,34 if j==0 else 33 if j==1 else 30,sun=(.52,-.65,.62),power=2.51,sc=a.eyes,extent=.196*a.scale,exposure=.833,blur=.864,mask=maskOf[k],t=j,mode=2)
   fr.append((u,b))
 g.save(build);save_anim(build,g.bones,fr)
if __name__=='__main__':headTests(*sys.argv[1:])
