from drape import *
from functools import lru_cache
import functools
@lru_cache(None)
def IKlen(k,sd):
 a=A[k];t=A[k].arms[sd];return tuple(map(float,np.linalg.norm(np.diff(np.stack(t),axis=0),axis=1)))
def minimal(a,b):
 a,b=unit(a),unit(b);cross=np.cross(a,b);n=math.sqrt(cross@cross);c=float(a@b)
 if n<1e-7:return I if c>=0 else axis(triad(a)[:,1],pi)
 return axis(cross/n,math.atan2(n,c))
def orient(o,d,at,dst):
 r=minimal(d,dst)
 return mx(at-r@o,r)
def ik(A,C,P,l1,l2):
 e=unit(C-A);h=np.clip(np.linalg.norm(C-A),abs(l1-l2)+.0001,l1+l2-.000125)
 v=P-(P@e)*e
 if v@v<.00001:v=triad(e)[:,1]
 p=(l1*l1-l2*l2+h*h)/(2*h)
 return A+e*p+unit(v)*sqrt(max(0,l1*l1-p*p)),A+h*e
def Vpose(q,d,n,c=.19,sp=.0):return np.concatenate([V(q),unit(d),unit(n),[c,sp]])
def blendpose(*seq):
 a,b,t=seq;return a+(b-a)*t
def restArm(a,s,mood=.0):
 B,E,W=a.arms['L' if s==1 else 'R']
 return Vpose(W+V([.04*s,-.088,.037])*a.scale,(.014*s,-.259,-1),(-s,-.255,.147),.282+.046*mood,.24)
def fold(a,s):
 return Vpose([(.087 if s==1 else -.083)*a.scale,(-.172 if s==1 else -.216)*a.scale,a.hip+(.124 if s==1 else .158)*a.scale],[-s,-.343,.017],[-s*.078,1.,.075],.261)
def openHand(a,s):
 return Vpose([s*.138*a.scale,-.384*a.scale,a.hip+.333*a.scale],[-s*.3,-1.,.224],[s*.15,.05,1.],.054,1.)
def seatArm(a,s):
 q=V([s*(.253 if a.orc else .198),-.309 if a.orc else -.252,.747 if a.orc else .646])
 return Vpose(q,[-s*.415,-1.,-.436],[-s,-.22,1.8],.193,.231)
def drop(a):
 return {'Y':.501,'S':.585}.get(a.k,.507)
def earthArm(a,s):
 if a.k=='S':return Vpose([s*.213,-.566,.806],[-.015,-1.,.1],[0,.058,1.],.037,.618)
 return Vpose([s*.202,-.511,.953],[0,-1.,-.209],[0,.187,1.],.776,.111)
def armPose(a,b,s,sd,M,H,requested,dynFingers=None):
 B,E,W=a.arms[sd];L=IKlen(a.k,sd)
 q,d,palm=requested[:3],requested[3:6],requested[6:9]
 q0=V(q);Shoulder=tf(H,B)
 pole=unit(V([s*.671,.425,-1.]))
 elbow,wr=ik(Shoulder,q0,pole,*L)
 u=orient(B,E-B,Shoulder,elbow-Shoulder)
 f=orient(E,W-E,elbow,wr-elbow)
 R=wristFrame(d,palm)@PalmRest(s).T
 twist=minimal(R@(W-E),wr-elbow)@R
 f=mx(elbow-twist@E,twist)
 w=mx(wr-R@W,R)
 b[a.k+'.arm.'+sd]=M@u
 b[a.k+'.fore.'+sd]=M@f
 moveHands(b,a,s,sd,M@w,grip=requested[9] if dynFingers is None else dynFingers,splay=requested[10])
 return (tf(M,Shoulder),tf(M,elbow),tf(M,wr),wristFrame(d,palm))
def handPos(a,b,sd,v=(0,19,-73)):
 return tf(b[a.k+'.hand.'+sd],handWorld(a,1 if sd=='L' else -1,sd,V(v)))
def headPos(a,b,q=(0,-64,0)):
 return tf(b[a.k+'.head'],a.point(q))
def armRescale(a,t,direction,s=.5):
 return V(t)*a.scale
def basePose(k,t=0,pos=(0,0,0),yaw=0.,seat=0.,walk=0.,stepangle=0.,tilt=0.,bend=.0,twist=.0,turn=.0,nod=.0,roll=.0,breath=1,look=(.0,-.065),blink=.0,op=.891,brow=.161,frown=.043,smile=.0,asym=.0,jaw=.0,pucker=.0,spread=.0,gesture=None,special=None,output=None):
 a=A[k];b=output if output is not None else {}
 prefix=k+'.'
 def put(name,m):b[prefix+name]=m
 M=mx(pos,rz(yaw))
 put('root',M)
 # firm, planted steps with a small contralateral swing and breathing
 seed=ord(k)
 cyclic=sin(1.94*t+.039*seed)
 phase=stepangle
 stage=seat*drop(a)
 shift=V([.014*walk*sin(phase),.012*seat,.029*walk*(.301-.75*cos(2.*phase))-stage])
 pelvis=mx(shift)@about(a.pc,rz(-.049*walk*cos(phase))@ry(-.03*walk*sin(phase))@rx(.012*seat))
 put('hip',M@pelvis)
 inh=.0057*breath*cyclic
 chest=pelvis@about(a.ch,rz(twist+.131*walk*cos(phase))@ry(tilt+.013*walk*sin(phase))@rx(bend-.008*breath*cyclic),[0,-.69*inh,inh*.796])
 put('chest',M@chest)
 neck=chest@about(a.neck,rz(turn*.421)@rx(nod*.418)@ry(roll*.471))
 put('neck',M@neck)
 F=neck@about(a.head,rz(turn*.579)@rx(nod*.582)@ry(roll*.529))
 H=M@F
 facial(a,b,H,op,blink,look,brow,frown,jaw,pucker,smile,asym,spread,breath)
 # Secondary hair is allowed to lag relative to the head. Forelocks stay next to the chest.
 spring=.045*sin(t*1.16+seed)+.025*sin(t*2.451+seed*.83)+.17*walk*sin(phase+.667)
 suffix=F@about(a.point([0,83,-86]),rx(-.623*nod+.028*sin(t*2.31))@ry(-spring*.54-roll*.834)@rz(-turn*.523),[0,.009+.013*abs(turn),0])
 put('tresses',M@suffix)
 put('tail',M@suffix@about(a.point([0,130,-217]),rx(.05*cos(1.83*t))@ry(-.641*spring)@rz(-.172*turn)))
 put('lock',M@chest@about(a.neck,rz(turn*.233)@ry(roll*.236+spring*.331)@rx(-.007+.124*nod),[.014*turn,-.008*abs(turn)-.004-.006*abs(nod),.0041*spring]))
 for s,sd in sidePairs():
  p=restArm(a,s)
  if walk:
   p[:3]+=V([s*.009,-s*.192*cos(phase),.062*abs(cos(phase))])*walk
   p[3:6]+=V([0,-s*.46*cos(phase),.053])*walk
  if seat>0:p=blendpose(p,seatArm(a,s),seat)
  if gesture and sd in gesture:p=gesture[sd].copy()
  dyn=special.get(sd,None) if special else None
  armPose(a,b,s,sd,M,chest,p,dyn)
  H0,K0,A0=legParams(a,s)
  h=tf(pelvis,H0)
  distance=cos(phase)*s*walk
  lift=walk*max(0,s*sin(phase))
  ankle=A0+V([s*.059*seat,-.269*seat-distance*.224-.026,.079*lift])
  knee,ankle=ik(h,ankle,V([s*(.11+.581*seat),-1.,.167]),np.linalg.norm(H0-K0),np.linalg.norm(K0-A0))
  put('thigh.'+sd,M@orient(H0,K0-H0,h,knee-h))
  put('shin.'+sd,M@orient(K0,A0-K0,knee,ankle-knee))
  rf=rz(s*(.062+.389*seat))@rx(-lift*.251)
  put('foot.'+sd,M@mx(ankle-rf@A0,rf))
 if k in 'YS':
  u=1. if a.fem else 1.229;v=.404 if a.fem else .488
  p=V(0,-.138*u,v*.944)
  scale=smooth(.128,.93,seat)
  put('lap',M@about(p,I,V(0,.138*u,(a.hip-v)*.59)*(1.-scale),.001+scale*.999))
 for j,z in enumerate([.674,.37,.135]):
  P=Z*a.hip*z
  x=(j+1)/3
  O=V([walk*.028*sin(phase-.61*x),-seat*[.204,.261,.215][j]+.035*walk*sin(2*phase-x*.25),shift[2]-walk*.003*x])
  O[2]+=seat*[.22,.356,.538][j]*(1.12 if a.orc else 1.)
  if j==2:O[2]*=.349
  m=about(P,rz((.011+.018*x)*sin(1.38*t+seed)-.059*walk*cos(phase))@rx(-.031*walk+.063*seat),O,1.+seat*(.186+.078*x))
  put('hem'+str(j),M@m)
 return b
