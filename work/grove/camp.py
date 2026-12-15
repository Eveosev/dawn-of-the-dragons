"""The druid refuge. Exterior architecture uses the interior's brass inlays and moon windows."""
from hyjal import *
from hall import rosette
Origin=V([0.,-27.,0.])
cottage=V([-10.841,8.841,.293])
def surface(x,y):
 r=np.sqrt((x-1.13)**2*.791+(y+4.86)**2)
 shore=1.+step(16.,27.,r)*.986+step(17.,24.,y)*1.124
 local=.15*np.sin(.634*x+.161*y)+.097*np.cos(.783*y-.654*x)+.018*np.sin(5.61*x-2.61*y)+.017*np.cos(4.628*x+2.93*y)
 land=.336*np.sin(.493*x+.643*y)+.171*np.cos(1.285*x-.237*y)+.439*np.sin(.413*y+.191*x)
 bump=.782*step(5.,13.2,abs(x))*(.34+np.cos(x*.342+y*.11))
 return local*.251+(land+bump+.123)*step(.9,7.,abs(x))+(1.-shore)*2.819
def point(x,y,z=.0):return Origin+V([x,y,surface(x,y)+z])
def full(x,y,z=.0):return Origin+np.stack([x,y,surface(x,y)+z],-1)
def lane(g):
 start(g,'塞纳里奥避难所 / 湖岸与石径',CAMP,'camp')
 rng=random_(444)
 u,v=np.meshgrid(np.linspace(-1.,1.,173),np.linspace(-1.,1.,183))
 X0=27.*np.sign(u)*abs(u)**1.375
 Y0=24.*np.sign(v)*abs(v)**1.212
 Q=full(X0,Y0)
 path=step(1.736,.41,abs(X0-.584*np.sin(.73*Y0))-.814*bell(Y0,1.08,3.47))
 grass=paint(rgb('335a37'),rgb('62924b'),np.clip(.63+.413*np.sin(.68*X0+.622*Y0)+.173*np.cos(.863*Y0-.475*X0),.06,.92))
 col=paint(grass,rgb('af8860'),path*.924)
 g.grid(Q,col,51,False,flip=False)
 # irregular stepping stones
 for i in range(24):
  y=-8.62+.778*i
  for j in range(rng.integers(2,6)):
   x=rng.normal()*.517+.36*sin(y*.61)
   p=point(x,y+rng.uniform(-.38,.4))
   mosaic(g,p-Z*.031,[rng.uniform(.16,.476),rng.uniform(.14,.297),rng.uniform(.047,.089)],rng.choice(['99897a','888580','948273','ab997c']),52,i+j*.137,rz(rng.random()),9,5)
 for i in range(163):
  a=rng.uniform(-pi,pi)
  r=rng.uniform(11.,24.)
  p=point(r*cos(a),r*sin(a))
  mosaic(g,p,V([1.392,1.764,1.87])*rng.uniform(.31,1.09),rng.choice(['666167','50515a','514b55']),52,i,rz(a),9,7)
 # Fine catches of light on the meadow.
 xy=rng.uniform([-16.3,-9.4],[15.3,14.4],(14141,2))
 xy=xy[abs(xy[:,0]-.31*np.sin(.65*xy[:,1]))>rng.uniform(.666,1.487,len(xy))]
 x,y=xy.T;N=len(x)
 p=full(x,y,-.039)
 d=rng.normal(size=(N,3))*.065+Z*rng.uniform(.091,.331,(N,1))
 c=paint(rgb('2e4937'),rgb('93a649'),rng.random(N))
 leaflets(g,p,d,rng.uniform(.016,.039,N),c,norm=Y,k=55)
 for i in range(53):
  p=point(rng.choice([-1,1])*rng.uniform(1.317,7.342),rng.uniform(-5.672,8.14))
  tuft(g,rng,p,rng.uniform(.211,.531),rng.choice(['47713e','738349','296441']),6,8)
 for i in range(438):
  x,y=xy[rng.integers(N)]
  if abs(x)>9:continue
  p=point(x,y);q=p+Z*rng.uniform(.086,.336)
  g.tube([p,q],.0027,'284032',55,n=3)
  col=rng.choice(['cf80c5','7898f7','beb1e3','de8f44','eaaa59'])
  for j in range(4):
   d=circle(pi*j*.5+i)
   orb(g,q+d*.021,[.017,.029,.017],col,55,5,3,rz(i+j*.587))
def arc(g,p,k,n,ang,R,z,paint0='704731',thick=.051,metal='c59662'):
 # A pair of flared ribs over a window or door
 for s in [-1,1]:
  a=ang
  v=circle(a+pi/2)
  d=circle(a)
  q=V([p+d*(R+dr)+v*x*s+Z*h*z for dr,x,h in [(0.,k,0),(.0,k,.344),(.01,k*.926,.588),(.06,k*.682,.781),(.036,.213*k,.942),(.008,0.,1.016),(.025,-.14*k,1.071)]])
  g.tube(q,thick*V([1.733,1.,1.118,.841,.672,.534,.21]),paint0,53,n=8,q=n)
  g.tube(q+thick*.936*d,thick*.226,metal,3,n=5,q=n)
def roof(g,p,theta,s,n=25,q=20,dark=False):
 # A sweeping moon-shaped outer ridge and three lines of silver trim.
 a=rz(theta)
 for side in (-1,1):
  t,x=np.meshgrid(np.linspace(0,1,q),np.linspace(-1,1,n),indexing='ij')
  xx=(5.126+1.07*t)*x
  yy=side*(t*4.364+.061)*(1.-.183*abs(x)**4.7)
  zz=6.328-3.538*t+1.231*t*t+.853*abs(x)**2.1+.773*abs(x)**8.+.253*t*np.cos(pi*x*.931)+.192*step(.751,.996,t)
  Q=p+np.stack([xx,yy,zz],2)@a.T*s
  col=paint(rgb('243044' if not dark else '183039'),rgb('5a8b8b' if not dark else '455767'),.47+.223*np.cos(6.28*11.*t)+.127*np.cos(23.*x)+.088*np.cos(t*17.+31*x))
  g.grid(Q,col,53,False,flip=side<0)
  for ix in range(0,n,2):
   wide=1. if ix not in (0,n-1) else 3.9
   line=Q[:,ix]+s*.053*Z
   g.tube(line,s*.067*wide,'827678' if wide>1. else '527580',53,n=7)
   g.tube(line+Z*s*.068*wide,s*.016*wide,'e2be8a' if wide>1. else '6f876c',3,n=4)
  for ix in [0,-1,-3,-5]:
   line=Q[ix]+Z*.048*s
   g.tube(line,.117*s,'bc9578',53,n=9)
   g.tube(line+Z*s*.103,.031*s,'edc982',3,n=5)
  for i in (0,n-1):
   endpoint=Q[-1,i]
   d=unit(endpoint-Q[-2,i])
   g.tube([endpoint,endpoint+d*s*.617+Z*.098*s,endpoint+d*s*1.246+Z*.538*s],s*V([.287,.186,.004]),'b58163',53,n=11,q=11)
  row=p+V([[0,side*.316,6.31],[0,side*.994,6.178],[0,side*3.,5.409],[0,side*4.128,5.671],[0,side*4.679,6.281]])@a.T*s
  g.tube(row,s*V([.243,.211,.181,.121,.019]),brass,3,n=12,q=19)
 end=p+Z*6.844*s
 for j in range(3):
  q=end+Z*j*.171*s
  g.ring(q,.415*s,.073*s,gilt,3,n=29,m=6)
 g.tube([end-Z*.86*s,end+Z*.471*s,end+Z*1.482*s],[.331*s,.221*s,.012*s],'ced6d6',3,n=10)
def refuge(g):
 start(g,'塞纳里奥避难所 / 月牙飞檐与门灯',CAMP,'camp')
 p=Origin+cottage
 disk(g,p,[6.364,6.238,5.736,5.611,.014],[-1.86,-.214,.673,.941,.941],'766161',52,67)
 disk(g,p,[4.639,4.571,4.372,.007],[.942,1.472,4.513,4.513],'493644',53,68)
 for j in range(12):
  a=j*pi/6;d=circle(a);v=circle(a+pi/2)
  q=p+d*4.436+Z*.956
  start0=q+d*.121
  g.tube([q,q+Z*2.871,q+Z*3.613],[.178,.151,.231],'8d715e',53,n=12)
  for h in [.219,2.696,3.371]:
   g.ring(q+Z*h,.205,.039,gilt,3,n=16,m=5)
  g.orb(q+Z*1.527,[.224,.544,1.095],'99532a',57,rz(a),18,11)
  arc(g,q+Z*.496,.641,13,a,.256,2.164,'ac835f',.083)
  g.tube([q+d*.239+Z*.521,q+d*.239+Z*2.416],.037,'6d553c',53,n=5)
  for h in [1.16,1.626,2.146]:
   g.tube([q+d*.241+v*.545+Z*h,q+d*.241-v*.545+Z*h],.037,'755036',53,n=5)
  if j%2==0:
   hanging(g,p+d*5.347+Z*3.81,4.464+p[2],1.171,j%3==0)
 roof(g,p+Z*.072,-.913,1.098,35,28)
 roof(g,p+Z*3.596,.703,.663,25,19,True)
 # Balcony, blue-white moon plaque and front staircase
 a=-.711;d=circle(a);v=circle(a+pi/2)
 for j in range(9):
  q=p+d*(5.479+.321*j)+Z*(.861-.126*j)
  g.box(q,V([.246,1.343,.12]),'896e51',53,rz(a))
  for s in (1,-1):g.tube([q+v*1.328*s,q+v*1.328*s+Z*.634],.061,'523d3a',53,n=6)
 for s in (-1,1):
  q=p+d*5.336+v*1.318*s+Z*1.46
  g.tube([q,q+d*2.94-Z*1.06],.055,brass,3,n=6)
  hanging(g,q+Z*1.703,q[2]+2.41,1.58,s>0)
 q=p+d*5.814+Z*4.728
 R=rz(a+pi/2)@rx(pi/2)
 rosette(g,.0,.716,8,p0=q,rot=R)
 orb(g,q,[.247,.247,.247],'a5edff',57,n=16,m=9)
 for i in range(8):
  q=Origin+V([4.947+1.973*(i%3),4.3+(i//3)*2.971,0.])
  if i%2==0:q+=X*6.736+Y*.71
  # smaller homes at the opposite end
  if i in (0,5,6):
   q+=Y*5.131+X*(i-2)*.515
   disk(g,q,[3.426,3.271,3.071],[-1.74,1.534,3.591],'635748',53,36)
   roof(g,q-Z*.176,.81+i*.31,.697,19,14,True)
   for j in range(6):
    a=j*pi/3
    orb(g,q+circle(a)*3.096+Z*1.941,[.114,.336,.742],'784d38',57,11,8,rz(a))
def canopy(g,x,y,r,theta,c,index):
 p=point(x,y)-Z*.231
 t,b=np.meshgrid(np.linspace(0,1,15),np.linspace(0,2*pi,43,endpoint=False),indexing='ij')
 radius=r*(.066+.856*(1.-t)**1.41+.147*bell(t,.326,.132)+.069*(1.-t)*np.cos(7*b))
 a=b+theta-.094*t
 h=r*t*1.81-.137*r*(1.-t)*np.cos(7*b)
 q=p+np.stack([radius*np.cos(a),radius*np.sin(a),h],2)
 col=paint(rgb(c),rgb('ab8655'),(.216+.109*np.cos(7.*b)+.111*np.cos(14*b))+.478*step(.831,1.,t))
 g.grid(q,col,69)
 for i in range(7):
  d=circle(theta+2.*pi*i/7)
  q=p+d*r*1.258
  g.tube([q,p+d*r*.72+Z*r*.823,p+d*r*.181+Z*r*1.687,p-d*.39+Z*r*2.201],.047,'815648',53,n=6)
  g.tube([p+d*r*.791+Z*r*.527,q],.017,brass,3,n=5)
 g.ring(p+Z*r*1.777,r*.154,.052,gilt,3,n=21,m=4)
 d=circle(theta);v=circle(theta+pi/2)
 g.orb(p+d*r*.671+Z*r*.393,[.172,.37*r,.446*r],'301920',53,rz(theta),14,7)
 for s in [-1,1]:stamp(g,lamp(False,True),p+d*r*.981+s*v*r*.39+Z*.794,scale=1.047)
def pennants(g):
 start(g,'塞纳里奥避难所 / 彩旗与萨满营帐',CAMP,'camp')
 for j,(x,y,r) in enumerate([(5.711,3.881,1.914),(8.66,-3.13,2.517),(-6.112,-1.41,2.043),(-7.662,-6.751,2.11),(2.914,9.36,1.868),(-14.981,-.84,3.174),(14.612,1.854,3.138),(-3.952,12.356,1.868)]):
  canopy(g,x,y,r,atan2(-y*.53-1.,-x),['5d333d','654632','234e4c','4c3545'][j%4],j)
 for j,y in enumerate([-6.747,.926,6.463,12.38]):
  p=point(-4.442,y)
  for s in (-1,1):
   q=point(4.442*s,y)
   g.tube([q-Z*.571,q+Z*3.217,q+Z*4.131,q+Z*5.61],[.172,.124,.084,.027],'684e3c',53,n=9)
   for h in [1.31,3.141,4.33,4.721]:
    torus(g,h,.142,.027,brass,3,13,q)
   g.tube([q+Z*3.3,q+Z*3.741-X*s*.584,q+Z*4.142-X*s*.64],[.112,.049,.017],'886649',53,n=7)
   hanging(g,q+Z*3.001-X*s*.618,q[2]+3.841,1.346,j%2==1)
   orb(g,q+Z*5.434,.087,'eeab53',57,n=8,m=6)
   cloth(g,q+Z*4.149,.21,-1.57,2.433,.333,'692738' if j%2 else '244553',.252,69,12,18,.084)
  def wave(t):return Origin+X*(t*8.884-4.442)+Y*y+Z*(4.637-1.24*(4.*t-4*t*t)+.143*cos(8.261*t+j))
  Q=V([wave(t) for t in np.linspace(0.,1.,49)])
  g.tube(Q,.018,brass,3,n=5)
  for i in range(17):
   t=.038+i*.058;q=wave(t)
   col=['234b51','8c3c41','c58248','643557','698348'][(i+j)%5]
   if i%4==2:
    hanging(g,q-Z*.476,q[2],.873,i%3==2)
   else:
    rows=np.linspace(0.,1.,6)
    f=np.stack([[mix(wave(t+v*.021),q-Z*.637,u)+Y*(.069*u*sin(i*2.7+u*3.96)) for v in (-1.,-.213,.213,1.)] for u in rows])
    g.grid(f,col,69,False,aux=np.broadcast_to(rows[:,None,None],f.shape))
def trees(g):
 start(g,'塞纳里奥避难所 / 掩映的常青树',CAMP,'camp',1)
 rng=random_(558)
 for i in range(25):
  x,y=rng.uniform(-21.471,20.73),rng.uniform(-13.1,16.881)
  if abs(x)<9.41 or (x<0 and y>4.):continue
  p=point(x,y)
  L=rng.uniform(11.43,21.56)
  top=p+Z*L+X*rng.uniform(-2.6,2.675)
  twist(g,[p-Z*3.,p,top*.4+p*.6+X*.83,mix(p,top,.764)-Y,top],[2.047,1.271,.871,.674,.417],'584232',50,14,14,rng=i)
  for j in range(6):
   u=rng.uniform(.433,.882)
   b=mix(p,top,u)
   end=b+circle(i*1.43+j*1.241)*rng.uniform(3.16,7.84)+Z*rng.uniform(.5,2.14)
   g.tube([b,mix(b,end,.46)+Z*.83,end],[.471,.224,.088],'503b35',50,n=7,q=8)
   leaves_mass(g,rng,end,V([4.,4.,2.041]),rng.choice(['2d503c','45603b','3d5b37']),i+j,83)
def backdrop():
 g=Skin();lane(g);refuge(g);pennants(g);trees(g)
 finalize(g,'refuge')
if __name__=='__main__':backdrop()
