from people import *
from costume import brooch
from scipy.spatial.transform import Rotation
tips=V([[[41,9,-29],[63,19,-69],[78,23,-93],[88,25,-112]],
        [[29,1,-105],[45,-3,-146],[51,5,-169],[54,13,-189]],
        [[7,-1,-107],[13,-3,-153],[16,6,-180],[18,13,-203]],
        [[-14,1,-103],[-14,1,-145],[-13,11,-173],[-10.9,20,-194]],
        [[-34,5,-93],[-44,9,-128],[-49,16,-151],[-51.2,22,-169]]])
digits=['thumb','index','middle','ring','little']
def PalmRest(s):return rz(s*pi/2)
def wristFrame(fingers,palm):
 d=unit(fingers);n=unit(palm-np.dot(palm,d)*d)
 if np.linalg.norm(n)<.65:n=unit(np.cross(d,X))
 return np.stack([unit(np.cross(n,-d)),n,-d],axis=1)
def handLocal(a,sgn,v):
 w=np.asarray(v).copy()
 x,y,z=np.moveaxis(w,-1,0)
 thumb=step(35,76,x)*step(-21,-88,z)
 along=step(-66,-142,z)*(1-thumb)
 x-=.067*x*along
 y+=bell(z,-64,36)*bell(x,0,24.)*2.73
 width=1.167 if a.orc else .972 if a.fem else 1.
 return w*V([-sgn*width,1.16 if a.orc else 1.,.949 if a.orc else 1.])*a.handscale*.001
def handWorld(a,s,side,v):return handLocal(a,s,v)@PalmRest(s).T+a.arms[side][-1]
def fingerbase(a,s,sd):return handWorld(a,s,sd,tips)
def armsJoints(g,a):
 for s,sd in sidePairs():
  sh,el,wr=a.arms[sd]
  g.joint('arm.'+sd,sh,'chest',a.arm,el-sh)
  g.joint('fore.'+sd,el,'arm.'+sd,a.fore,wr-el)
  g.joint('hand.'+sd,wr,'fore.'+sd,.096*a.handscale,-Z)
  joints=fingerbase(a,s,sd)
  for n,word in enumerate(digits):
   parent='hand.'+sd
   for j in range(3):
    name=word+str(j)+'.'+sd;t=joints[n,j];e=joints[n,j+1]-t
    g.joint(name,t,parent,np.linalg.norm(e),e);parent=name
def fingers(g,a,sgn,side):
 v,f=geo('hand1');v*=1000
 f=f[(v[f,2]<54).all(1)]
 pick=np.unique(f);v=v[pick];f=np.searchsorted(pick,f)
 x,y,z=v.T
 q=handWorld(a,sgn,side,v)
 # Correctly mirrored left and right hands
 if sgn>0:f=f[:,::-1]
 color=np.tile(rgb(a.skin),(len(q),1))
 lateral=step(-9,16,y);core=bell(z,-64.,51.)*lateral;thumb=step(39,58,x)*step(-21,-58,z)
 color=paint(color,color*V([1.123,1.046,1.023]),core*.676)
 color=paint(color,color*V([1.077,.864,.872]),step(-121,-165,z)*.477+.29*thumb)
 # palm creases, crease under each digit, colour knots around the knuckles
 wrinkles=np.zeros_like(x)
 for i in range(3):
  wrinkles+=bell(z,(-61.2-17*i)+(x+.003*x*x)*(-.43+.272*i),2.33)*bell(x,-8,33)
 color*=1.-(wrinkles*.157*lateral)[:,None]
 shade=bell(z,-98,8)+bell(z,-135,7)+bell(z,-149,6)
 color*=1.-.065*shade[:,None]
 g.bone('hand.'+side);data=g.mesh(q,f,color,20)
 # Label a vertex by its closest anatomical ray, avoiding a seam over the web of the hand.
 dist=[];params=[]
 for j,name in enumerate(digits):
  line=tips[j];p=line[0]
  L=line[-1]-p;t=np.clip(((v-p)@L)/(L@L),0,1)
  d=np.linalg.norm(v-(p+t[:,None]*L),axis=1)
  if not j:d+=np.where((x<43)&(z<-74),44,0)
  dist.append(d)
 nd=np.argmin(np.stack(dist,axis=1),axis=1)
 slip=np.ones_like(x)*g.bindex('hand.'+side)
 data[:,16:]=0
 for j,name in enumerate(digits):
  J=tips[j];base=name+'0.'+side;mid=name+'1.'+side;end=name+'2.'+side
  sl=(nd==j);L=unit(J[-1]-J[0]);t=(v[sl]-J[0])@L
  a1=step(-13,13,t) if j else step(-10.,14.,t)*step(23,59,x[sl])
  a2=step(-12,12,t-(J[1]-J[0])@L)
  a3=step(-9,10,t-(J[2]-J[0])@L)
  data[sl,16:20]=[g.bindex('hand.'+side),g.bindex(base),g.bindex(mid),g.bindex(end)]
  data[sl,20:]=np.stack([1.-a1,a1*(1.-a2),a1*a2*(1.-a3),a1*a2*a3],1)
  # Natural nail plates follow the last phalanx
  g.bone(end)
  x0=J[-1];d=unit(J[-1]-J[-2]);center=x0-d*(7.7 if j!=0 else 6.71)
  near=v[sl][np.abs((v[sl]-center)@d)<5.14]
  nr=unit((-Y if j else V([.621,-.664,.13])));nr=unit(nr-d*(d@nr))
  w=unit(np.cross(nr,d))
  if len(near)<3:continue
  # On-surface fingertip masks are bound with the same skin as the last joint.
  w2=6.25 if j==0 else 4.52 if j==4 else 5.87
  dv=v[sl]-center
  nails=step(1.37,.779,((dv@w)/w2)**2+((dv@d)/7.91)**2)*step(1.,5.,dv@nr)
  colorN=rgb('aba477' if a.orc else 'd7a282' if a.k=='N' else 'd9a590' if not a.fem else 'af7169' if a.k=='A' else 'cbacbf')
  data[sl,8:11]=paint(data[sl,8:11],colorN,nails*.884)
  data[sl,12]=nails*.526
 # symbolic rings kept clear of fist poses
 if side=="L" and a.k in "ANKY":
  j=3;g.bone('ring0.'+side)
  D=fingerbase(a,sgn,side)[j];d=unit(D[1]-D[0]);R=triad(d)[:,[1,2,0]]
  g.ring(mix(D[0],D[1],.461),.0111*a.handscale,.00161*a.handscale,a.gold,3,R=R,n=24,m=7)
  if a.k=='Y':
   for j in (1,3):
    g.bone(digits[j]+'0.'+side)
    D=fingerbase(a,sgn,side)[j];d=unit(D[1]-D[0]);R=triad(d)[:,[1,2,0]]
    Q=mix(D[0],D[1],.554)
    for i in [-1,0,1]:
     g.ring(Q+d*.00217*i,(.01059 if j==3 else .01124)*a.handscale,.00083,a.gold,3,R=R,n=28,m=6)
    if j==3:
     for t in np.linspace(0.,2*pi,6,endpoint=False):
      p=Q+R@V([.0101*cos(t),.0101*sin(t),0])
      lo=V([.00216,.00231,.00571])
      g.orb(p,lo,a.gold,3,R@rz(t)@ry(.591),n=9,m=5)
      g.orb(Q+1.191*(p-Q),V([.00153]*3),'274c40',28,n=7,m=5)
def moveHands(b,a,s,sd,W,grip=.19,splay=.0,chosen=None):
 # W is the final hand world-from-rest transform, fingers extend down local -Z; palm +Y.
 key=a.k+'.';b[key+'hand.'+sd]=W
 J=fingerbase(a,s,sd);B0=PalmRest(s);B=B0@X
 bends=(.244,.907,1.06,1.105,1.175)
 if isinstance(grip,(tuple,list,np.ndarray)):angles=grip
 else:angles=[grip*x for x in bends]
 for i,d in enumerate(digits):
  P=W;spread=0 if not i else -s*(2.-i)*(.055*splay-.047*max(0.,angles[i]))
  for j,c in enumerate((.91,1.017,.55)):
   if not i:
    r=B0@(rz(-s*(.129+angles[0])*(j==0))@ry(-s*(angles[0]*2.776+.056)*(1.-.29*j))@rx(-.04+angles[0]*.51))@B0.T
   else:
    bend=(.229,.276,.163,.115)[i-1]
    f=angles[i]
    rad=f*c-.06*j
    r=B0@(ry(-spread if j==0 else 0)@rz(-s*.074*(i-2.311)*(j==0))@rx(rad))@B0.T
   P=P@about(J[i,j],r);b[key+d+str(j)+'.'+sd]=P
