from witness import *
NASCENT=1<<24
tip=point(-3.272,-2.814,1.116)
def growth():
 g=Skin();start(g,'诺达希尔 / 从余烬里萌发',NASCENT,'bud')
 p=tip;rng=random_(467)
 # One low charred root and a young twig.
 Q=p+V([[-2.3,.186,-1.688],[-1.21,-.319,-.983],[-1.126,.0,-.621],[-.738,.126,-.532],[-.528,.036,-.346],[-.263,.117,-.361],[.111,.013,-.491],[.741,-.138,-.718],[1.743,-.364,-1.36]])
 R=V([.644,.421,.332,.283,.216,.157,.171,.164,.127])
 twist(g,Q,R,'39272b',50,48,84,rib=.069,wave=.689,rng=.241)
 for j in range(15):
  phi=.431*j+np.sin(np.arange(len(Q))*.714+j)*.473
  curve=Q+(np.cos(phi)[:,None]*Y+np.sin(phi)[:,None]*Z)*R[:,None]*.873
  twist(g,curve,R*rng.uniform(.126,.318),rng.choice(['34262a','593831','30242b','4c3126','472e2a']),50,13,43,rng=j*2.11)
 for i in range(39):
  center=mix(Q[4],Q[6],rng.random())-Y*.13+Z*rng.uniform(-.11,.061)
  a=rng.uniform(-.74,.41)
  mosaic(g,center,[.057,.028,.041],rng.choice(['392528','35292b','261b20']),50,i,ry(a),11,7)
 for j in range(0):
  q=Q[rng.integers(2,8)]+Z*.061
  t=rng.uniform(-.051,.112);loc=q+V([t,-.141,.064])
  A0=np.linspace(0,1,12)
  path=loc+.126*X*A0[:,None]+.018*Z*np.sin(2*math.pi*A0+j)[:,None]+.031*Y*np.sin(1.56*A0+j)[:,None]
  twist(g,path,.0026,'b53511',68,5,12,rng=j)
 trunk=p+V([[-.376,.042,-.324],[-.213,.026,-.167],[-.079,-.003,-.082],[-.041,.0,-.019],[0,0,0],[.033,.0,.055]])
 twist(g,trunk,[.041,.021,.016,.014,.013,.006],'663a28',50,24,35,rib=.082,wave=.94)
 for j in range(2):
  q=trunk[1]
  d=unit(V([-1.+1.617*j,-.061,.566]))
  twist(g,[q,q+d*.069+j*Y*.018,q+d*.121+Z*.063],[.013,.009,.003],'482d2a',50,11,15)
 for i in range(6):
  q=p+Z*(.003*i)
  g.joint('leaf%d'%i,q,'root',.078)
  n=55
  v,u=np.meshgrid(np.linspace(.0,1.,n),np.linspace(-1.,1.,19),indexing='ij')
  l=[.314,.216,.231,.113,.144,.111][i];w=l*.251
  sin1=np.maximum(0,np.sin(pi*v**.83))**.801
  t=.736*np.sin(v*2.912)+.216*np.cos(6.82*v)*v
  x=l*v
  y=.382*l*v*(1.-v)+w*sin1*u*(1.+.024*np.sin(82.*v+u*1.241))
  z=l*.214*t-.033*abs(u)**1.419*sin1+.014*u*np.sin(5.76*v+.95)
  vein=step(.34,.91,np.cos(2*pi*(12.*v-1.631*abs(u))))
  z+=.000771*vein+.00044*np.sin(77.83*v+u*.28)
  Q=q+np.stack([x,y,z],2)
  base=paint(rgb('1b6936'),rgb('90c941'),.196+.464*v+.152*u+.074*np.sin(18.271*v+u*.611))
  co=paint(base,rgb('a7d252'),.25*vein+.35*abs(u)**6.13)
  g.grid(Q,co,55,False,aux=np.stack([np.zeros_like(v),u,v],-1))
  g.tube(Q[:,9]+Z*.001176,np.linspace(.00277,.000171,n),'bcca4d',55,n=6)
  g.tube([q-Z*.003,Q[2,9],Q[8,9]],[.0042,.00297,.0021],'769532',55,n=7,q=9)
  for j in range(11):
   q1=Q[rng.integers(3,n-7),rng.integers(1,17)]+Z*.0013
   r=rng.uniform(.000617,.0047)
   orb(g,q1,V([1,1,.716])*r,'95cb81',73,10,7)
 finalize(g,'bud')
def sprout(b,t):
 for i in range(6):
  p=tip+Z*(.003*i);s=(-1)**i
  grow=smooth(31.137+i*.441,33.916+i*.479,t)
  k=1.296-1.163*grow+.036*sin(5.*t+i)
  pitch=[.513,.83,.631,.184,.114,.4][i]
  a=[-.114,-2.85,.724,-1.331,1.68,-2.248][i]
  R=rz(a+.074*cos(t*2.1+i))@ry(-k-(pitch-.113)*grow)@rx((-.853*s+.09*sin(t*3.36+i))*(.16+.84*grow))
  b['bud.leaf%d'%i]=about(p,R,s=.047+.953*grow)
if __name__=='__main__':
 growth()
 collect('port2',['pilgrim','garden','refuge','witness','bud'])
