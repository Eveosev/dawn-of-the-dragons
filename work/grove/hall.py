from ornament import *
origin=V(0,0,0)
foundation=V(0,0,.0)
tableH=.944
hourcenter=V([-.713,-.25,tableH])
def pillar():
 g=part()
 path=V([[5.22,0,-.092],[5.156,0,.19],[5.051,0,.516],[4.969,0,1.09],[4.973,0,1.86],[4.999,0,2.26],[5.116,0,3.18],[5.017,0,3.659],[4.841,0,4.041],[4.21,0,4.893],[3.53,0,5.36],[2.56,0,5.741],[1.211,0,6.335],[.076,0,7.034]])
 width=V([.517,.436,.368,.253,.221,.202,.247,.245,.193,.176,.113,.122,.082,.01])
 twist(g,path,width,'94654f',50,n=35,q=61,rib=.072,tex=1.36)
 for j,s in enumerate([-.94,.976,-.163]):
  points=path.copy();points[:,1]+=s*width*(1.13+.184*np.sin(path[:,2]*2.282))
  points[:,0]-=width*sqrt(1.-s*s)
  g.tube(points,width*.185,'483240',53,n=9,q=42)
  points[:,0]-=width*.141
  g.tube(points,width*.047,'c28e57',3,n=6,q=47)
 for h,i in [(.516,2),(2.26,5),(3.18,6)]:
  for d,u,r,c in [(0,1.,.041,brass),(-.077,1.,.018,gilt),(.069,1.052,.026,dusk)]:
   torus(g,h+d,width[i]*(1.14 if i>2 else 1.21)*u,r,c,3 if c!=dusk else 53,32,V(path[i][0],0,0))
 # double pointed arches joining neighboring pillars
 for sign in [-1,1]:
  p=V([[5.,.117,1.183],[5.036,.217,1.876],[5.083,.237,2.341],[5.104,.396,2.966],[5.069,.596,3.367],[4.961,.932,3.756],[4.899,1.21,3.98],[4.876,1.309,4.193]])
  p[:,1]*=sign
  twist(g,p,[.11,.122,.131,.126,.109,.088,.064,.018],wood,53,n=13,q=32,rib=.032,wave=.2)
  g.tube(p-X*.108,.014,brass,3,n=6,q=26)
  p2=p+V([.097,.052*sign,-.153])
  g.tube(p2,.031,'513739',53,n=8,q=24)
  p3=p[[2,3,4,5,6]].copy()
  p3[:,1]=sign*V([.126,.36,.462,.843,1.148])
  p3[:,2]+=V([.13,.437,.448,.445,.241])
  g.tube(p3,[.068,.079,.066,.05,.008],brass,3,n=8,q=16)
  p4=V([[4.74,.072,2.132],[4.69,.183,2.426],[4.683,.32,2.603],[4.687,.519,2.795],[4.723,.483,2.939],[4.726,.331,2.863],[4.718,.401,2.78]])
  p4[:,1]*=sign
  g.tube(p4,[.021,.026,.055,.044,.035,.018,.002],brass,3,n=8,q=28)
  for k in range(6):
   u=k/5
   base=V(4.672,.057*sign,2.158+u*.301);direction=V(-.046,sign*(.21-.069*u),.161+u*.133)
   g.plate(base,direction,-X,.058,.026,patina if k%2==0 else brass,3)
 g.tube([[4.785,0,2.242],[4.548,0,2.807],[4.49,0,3.131],[4.373,0,3.328]],[.05,.071,.029,.005],dusk,53,n=11,q=20)
 g.tube([[4.711,0,2.162],[4.491,0,2.562],[4.351,0,2.896],[4.183,0,2.931]],[.032,.036,.042,.016],brass,3,n=8,q=16)
 hanging(g,[4.188,0,2.307],2.936,1.06)
 return g.arrays()
def rail():
 g=part()
 for z,r,h,c in [(.049,.195,.096,beech),(.172,.17,.064,dusk),(.677,.098,.039,dusk),(.735,.129,.054,wood),(.795,.084,.01,brass)]:
  g.box([5.074,0,z],[r,1.311,h],c,53 if c!=brass else 3)
 for v in [-1.,-.5,0.,.5,1.]:
  g.tube([[5.08,v,.145],[5.107,v,.298],[5.154,v,.461],[5.109,v,.593],[5.08,v,.734]],[.081,.043,.069,.056,.107],wood,53,n=8,q=12)
  orb(g,V([4.997,v,.439]),(.047,.06,.139),brass,3,n=8,m=5)
 for v in [-.75,-.25,.25,.75]:
  g.ring([5.086,v,.437],(.24,.218),.021,'653e37',53,rz(pi/2)@rx(pi/2),n=20,m=6)
 return g.arrays()
def skyeye():
 g=part();O=V([4.871,0,2.818]);R=rz(pi/2)@rx(pi/2)
 for r,k,c,r0 in [(.829,53,dusk,.062),(.763,3,gilt,.011),(.687,3,brass,.008),(.325,53,wine,.036),(.36,3,brass,.009),(.31,3,gilt,.018)]:
  g.ring(O,r,r0,c,k,R,n=66,m=7)
 # crescent in a suspended astronomical astrolabe
 ring=V([[0,-.225,.184],[0,-.249,.0],[0,-.181,-.123],[0,.0,-.201],[0,.181,-.123],[0,.249,.0],[0,.225,.184]])
 g.tube(ring+O,[.002,.026,.033,.036,.033,.026,.002],gilt,3,n=10,q=32)
 orb(g,O+Z*.061,(.03,.073,.087),'f9df9c',6,n=12,m=10)
 for j in range(12):
  a=2*pi*j/12
  d=R@circle(a);h=R@circle(a+.5*pi)
  for s in [-1,1]:
   ps=[O+d*v+h*w*s for v,w in [(.35,0),(.42,.022),(.586,.094),(.655,.061),(.691,.0)]]
   g.tube(ps,[.009,.021,.014,.012,.006],brass if j%3==0 else patina,3,n=6,q=12)
  orb(g,O+d*.721,.021,gilt,3,n=7,m=5)
  g.plate(O+d*.361,d*.239,-X,.061,.012,azure if j%3 else brass,3)
  if j<7:
   g.tube([O+d*.817,O+d*.967,O+d*1.097],[.018,.027,.001],brass,3,n=6)
 for s in (1,-1):
  p=O+Y*s*.638+Z*.522
  g.tube([p,p+Z*.63],.012,brass,3,n=6)
 for j in [-3,-2,-1,0,1,2,3]:
  ang=j*.237
  v=O+R@circle(ang-pi/2)*.831
  h=.375-.034*j*j
  g.tube([v,v-Z*h],.0058,gilt,3,n=4)
  orb(g,v-Z*h,(.014,.028,.067),azure if j else 'f2b257',6 if j==0 else 28,n=7,m=5)
 return g.arrays()
def shell(g):
 start(g,'避难所 / 螺木柱与飞拱',HALL,'hall')
 post=pillar();grate=rail();medal=skyeye()
 for j in range(12):
  a=(j+.5)*pi/6
  stamp(g,post,r=rz(a),shade=.967+.052*cos(1.32*j))
  x=j*pi/6
  if j!=3:stamp(g,grate,r=rz(x))
  if j%3==0 and j!=3:stamp(g,medal,r=rz(x))
  if j%2==0 or j in [1,11]:
   p=cloth(g,Z*4.183,4.833,a,2.883,.318,('203e50' if j%3!=2 else '583348'),.337,69,23,37,.072)
   for s in (0,2,-3,-1):g.tube(p[:,s]-circle(a)*.019,.006,gilt,3,n=4)
  if j%2==0:
   p=circle(x)*4.5+Z*4.418
   climbing(g,p,x,2.073,.217,311+j,.874)
  for k in range(2+(j%3)):
   v=x-.24+.37*k/3
   climbing(g,circle(v)*4.93+Z*4.386,v,1.18+.603*cos(k*4.15+j*3.228),.118,j*9+k,1.08)
 start(g,'避难所 / 穹顶与垂灯',HALL,'hall')
 R=V([5.33,5.27,4.83,4.44,3.85,3.307,2.53,1.834,1.112,.869,.682])
 H=V([3.793,4.364,4.873,5.236,5.481,5.707,6.044,6.513,6.935,7.149,7.39])
 disk(g,origin,R,H,'52373a',53,141)
 for r,h in [(5.067,4.18),(4.648,4.811),(3.731,5.233),(2.51,5.675),(1.11,6.278)]:
  torus(g,h,r,.112,dusk,53,124)
  torus(g,h-.098,r-.036,.023,brass,3,155)
 for i in range(12):
  a=i*2*pi/12
  if i%2==0:hanging(g,circle(a)*2.91+Z*(3.354+.299*cos(i*11.224)),5.571,.92,i%4==0)
  hanging(g,circle(a)*4.197+Z*(3.061+.587*sin(i*2.71)),4.686,.63,i%2==0)
 # scalloped chains
 for i in range(12):
  a=(i+.5)*pi/6
  points=[]
  for v in np.linspace(0,1,22):
   p=circle(a+v*pi/6)*4.627+Z*(3.771-.568*(4*v*(1-v)))
   points.append(p)
  g.tube(points,.009,brass,3,n=5)
  for j in [3,6,9,12,15,18]:
   orb(g,points[j]-Z*.038,(.016,.016,.043),brass,3,n=6,m=4)
   orb(g,points[j]-Z*.1,.017,'eed3a4',6,n=6,m=4)

def baseFloor(g):
 start(g,'避难所 / 星图地板',HALL,'hall')
 deck=part()
 rng=random_(628)
 # The platform is laid in alternating radial boards around a medallion.
 disk(g,origin,[.008,5.47,5.58,5.56,.004],[-.446,-.446,-.236,-.021,-.021],dusk,53,n=144)
 for j in range(84):
  r=5.375;a=j*2*pi/84
  c=paint(rgb('ac8266'),rgb('6b4345'),rng.uniform(.0,1.))
  w=.0748-.001
  p=V([circle(a)*2.16,circle(a+w)*2.16,circle(a+w)*r,circle(a)*r])-Z*.009
  g.mesh(p,[[0,2,1],[0,3,2]],c,53,norm=np.tile(Z,(4,1)),aux=V([[.0,j,1.],[.17,j,1.],[.432,j+2.413,1.],[-.19,j+2.413,1.]]))
  if j%2==0:
   for r1 in [2.27,4.56,4.743]:
    pt=circle(a+.5*w)*r1
    orb(g,pt,[.019,.019,.007],brass,3,n=7,m=4)
 for r,z,h,col,k in [(2.17,.007,.039,dusk,53),(2.113,.008,.011,gilt,3),(2.239,-.004,.012,brass,3),(1.861,.004,.022,brass,3),(1.798,.003,.016,gilt,3),(1.331,.004,.012,gilt,3),(4.374,.006,.014,brass,3),(4.937,.011,.019,brass,3),(4.62,.012,.023,wood,53),(4.765,.012,.012,gilt,3)]:
  torus(g,z,r,h,col,k,156)
 disk(g,origin,[2.143,2.143,.003],[-.024,-.006,-.006],'234849',53,141)
 rosette(g,.002,1.711,num=10)
 for i in range(16):
  a=i*pi/8
  d=circle(a);l=circle(a+pi/2)
  g.plate(d*.94,d*.812,Z,.147,.0065,'774746',53)
  for s in [1,-1]:
   q=V([d*r+l*x*s+Z*.009 for r,x in [(1.25,0.),(1.339,.084),(1.57,.119),(1.72,.068),(1.904,0.),(1.872,-.072),(1.927,-.107),(1.99,-.044),(1.976,0.)]])
   g.tube(q,.0055,brass,3,n=5,q=19)
  g.orb(d*2.046+Z*.007,[.041,.073,.013],'669988',28,rz(a),n=10,m=6)
 # Exit bridge along north-south axis.
 for j in range(31):
  h=5.161+j*.31
  g.box([0,h,-.058],[1.286,.152,.049],tone('986348',.76+rng.uniform(0,.32)),53)
  for s in [-1,1]:
   if j%4==0:
    p=V([s*1.13,h,-.138])
    g.tube([p,p+Z*.832,p+Z*.957],[.095,.061,.096],walnut,53,n=11)
    if j%8==0:stamp(g,lamp(False,True),p+Z*1.061,scale=.61)
   if j<30:g.box([s*1.128,h+.167,.621],[.031,.196,.039],walnut,53)
def pageShape(g,p,r,spin,c='dfbf8f',k=59,q=14):
 a=np.linspace(0,1,q)[:,None];b=np.linspace(0,1,q)[None,:]
 x=(b-.5)*r[0]+np.zeros_like(a)
 y=(a-.5)*r[1]+np.zeros_like(b)
 z=.007*np.sin(10.21*a+.357)*np.cos(1.33*b)+.013*(2.*b-1.)**6+.004*np.sin(a*14.+b*3.143+spin)
 pos=np.stack((x,y,z),axis=2)@rz(spin).T+p
 uv=np.stack([np.broadcast_to(b,x.shape),np.broadcast_to(a,x.shape),np.ones_like(x)],2)
 g.grid(pos,c,k,False,aux=uv)
def table(g):
 start(g,'避难所 / 圆桌与地形图',HALL,'hall')
 # carved, compass-inlaid pedestal
 R=[.113,.562,.618,.613,.521,.422,.337,.347,.248,.232,.293,.308,.517,.824,.917,.934,.937,.91,.904,.842,.006]
 h=[.013,.017,.036,.086,.129,.132,.182,.233,.321,.519,.647,.689,.754,.781,.826,.871,.898,.928,.94,tableH,tableH]
 disk(g,origin,R,h,'ac7051',53,118)
 for r0,z,r in [(.613,.071,.012),(.519,.126,.011),(.342,.227,.019),(.305,.681,.019),(.865,.789,.017),(.929,.885,.009),(.936,.865,.013),(.911,.929,.011),(.82,.947,.006)]:
  torus(g,z,r0,r,brass,3,157)
 for i in range(12):
  th=2*pi*i/12;d=circle(th);side=circle(th+pi/2)
  cp=[(.736,.026),(.594,.087),(.432,.249),(.375,.386),(.364,.526),(.511,.638),(.754,.791)]
  Q=V([d*x+Z*y for x,y in cp])
  twist(g,Q,[.026,.051,.048,.042,.031,.063,.084],wood,53,n=10,q=16,tex=2.8)
  g.tube(Q-.037*d,.0108,brass,3,n=6,q=16)
  for s in [-1,1]:
   P=V([d*x+Z*y+side*s*z for x,y,z in [(.936,.899,.0),(.934,.913,.075),(.928,.872,.128),(.912,.844,.063),(.911,.849,.029)]])
   g.tube(P,.0063,gilt,3,n=6,q=17)
  g.orb(d*.938+Z*.868,[.011,.031,.026],'6fa59c',28,rz(th),n=10,m=6)
 # instruments engraved in the slate top
 h=tableH+.004
 disk(g,origin,[.821,.821,.001],[h-.009,h,h],'487574',58,n=131)
 for r in [.786,.704,.701,.581,.574,.391,.367,.241,.191,.187,.126]:torus(g,h+.002,r,.0039 if r>.31 else .0022,gilt,3,126)
 for i in range(120):
  a=2*pi*i/120
  spoke(g,origin,h+.003,a,.716 if i%5==0 else .748 if i%2==0 else .759,.782,.0022 if i%5==0 else .0013,brass if i%2 else gilt)
  if i%5==0:
   d=circle(a);p=origin+Z*(h+.001)
   for s in [-1,1]:
    v=circle(a+pi/2)*s
    g.tube([p+d*r+v*w for r,w in [(.577,.0),(.623,.021),(.675,.006),(.682,.0)]],.0024,brass,3,n=5)
   g.plate(p+d*.197,d*(.341 if i%10==0 else .226),Z,.0276,.004,brass if i%10 else patina,3)
 # relief terrain on the map, in slivers of green, bronze, and dark stone
 rng=random_(52731)
 for region,(x,y,r,sy) in enumerate([(-.281,.049,.124,.262),(.273,.013,.121,.297),(.002,.313,.174,.117),(-.052,-.222,.164,.117),(.054,.022,.033,.042)]):
  n,m=19,76;v=np.linspace(.001,1.,n)[:,None];u=np.linspace(0,2*pi,m,endpoint=False)[None,:]
  A=v*(1.+.167*np.cos(u*3.151+.214*region)+.094*np.sin(u*9.)+.103*np.sin(u*12.63+region*3.)+.052*np.sin(u*28.21))
  x0=x+r*(np.cos(u)*A+.11*np.sin(v*4.11))
  y0=y+sy*(np.sin(u)*A+.096*np.sin(u*9.)*v)
  mountains=np.maximum(0,.541*np.sin(x0*61+y0*26.5)+.261*np.cos(x0*119.71-y0*142.27)+.194*np.cos(x0*177.44+y0*51.56)+.21*np.sin(u*4.-3.67*v))
  z0=h+.008+.033*(1.-v**.67)*(.4+1.27*mountains)+.00183*rng.normal(size=A.shape)
  p=np.stack([x0,y0,z0],2)
  C=paint(rgb('8e7545'),rgb('d4b67c'),.47*mountains+.29*v)
  g.grid(p,C,52)
  edge=p[-1]
  g.tube(np.vstack([edge,edge[0]]),.0023,gilt,3,n=4)
  for idx in range(3):
   pt=p[rng.integers(3,n-1),rng.integers(0,m)]
   g.tube([pt-Z*.001,pt+Z*.027],.0032,brass,3,n=6)
   orb(g,pt+Z*.031,.0061,'d44e23' if region%2 else '4fc6dd',68,n=7,m=5)
 # Annotated volume, folded letters and a stylus to one side.
 for j in range(3):
  p=V([-.259,-.602,h+.014+j*.004])
  pageShape(g,p,(.351,.248),.031+j*.189,'d9b87e' if j!=2 else 'e2c692')
 for i in range(2):
  A=rz(.671-i*.191)
  p=V([.317,.554,h+.068*i+.047])
  g.box(p,V([.124,.173,.028]),'b2905b',59,A)
  for s in [-1,1]:
   g.box(p+Z*.029*s,[.128,.18,.005],'373240' if i==1 else '4f2e23',24,A)
  g.tube([p+A@V([-.122,-.179,0]),p+A@V([-.122,.179,0])],.033,dusk,24,n=11)
  rosette(g,.036,.074,6,p0=p,rot=A)
 p=V([-.357,-.558,h+.031]);q=p+V([.211,-.146,.0])
 g.tube([p,mix(p,q,.141),mix(p,q,.85),q],[.001,.009,.0051,.0008],gilt,3,n=10)
 # Tiny lights are placed low enough to keep the line of sight between performers.
 for a in [-.596,.286,1.941,2.556]:
  p=circle(a)*.741+Z*h
  disk(g,p,[.061,.059,.047,.031],[.0,.014,.017,.08],brass,3,23)
  stamp(g,lamp(a>1.63,True),p+Z*.111,scale=.307)
def vistas(g):
 start(g,'避难所 / 远林与星灯',HALL,'hall',1)
 rng=random_(2094)
 for i in range(107):
  a=rng.uniform(0,2*pi);r=rng.uniform(7.,29.)
  x,y=cos(a)*r,sin(a)*r
  if y>0 and abs(x)<2.467:continue
  p=circle(a)*r
  R=rng.uniform(.291,1.361)
  Q=p+V([[0,0,-7],[.07,.6,-.88],[-.16,.06,1.57],[.11,-.17,3.97],[.597,.73,5.34],[-.79,.161,8.21],[.462,.96,12.68]])
  twist(g,Q,R*V([1.745,1.14,1.,1.13,.83,.887,.676]),'6a5046',50,n=12,q=14,tex=.68,rng=i)
  for j in range(3):
   c=Q[j+2]
   d=unit(rng.normal(size=3)+Z*1.336)
   c1=c+d*R*4.39
   g.tube([c,mix(c,c1,.676)-Z*.448,c1],[R*.471,R*.192,R*.052],'4e3f43',50,n=8,q=6)
   n=38;pos=rng.normal(size=(n,3))*R*.94*V([1,1,.53])+c1
   v=rng.normal(size=(n,3));v[:,2]*=.37
   leaflets(g,pos,v*.56,rng.uniform(.241,.436,n),rng.choice(['306c5c','528551','316150','354559','654955']),k=66)
  if i%3==0:
   g.tube([p+Z*4.34,p+Z*1.136],.019,brass,3,n=4)
   stamp(g,lamp(i%4==0,True),p+Z*.961,scale=1.45)
 # Bits of the festival glimmer through the trunks far below.
 for i in range(162):
  a=rng.uniform(0,2*pi);p=circle(a)*rng.uniform(7.911,22.72)+Z*rng.uniform(-2.18,.536)
  orb(g,p,rng.uniform(.016,.095),rng.choice(['ffa04b','f48536','fece91','72c5fa']),57,n=7,m=4)
 for i in range(5):
  a=(i*.181-.42)+pi/2;p=circle(a)*17.86+Z*.14
  disk(g,p,[.566,.771,.624,.322,.041],[-1.46,-.337,.049,.617,1.141],'483d58',53,29)
  stamp(g,lamp(i==0,True),p+Z*1.236,scale=.83)

def dial(g):
 O=hourcenter
 start(g,'圆桌 / 时光之沙',HOUR,'dial')
 for end in [0,1]:
  C=O+Z*(.418*end+.013)
  sg=1-2*end
  disk(g,C,[.002,.158,.16,.159,.142,.143,.126,.011],sg*V([0,.0,.014,.026,.029,.041,.046,.046]),'89583d',53,87)
  for r,h,w,c in [(.159,.006,.004,gilt),(.161,.023,.006,brass),(.146,.03,.004,gilt),(.143,.042,.003,brass),(.117,.046,.004,gilt),(.097,.049,.008,brass)]:
   torus(g,sg*h,r,w,c,3,78,C)
  for i in range(36):
   a=i*pi/18
   g.plate(C+circle(a)*.156+Z*.004*sg,Z*.019*sg,circle(a),.009,.005,'e4b76b' if i%3==0 else '403c44',3)
  if end:rosette(g,.005,.107,8,p0=C)
 for n in range(3):
  ang=n*2*pi/3+.326;d=circle(ang);v=circle(ang+pi/2)
  p=O+d*.128
  for sg in [-1,1]:
   q=V([p-Z*.0+Z*(.221+sg*z)+v*x for x,z in [(0.,0),(.003,.059),(.001,.115),(-.004,.139),(-.006,.177)]])
   g.tube(q,[.0064,.0067,.009,.013,.015],brass,3,n=12,q=24)
   v0=V([p+Z*(.221+sg*z)+d*x+v*y for y,x,z in [(0.,0.,.0),(.029,.009,.071),(.041,.004,.131),(.018,.001,.153),(.011,-.005,.142),(.021,-.007,.11)]])
   g.tube(v0,[.002,.0037,.005,.0051,.003,.0002],gilt,3,n=8,q=22)
   for z,sz in [(.018,.0074),(.132,.017),(.166,.015)]:torus(g,sg*z+.221,sz,.003,gilt,3,19,p)
   orb(g,p+Z*sg*.219+Z*.221,[.015,.013,.019],brass,3,n=17,m=8)
  orb(g,p+Z*.221,[.014,.014,.018],'609389',28,n=15,m=9)
 # a two-sheet quartz waist. Fine brass wire continues down the seam.
 start(g,'圆桌 / 石英沙漏',HOUR,'dial',1)
 h=V([.056,.065,.087,.113,.131,.154,.17,.191,.205,.215,.222])
 r=V([.064,.084,.097,.1,.095,.082,.059,.033,.013,.008,.006])
 for s in [-1,1]:
  z=.222+(h-.222)*s
  disk(g,O,r,z,'f4dba1',73,132)
  torus(g,z[0],.082,.003,gilt,3,64,O)
  torus(g,.222+s*.003,.008,.0011,brass,3,42,O)
  for j in range(6):
   a=j*2*pi/6
   path=O+Z*z[:,None]+circle(a)*r[:,None]
   g.tube(path[:5] if j%2 else path,.00068,'cc9e51',3,n=5)
 # two heaps. The top surface is concave, the lower a deposited cone.
 rng=random_(8721)
 g.joint('base',O+Z*.062)
 disk(g,O,[.0,.06,.077,.088,.09,.091,.087,.068,.052,.019,.001],[.062,.062,.065,.078,.083,.087,.095,.108,.124,.143,.155],'ecad49',74,108)
 g.joint('top',O+Z*.222)
 disk(g,O,[.005,.011,.034,.057,.081,.091,.098,.097,.089,.084,.074,.059,.041,.013,.001],[.223,.239,.255,.272,.288,.309,.326,.341,.352,.355,.353,.351,.348,.342,.341],'ecad49',74,108)
 for j in range(19):
  g.joint('rain%02d'%j,O+Z*.21)
  z=.00651*j
  for k in range(rng.integers(7,16)):
   d=rng.uniform(.000391,.00116);p=O+V([rng.normal()*.00182,rng.normal()*.00176,.121+z+rng.uniform(.0,.0065)])
   g.orb(p,[d,d,d*1.92],'ffd88d' if k%3 else 'ffab30',74,n=5,m=4)
 for i in range(19):
  g.joint('jump%02d'%i,O+Z*.121)
  for j in range(4):
   p=O+Z*.147+V(rng.normal(size=3)*[.0019,.0012,.0013])
   orb(g,p,[.001,.001,.001],rng.choice(['efb35c','fad694','e18121']),68,n=5,m=4)
def sand(b,t):
 if not 35.1<t<165.:return b
 amount=smooth(37.,149.,t)
 z=.145+amount*.021
 b['dial.base']=about(hourcenter+Z*.062,I,s=.882+.143*amount)
 b['dial.top']=about(hourcenter+Z*.222,I,s=.98-.754*amount)
 for j in range(19):
  ang=t*(.718+.137*cos(7.24*j))+.34*j
  dt=(t*7.645+j/19)%1.
  z0=.222-.104*(.19*dt+.81*dt*dt)
  b['dial.rain%02d'%j]=mx([.00081*sin(ang),.00072*cos(ang),z0-.121-.00651*j])
  v=(t*(7.163+.492*sin(2.51*j))+j*.834)%1.
  n=1.107*j+.633*t
  u=.033*v
  loc=circle(n)*u+Z*(z-.147+.016*4.*v*(1.-v)-.028*v)
  b['dial.jump%02d'%j]=about(hourcenter+Z*.147,rz(ang),loc,.24+.762*sin(v*pi))
 return b
def build(ao=0):
 g=Skin();shell(g);baseFloor(g);table(g);vistas(g);dial(g)
 finalize(g,'hall',ao,scale=.951,strength=.78)
if __name__=='__main__':build(int(sys.argv[1]) if len(sys.argv)>1 else 0)
