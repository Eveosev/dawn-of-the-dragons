"""The meditation glade. Face the sanctuary oak looking north. All distances in metres."""
from ornament import *
def relief(x,y):
 r=np.sqrt(x*x+y*y)
 path=np.exp(-.856*(y-.53*np.sin(1.38*x))**2)
 v=.583*np.sin(1.73*x+1.218*y)+.357*np.cos(1.451*y-.771*x)+.39*np.sin(2.58*x-1.185*y)
 p=step(.91,2.68,r)*(.3*v+.081*np.sin(4.77*x-3.34*y)-.058*path)
 p+=.179*step(2.3,6.8,r)+.792*step(3.7,12,r)+.657*step(2.364,6.36,y)*(.6+.4*np.cos(1.79*x))
 p+=step(4.3,8.2,r)*(.436*np.sin(.717*y+.937*x)-.391*np.cos(.418*y+.317*x))
 p+=step(8.1,14.,r)*(.91*np.sin(.371*y+.137*x)-.74*np.cos(.218*y+.317*x))
 p=p*(1.-path*.876*step(2.,5.,-x))+.0046*np.sin(7.427*x+3.771*y)+.0043*np.cos(1.318*x-9.24*y)
 p+=step(.64,1.2,r)*(.016*np.sin(9.38*x-11.75*y)+.021*np.cos(14.613*x+8.17*y))
 return -.012+p
def site(x,y,h=0):return V([x,y,relief(x,y)+h])
def ssites(x,y,h=0):return np.stack([x,y,relief(x,y)+h],axis=-1)
def mosaic(g,p,r,c,k=52,q=1.,rot=I,n=12,m=8):
 P=sphgrid(n,m).copy()
 D=P*(1.+.089*np.sin(5.3*P[:,:,0]+7.113*P[:,:,1]+1.312*P[:,:,2]+q)+.06*np.cos(P[:,:,2]*11.82+4.9*P[:,:,0]-q))[:,:,None]
 D[:,:,2]=np.sign(D[:,:,2])*np.abs(D[:,:,2])**.775
 D*=V(r)
 v=D@rot.T+p
 shade=.716+.237*P[:,:,2]+.092*np.cos(q+P[:,:,1]*6.14+P[:,:,2]*6.173)
 C=(rgb(c) if isinstance(c,str) else c)*shade[...,None]
 g.grid(v,C,k)
def terrain(g):
 start(g,'林地 / 苔藓与土径',GLADE,'forest')
 mesh=np.r_[np.linspace(-39,-7.,33,endpoint=False),np.linspace(-7.,7.,167,endpoint=False),np.linspace(7.,39.,34)]
 x,y=np.meshgrid(mesh,mesh)
 P=ssites(x,y)
 D=np.hypot(x,y)
 value=.62+.201*np.sin(x*4.971+y*2.91)+.143*np.sin(y*7.97+x*2.36)+.147*np.sin(y*1.18-x*3.65)+.17*np.cos(x*.712+y*.843)
 col=paint(rgb('30544b'),rgb('acb04f'),value)
 g.grid(P,col,51,False)
 # damp earth worn smooth where people sit, thinning along a winding footpath
 x1=np.linspace(-13.,1.19,204)
 ph=np.linspace(-1.,1.,32)
 w=.471+.14*np.sin(3.*x1)+.061*np.sin(11*x1)+.011*np.cos(7.53*x1)
 w+=.227*step(-2.,-.3,x1)
 w*=step(1.194,.62,x1)**.5
 yy=.493*np.sin(x1*1.24)*step(-.7,-2.,x1)
 xx=np.broadcast_to(x1,(len(ph),len(x1)))
 y1=yy+ph[:,None]*w
 f=np.sin(7.8*xx+11.*y1)+.67*np.sin(21.3*xx-6.232*y1)
 P=ssites(xx,y1,.007+.0043*f-.021*ph[:,None]**8)
 C=paint(rgb('886042'),rgb('604735'),.49+.251*f)
 g.grid(P,C,52,False)
 rng=random_(282)
 for j in range(390):
  a=rng.uniform(0,pi*2);d=rng.uniform(1.317,9.3)
  sc=rng.uniform(.136,.731)*(.38+.62*step(1.,3.8,d));x,y=np.cos(a)*d,np.sin(a)*d
  p=site(x,y,-.12*sc)
  if abs(p[1])<1 and x<0:continue
  c=paint(rgb('657674'),rgb('797665'),rng.uniform(-.3,1.13))
  rot=rz(a+rng.uniform(-1,1))@ry(rng.uniform(-.436,.364));size=V([1.28,.814,rng.uniform(.375,.88)])*sc
  mosaic(g,p,size,c,52,j,rot)
  if j%3:mosaic(g,p+Z*sc*.149,size*V([.973,.963,.914]),rng.choice(['6d8a44','5f7635','618235','5d7054']),51,j,rot)
 for j in range(745):
  a=rng.uniform(0,pi*2);d=rng.uniform(.16,2.86)
  p=site(cos(a)*d,sin(a)*d)
  sc=rng.exponential(.0094)+.004
  mosaic(g,p,sc*V(1.35,.961,.71),tone('736b57',.613+.731*rng.random()),52,j,rz(a*3.835),n=6,m=4)
def branch(g,p,r,seed,style='6d5039',div=15,tex=1.1,k=50,ring=.069,s=0.):
 twist(g,p,r,style,k,n=div,q=max(6,2*len(p)),tex=tex,rib=ring,wave=1.36+s,rng=seed)
def chestnut(g,rng,p,r,high,lod,top):
 ra=rng.uniform;sp=ra(.1,6.18)
 d=circle(sp);v=circle(sp+pi/2)
 lean=(ra(.291,1.083)*d-ra(.011,1.421)*v)*min(high*.197,r+.82)
 stem=V([p-Z*2.1*r,p-Z*.15*r,p+Z*.967*r,p+Z*r*1.68+r*.148*d,p+Z*(.34*high)+lean*.296-d*.52*r,p+Z*(high*.684)+lean*.734+d*.488*r,p+Z*high+lean])
 cc=rng.choice(['5f4332','79523a','7a5942','54413d','675446','916442'])
 rr=r*V([1.457,1.373,1.063,1.,.863,.661,.478])
 branch(g,stem,rr,sp,cc,34 if lod==0 else 15 if lod==1 else 9,.971 if r<1.2 else .679)
 if lod<2:
  for j in range(8 if lod==0 else 4):
   a=sp+(2*pi/(8 if lod==0 else 4))*j;d=circle(a);v=circle(a+.5*pi)
   q=ra(.146,.524)
   path=stem+d*rr[:,None]*(.927+.036*np.sin(sp+j))
   path+=np.sin(np.arange(len(stem))*.46+j)[:,None]*v*r*q
   branch(g,path,rr*(.197+.051*sin(2.76*j)),a,'67432f',9,1.782,ring=.12)
  for j in range(7 if lod==0 else 3):
   a=sp+(2*pi/(7 if lod==0 else 3))*j;d=circle(a);v=circle(a+.5*pi)
   R=r*ra(1.7,3.65)
   tip=p+d*R+v*ra(-.161,.277)*R;end=site(tip[0],tip[1],-.349*r)
   if np.linalg.norm(tip[:2])<1.32:continue
   cps=V([p+Z*1.973*r+d*.49*r,p+Z*1.116*r+d*.782*r,p+Z*.49*r+d*1.01*r,mix(p,end,.545)+Z*r*.384+v*.228*r,mix(p,end,.705)+Z*r*.31-v*.302*r,end])
   branch(g,cps,r*V([.23,.397,.512,.489,.277,.024]),sp*j,cc,14 if lod==0 else 8,1.12)
  for j in range(3 if lod==1 else 6):
   phi=sp+j*2.38;v=circle(phi)
   node=stem[4 if j%3==0 else 5];h=ra(.651,1.41)
   q=node+v*r*h*3.13+Z*r*1.374
   path=V([node,node+.516*v*r-Z*r*.263,node+1.352*v*r+Z*r*.27,q,q+v*r*.597+Z*r*1.34,q+v*r*1.82+Z*2.12*r])
   branch(g,path,r*V([.359,.325,.291,.186,.123,.033]),sp*j,cc,12 if lod==0 else 9)
   top.append((path[-1],r*1.621+.46))
  if lod==0:
   for j in range(6):
    phi=sp+j*1.055
    q=p+circle(phi)*r*1.177+Z*ra(3.41,6.53)
    climbing(g,q,phi,ra(1.62,3.38),.224,351+j*31+int(sp*822),ra(.92,1.91))
 return stem
def grove(g):
 start(g,'林地 / 古木与落根',GLADE,'forest',1)
 rng=random_(1917);ra=rng.uniform
 tips=[]
 for j,(x,y,r,h) in enumerate([(-3.87,2.84,1.21,12.),(3.12,3.016,.913,13.),(1.45,5.18,1.232,14.),(-1.68,5.347,.603,10.),(-4.692,-2.716,.68,14.),(4.47,-2.891,.955,11.),(4.32,.066,.856,13.),(-7.62,1.592,.61,11.)]):
  chestnut(g,rng,site(x,y),r,h,0,tips)
 for j in range(189):
  a=ra(0,6.283);d=ra(8.326,30.5);x,y=d*cos(a),d*sin(a)
  r=ra(.223,.869)*(1.+step(12.,29.,d))
  chestnut(g,rng,site(x,y),r,ra(9.,24.),1 if d<12. else 2,tips)
 start(g,'林地 / 诺达希尔的根须',GLADE,'forest')
 # low winding roots of the world tree
 for j,cps in enumerate([[(3.81,3.28,2.3),(2.83,2.56,1.47),(2.29,2.08,1.2),(1.54,1.78,.873),(.78,1.44,.643),(-.07,1.69,.312),(-.671,1.39,.211),(-1.39,.838,-.19)],[(-4.33,3.,3.27),(-3.297,2.161,2.),(-2.279,2.644,1.371),(-1.491,2.94,1.311),(-.691,2.764,1.154),(-.37,2.086,.889),(-.19,1.652,.254),(-.13,.993,-.08)],[(4.54,.131,1.19),(3.316,-.151,1.031),(2.456,.219,.699),(1.98,.621,.421),(1.598,.411,.371),(1.412,-.236,.182),(1.403,-.619,.117),(1.335,-1.19,-.07)],[(-4.448,2.83,1.975),(-3.026,2.269,1.853),(-2.676,1.603,1.29),(-2.71,1.221,.717),(-2.399,1.03,.549),(-1.476,1.086,.337),(-1.16,.729,.247),(-.616,.383,-.103)]]):
  Q=V(cps)+V(0,.556,-.166);R=V([.66,.559,.459,.37,.293,.212,.147,.035])*(.86 if j>1 else 1.17)
  twist(g,Q,R,'684938',50,33,44,tex=1.46,rng=j)
  for i in range(7):
   a=2*pi*i/7;th=a+np.arange(8)*.52
   normal=unit(np.cross(np.gradient(Q,axis=0),Z))
   B=Q+R[:,None]*(np.cos(th)[:,None]*normal+np.sin(th)[:,None]*Z)*.959
   if i%4==0:twist(g,B,R*.169,'768546',51,9,23,rng=j+1.246*i)
   else:twist(g,B,R*(.0803+.087*sin(i*.813)**2),'796045',50,9,24,rng=i+j,tex=1.42)
 return tips
def tuft(g,rng,p,scale,color,n=9,blades=14):
 u=rng.random
 phi=6.283*u()
 base=[];tip=[];width=[];colors=[]
 for j in range(n):
  a=phi+j*2*pi*.61803
  d=circle(a);v=circle(a+pi/2)
  l=scale*(.57+.487*u());en=.626+u()*.375
  t=np.linspace(.0,1.,blades)
  Q=p+Z*(l*t*(1.-.88*t)*en*2.19)[:,None]+d*(l*t*(.294+.698*t))[:,None]+v*(l*.078*np.sin(6.283*t+j))[:,None]
  g.tube(Q,np.linspace(.0072,.0011,len(Q))*scale,'849548',55,n=4)
  q=unit(np.gradient(Q,axis=0))
  for s in (1,-1):
   st=t[2:];sz=(.051+.942*np.sin(3.7*st**.741-.752)**.84)*l
   bases=Q[2:]+q[2:]*.016*s
   D=q[2:]*(.132*sz+.047*l)[:,None]+v*(s*.26*sz)[:,None]+Z*(l*rng.uniform(-.061,.057,len(st)))[:,None]
   base.extend(bases);tip.extend(D);width.extend(.047*sz);colors.extend(rgb(color)*(.637+st*.634+rng.normal(0,.114,len(st)))[:,None])
 leaflets(g,base,tip,width,colors)
def carpets(g):
 start(g,'林地 / 凤尾蕨与夏草',GLADE,'forest')
 rng=random_(7718);u=rng.random
 n=13600
 theta=u(n)*2*pi
 d=1.14+u(n)**1.63*6.612
 x,y=d*np.cos(theta),d*np.sin(theta)
 P=ssites(x,y,-.031)
 clear=(step(.371,.864,abs(y-.376*np.sin(1.315*x)))+step(.452,1.632,x))>.61
 P=P[clear];n=len(P)
 # Broadleaf grass: fan shaped groups with variable open silhouettes
 h=rng.uniform(.048,.329,(n,1))*(.48+.52*step(1.1,2.93,np.linalg.norm(P[:,:2],axis=1)))[:,None]
 for i in range(2):
  a=2*pi*u((n,1))
  D=h*np.concatenate([np.cos(a),np.sin(a),.444+.763*u((n,1))],1)
  W=h*(.033+.151*u((n,1)))
  col=paint(rgb('244738'),rgb('a9b653'),u(n)**1.26)*(.81+.259*u((n,1)))
  leaflets(g,P,D,W,col)
 for i in range(117):
  a=2*pi*u();d=1.297+u()**1.361*4.027;p=site(cos(a)*d,sin(a)*d,.018)
  if abs(p[1])<.841 and p[0]<0:continue
  tuft(g,rng,p,rng.uniform(.199,.714),rng.choice(['2d7152','447e52','89a147','5d873c','46815c']),n=7,blades=11)
 # yellow, blue and white woodland flowers, sparsely clustered
 start(g,'林地 / 散落的花',GLADE,'forest')
 for j in range(99):
  a=u()*2*pi;d=rng.uniform(1.,5.221)
  x,y=cos(a)*d,sin(a)*d
  if abs(y)<.5 and x<0:continue
  col=rng.choice(['fff1ca','c1bbfb','db8d69','d3b0d6','ffda7e'])
  for i in range(rng.integers(3,8)):
   p=site(x+rng.normal()*.164,y+rng.normal()*.164)
   q=p+Z*rng.uniform(.093,.39)+circle(a+i*1.37)*.061
   g.tube([p,mix(p,q,.5)+X*.021,q],[.004,.003,.002],'425d38',55,n=4)
   orb(g,q,(.011,.011,.007),'de9a26',3,n=6,m=4)
   offs=np.arange(5)*1.2566+i*3.629;R=rz(i)@ry(.941*cos(j*1.511))
   side=np.stack([np.cos(offs),np.sin(offs),np.full(5,.27)],1)@R.T
   leaflets(g,[q]*5,side*rng.uniform(.026,.054),[.015]*5,col,R[:,2],55)
 # Leaf litter near the edge of the cleared patch
 n=600;ang=u(n)*pi*2;D=.297+u(n)*3.3
 P=ssites(np.cos(ang)*D,np.sin(ang)*D,.012)
 v=ang*23.384
 tips=np.stack([np.sin(v),np.cos(v),u(n)*.197],axis=-1)*rng.uniform(.036,.113,(n,1))
 c=paint(rgb('805037'),rgb('d5b355'),u(n))
 leaflets(g,P,tips,rng.uniform(.011,.036,n),c,k=25)
def skycrown(g,tips):
 start(g,'林地 / 林冠与远叶',GLADE,'forest',1)
 rng=random_(413)
 for i,(p,scale) in enumerate(tips):
  n=128 if i<52 else 60
  c=paint(rgb('214f45'),rgb('b8b95f'),rng.uniform(.08,.84))
  for k in range(2 if i<52 else 1):
   loc=p+rng.normal(0.,.486,3)*scale
   Q=rng.normal(size=(n,3));Q=unit(Q)*np.cbrt(rng.random((n,1)))*scale
   Q[:,2]*=.486
   D=unit(Q+rng.normal(size=(n,3))*.496)*rng.uniform(.166,.672,(n,1))
   D[:,2]-=.108
   leaflets(g,loc+Q,D,rng.uniform(.067,.251,n),c*(.633+.59*rng.random((n,1))),k=66)
 for i in range(30):
  a=2*pi*rng.random();d=rng.uniform(3.9,11.21)
  p=site(d*cos(a),d*sin(a),rng.uniform(2.67,5.4))
  h=circle(a+pi*.5);v=circle(a)
  path=p+V([d*h+Z*z+v*y for d,z,y in [(0,0,.0),(.45,.16,.09),(.88,.37,.14),(1.84,.43,.32),(2.5,.553,-.07),(3.7,.531,-.16)]])-1.02*h
  branch(g,path,[.073,.08,.069,.043,.027,.004],i,'5d452e',9)
  for k in range(8):
   t=rng.uniform(1.2,4.88)
   q=samples(path,48)[int(t*9)]
   end=q+h*rng.uniform(.277,.661)+Z*rng.uniform(.0,.486)+v*rng.uniform(-.6,.49)
   g.tube([q,(q+end)/2+Z*.094,end],[.027,.016,.002],'664332',50,n=5)
   locations=rng.uniform(0.,1.,(57,1))
   start0=q+(end-q)*locations+Z*.284*locations*(1.-locations)+rng.normal(size=(57,3))*.103
   vec=rng.normal(size=(57,3))*.142-h*.129-Z*.103
   col=paint(rgb('436e4e'),rgb('bcbb5c'),rng.random(57))
   leaflets(g,start0,vec,rng.uniform(.042,.134,57),col)
def buildForest(ao=0):
 g=Skin();terrain(g);tips=grove(g);carpets(g);skycrown(g,tips)
 finalize(g,'grass',ao=ao,scale=.923,strength=.772)
if __name__=='__main__':
 buildForest(int(sys.argv[1]) if len(sys.argv)>1 else 0)
 collect('glade',['wardrobe','grass'])
