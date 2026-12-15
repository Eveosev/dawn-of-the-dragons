from camp import *
from vigil import fabric,bowl
from presence import *
# Extra performers, kept in the middle and far distance. Shoulder, elbow and torso motion.
bright=['6d3952','31655c','955438','504e75','612832','434c5e','325153','60382d','4c3a4a','385365','556f54','6c4623']
hoods=['594147','495450','432c2c','666185','554451','2b354a','3d344d','744644','354043','5c3e2b','3d4d32','38254a']
trim=['bd9454','cead79','dc8e50','98816f','b99778','b0aa87','749d93','b18d73','7c9b97','6b9aaf','cea454','ce9552']
revel=[(-2.67,-.11,-.06),(-2.74,2.15,.06),(-2.68,3.447,-.15),(-2.19,4.601,.22),(-1.06,5.716,.04),(.244,5.351,-.17),(1.557,5.613,-.03),(2.86,5.432,.13),(3.046,4.147,.243),(2.42,2.961,-.04),(2.781,1.546,.11),(3.17,.83,.19),(-1.686,-.681,.12),(.564,6.784,.26),(1.911,-.717,-.17),(2.641,-1.146,.02),(-5.23,4.111,.13),(-5.977,3.61,.0),(-4.921,6.121,.014),(-4.36,7.049,.0),(-2.02,8.74,.15),(-.716,7.961,-.13),(1.228,9.123,-.19),(1.546,7.88,-.185)]
seers=[(-3.338,-1.816,.137),(3.021,-1.941,-.261),(2.861,.156,-.14),(-2.884,1.161,.21),(-2.346,3.216,-.27),(3.116,5.613,.31),(-4.01,6.314,.1)]
def place(i,med):
 x,y,z=(seers if med else revel)[i]
 yaw=atan2(-x,y-2.118)+z if not med else pi+.581*x/3.
 return point(x,y,.041 if med else .01),yaw,.981+.107*sin(i*1.643)+.049*cos(i*5.767)
def figure(g,i,med):
 cid=i%len(hoods)
 cloak=bright[cid];top=hoods[cid];border=trim[cid]
 shade=['795b46','98a6bc','655839','a06a4f','726ba2','875f45'][i%6]
 q=('M' if med else 'C')+'%02d'%i
 startZ=.413 if med else .0
 def joint(name,p=Z*0,parent='root'):
  k=q+name;dad=q+parent if parent!='root' else parent
  g.joint(k,p,dad,.096)
 hip=.82-startZ;high=1.36-startZ
 sh=.186 if i%2 else .222
 joint('body',Z*.08)
 t,a=np.meshgrid(np.linspace(0,1,16),np.arange(20)*pi/10.,indexing='ij')
 z=.027+(high-.027)*t
 w=.173+.162*(1.-t)**2.241+.058*bell(t,.92,.073)+(.101*(1.-step(.06,.526,t)) if med else 0.)
 r=w*(1.+.088*np.sin(9*a+t*1.148)+.038*np.cos(6*a-t*2.11))
 col=paint(rgb(cloak),rgb(top),step(.3,.995,t))*(.731+.16*np.cos(7.*a)+.191*t)[...,None]
 Q=np.stack([r*np.cos(a),.85*r*np.sin(a)+(1.-t)**2*(-.084 if med else .034),z],-1)
 g.grid(Q,col,23)
 for l in [1,9,10]:
  g.tube(np.vstack([Q[l],Q[l,0]]),.015,border,3,n=5)
 orb(g,[0,0,hip+.208],[.2,.161,.263],top,23,17,11)
 if med:
  for s in (1,-1):orb(g,[s*.266,-.146,.168],[.184,.347,.147],cloak,23,11,8,rz(s*.572))
 else:
  for s in [-1,1]:orb(g,[s*.117,-.126,.079],[.073,.209,.071],'392736',24)
 # shoulder cowl, face under the hood and a pale crescent clasp
 disk(g,Z*high,[.243,.284,.245,.146,.109],[-.118,-.052,.061,.103,.134],cloak,25,n=21)
 for z1 in [-.068,.003,.026]:
  g.ring(Z*(high+z1),.266-z1*.29,.0097,border,3,n=23,m=5)
 orb(g,[0,-.265,high-.034],.043,border,3)
 orb(g,[0,-.277,high-.036],.026,'6dbaaa',28)
 dz=high+.176
 orb(g,[0,.024,dz],[.144,.149,.193],top,23,17,13)
 orb(g,[0,-.072,dz-.014],[.106,.115,.138],tone(shade,.42),20,14,10)
 orb(g,[0,-.174,dz-.036],[.018,.021,.031],tone(shade,.541),20,7,5)
 g.ring([0,-.135,dz],[.123,.146],.022,cloak,25,rx(pi*.5),n=23,m=5)
 g.ring([0,-.152,dz],[.123,.146],.0066,border,3,rx(pi*.5),n=23,m=5)
 if i%3==0:
  for side in [-1,1]:
   g.tube([[side*.076,.0,dz+.063],[side*.134,.051,dz+.117],[side*.173,.097,dz+.231]],[.025,.017,.002],brass,3,n=6,q=7)
   g.tube([[side*.134,.051,dz+.117],[side*.221,.021,dz+.158]],[.013,.002],gilt,3,n=5)
 if i%2:
  for s in [-1,1]:
   g.tube([[s*.114,-.113,dz+.034],[s*.13,-.173,dz-.063],[s*.124,-.211,dz-.244]],[.025,.033,.014],'251919',22,n=7,q=8)
   orb(g,[s*.123,-.212,dz-.237],.024,brass,3)
 fabric(g,i,med,Q,dz,border,cloak,top)
 for s,nm in sidePairs():
  shoulder=V([s*sh,.0,high-.037])
  elbow=shoulder-Z*.294
  hand=elbow-Z*.273
  joint('arm'+nm,shoulder,'body')
  g.tube([shoulder+Z*.067,shoulder,elbow+Z*.113,elbow-Z*.044],[.069,.109,.078,.062],cloak,23,n=9,q=7)
  joint('elbow'+nm,elbow,'arm'+nm)
  g.tube([elbow+Z*.054,elbow,hand+Z*.121,hand],[.051,.091,.07,.061],top,24,n=8,q=6)
  for z in [.07,.089]:
   g.ring(hand+Z*z,.067,.007,border,3,n=9,m=5)
  orb(g,hand-Z*.042,[.034,.058,.091],shade,20,9,6)
def build():
 g=Skin()
 for med in [False,True]:
  start(g,'营地 / 冥想者' if med else '营地 / 欢庆的人群',DREAM if med else FIGURES,'witness')
  if not med:bowl(g,point(.0,2.218,.024))
  for i in range(len(seers) if med else len(revel)):figure(g,i,med)
 finalize(g,'witness')
def extras(b,t,med=False):
 for i in range(len(seers) if med else len(revel)):
  o,a,scale=place(i,med)
  prefix='witness.'+('M' if med else 'C')+'%02d'%i
  f=(1.91*t+.891*i);cad=(t-22.897-.021*sin(i*3.237))*pi/.381
  if med:
   spin=.021*sin(i+1.12*t);z=.011*math.sin(1.471*t+i)
   ang=.064+.0222*cos(i+1.6*t)
  else:
   spin=.074*sin(f*1.157)+.088*cos(f*1.48)
   z=.038*(.761+.614*cos(cad))*abs(sin(f))
   ang=.023+.103*cos(cad*.5+.314*i)
  base=mx(o+Z*z,rz(a+spin)@rx(ang)@ry(.007 if med else .091*cos(f*1.61)),scale)
  b[prefix+'body']=base
  for s,nm in sidePairs():
   h=1.36-(.413 if med else 0.)
   q=V([(.186 if i%2 else .222)*s,0.,h-.037]);e=q-Z*.294
   if med:
    arm=about(q,ry(-s*(.241+.022*sin(f)) )@rx(-.24))
    wrist=about(e,ry(s*.438)@rx(-.671))
   else:
    up=.153+.831*hold0(t,i,s) if i%5 else .02
    clap=i%3==0
    if clap:
     p=.5-.5*cos(cad*2.+i*.35)
     arm=about(q,rx(-1.314-.236*sin(f))@ry(-s*(.3+.379*p)))
     wrist=about(e,rz(-s*.146)@ry(s*(1.632+.217*p))@rx(-.664))
    else:
     arm=about(q,rz(.529*s)@ry(-s*(.237+up*1.941+.177*cos(f*2.1)))@rx(-.469))
     wrist=about(e,rx(-.933-.43*cos(f*1.938))@ry(-s*(.231+up*.395)))
   b[prefix+'arm'+nm]=base@arm
   b[prefix+'elbow'+nm]=base@arm@wrist
def hold0(t,i,s):return .5+.493*math.sin((t-19.)*1.367+i*.517+s*1.047)
if __name__=='__main__':
 build()
 collect('port',['pilgrim','garden','refuge','witness'])
