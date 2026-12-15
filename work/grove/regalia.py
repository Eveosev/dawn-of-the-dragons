from costume import *
# All headpiece coordinates in mm relative to the eye line
def sweep(g,a,ctrl,width,n=23,q=37,spin=.311,ridges=0,col='dabc7e',horn=False,guide=-Y):
 P=samples(a.point(ctrl),q);r=samples(width,q,'pchip')*a.mm
 D=unit(np.gradient(P,axis=0));W=np.zeros_like(P)
 W[0]=unit(np.cross(D[0],guide))
 if abs(W[0]@W[0])<.8:W[0]=unit(np.cross(D[0],X))
 for j in range(1,q):W[j]=unit(W[j-1]-D[j]*(W[j-1]@D[j]))
 B=unit(np.cross(D,W))
 t=np.linspace(0,1,q)[:,None];v=2*pi*np.arange(n)[None,:]/n
 ang=v+t*spin+.042*np.sin(3.*v+12.*t)
 rid=.5+.5*np.cos(t*ridges*2*pi+.44*np.sin(ang*3.11+t*23.))
 pith=(.5+.5*np.sin(ang*7.+.417*np.cos(t*21.1+ang)))**1.3
 erode=.0123*np.cos(ang*19.+t*33.4)
 w=1.+.136*pith+erode
 if horn:w*=1.+.057*rid+.027*rid**7.8
 centre=P[:,None,:]
 Q=centre+(W[:,None,:]*np.cos(ang)[:,:,None]+B[:,None,:]*np.sin(ang)[:,:,None])*(r[:,None]*w)[:,:,None]
 if horn:
  C=paint(rgb('351724'),rgb('55262b'),step(.25,.73,t))*(.681+.446*pith+.139*rid-.279*rid**.089)[:,:,None]
  C=paint(C,rgb('a66743'),step(.73,1.041,t)**1.6+.113*rid**4.7)
 else:
  C=paint(rgb(col),rgb(a.cream),(.262+.386*pith)*t)*(.584+.326*pith+.092*rid+.187*t)[:,:,None]
 aux=np.stack(np.broadcast_arrays(t,v/(2*pi),rid),-1)
 g.grid(Q,C,33 if horn else 3,aux=aux,flip=True)
 return Q,P
def chain(g,p1,p2,r,col,dip=.018,n=None,thick=.681):
 length=np.linalg.norm(V(p1)-p2)
 n=n or max(6,min(28,round((length+dip)/(r*5.4))))
 t=np.linspace(0,1,n+1)[:,None]
 P=p1+(p2-p1)*t-Z*dip*4*t*(1.-t)
 g.tube(P,r*thick,col,3,n=5)
 for i,v in enumerate(P[1:-1]):
  g.orb(v,[r,r,r*1.046]*np.asarray(1.51 if i%5==2 else 1.),col,3,n=6,m=4)
 return P
def lozenge(g,q,h,w,c,k=28,rot=I):
 # bezel-cut lozenge with caps
 z=V([1,.129,-.083,-1])[:,None]
 th=(np.arange(7)*2*pi/7)[None,:]
 r=V([.003,.98,.922,.001])[:,None]
 Q=np.stack([r*w*np.cos(th),r*w*.728*np.sin(th),z*h+th*0],axis=2)@rot.T+q
 g.grid(Q,c,k,flat=True)
def antler(g,a,s):
 u=a.mm;c=a.gold;iv='e1bd86'
 sign=lambda p:V(p)*V(s,1,1)
 def pt(*p):return a.point(sign(p))
 def rod(P,R,n=13,q=23,col=iv):
  return sweep(g,a,sign(P),R,n=n,q=q,spin=s*1.06,ridges=7,col=col)
 pole=[[49,-48,52],[67,-52,69],[84,-59,83],[111,-53,94],[134,-37,103],[155,-9,122],[170,11,152],[171,17,175],[182,23,192],[181,27,207]]
 Q,P=rod(pole,[11,12.41,9.66,7.84,7.31,6.11,4.,2.7,1.61,.04],18,59)
 # ridges carried by a pale wire which forks at knots
 for ix in [1,7,12]:
  g.tube(Q[3:45,ix,:],np.linspace(.00221,.00042,42),a.gold,3,n=5)
 for ix in [6,9,14,16]:
  E=Q[ix];g.tube(np.vstack([E,E[:1]]),1.42*u,c,3,n=6)
 limbs=[
 ([[63,-50,67],[59,-57,83],[52,-67,96],[52,-68,113],[43,-69,129],[42,-73,142]],[8,6,4.7,3.1,1.57,.04]),
 ([[54,-66,99],[61,-72,111],[68,-72,121],[71,-75,137]],[3.5,2.4,1.6,.04]),
 ([[104,-55,91],[112,-60,110],[108,-70,130],[94,-72,145],[84,-81,157],[83,-89,181]],[6.67,6.37,4.8,3.11,1.54,.16]),
 ([[109,-69,126],[117,-66,142],[119,-65,159],[115,-66,172]],[4.86,3.11,1.87,.08]),
 ([[117,-65,148],[129,-68,156],[137,-69,170]],[2.47,1.34,.12]),
 ([[135,-33,105],[150,-33,108],[173,-39,110],[191,-45,123],[203,-48,141]],[5.39,4.84,3.767,2.32,.06]),
 ([[174,-40,111],[195,-33,112],[209,-29,118]],[2.45,1.25,.114]),
 ([[169,8,147],[155,4,167],[151,5,185],[155,3,201],[152,4,218]],[4.55,4.01,2.87,1.74,.086]),
 ([[170,11,153],[184,9,158],[194,6,169],[204,8,183]],[3.85,3.1,1.67,.096]),
 ([[153,6,180],[142,5,187],[133,6,198]],[2.48,1.33,.094]),
 ([[58,-59,67],[72,-81,73],[98,-89,79],[131,-84,76],[144,-77,83]],[3.31,2.72,2.01,1.41,.07]),
 ]
 for j,(P,R) in enumerate(limbs):
  Q,_=rod(P,R,10 if j else 14,len(P)*4,'c69a5e' if j%3==0 else iv)
  if j in (0,2,5,7):
   ij=Q.shape[0]//3;E=Q[ij]
   g.tube(np.vstack([E,E[:1]]),.00116,c,3,n=6)
 for left,right,depth in [
 ((58,-55,70),(113,-61,106),9),((113,-61,106),(164,-39,111),29),
 ((127,-48,99),(164,-39,111),38),((164,-39,111),(196,-47,129),23),((54,-57,81),(43,-69,129),12)]:
  ch=chain(g,pt(*left),pt(*right),.665*u,c,dip=u*depth)
  h=ch[:,2].argmin();q=ch[h]
  g.ring(q-Z*u*3,2.9*u,.681*u,c,3,rx(1.57),n=10,m=4)
  lozenge(g,q-Z*12*u,8*u,3.1*u,c,3,ry(s*.166))
  g.orb(q+Z*.006,[u*1.9]*3,'f5cd74',6,n=8,m=5)
 # Fine offshoots curl round the crests
 for j,(p1,pend) in enumerate([((85,-60,82),(98,-82,130)),((115,-71,136),(147,-78,161)),((129,-34,101),(138,-56,143)),((170,8,152),(196,-4,202)),((57,-56,81),(33,-74,114)),((99,-75,137),(74,-82,141))]):
  t=np.linspace(0.,1.,23)[:,None];p1=V(p1);pend=V(pend)
  P=p1+(pend-p1)*t+np.sin(t*pi*1.93)*V([3.91,1.16,-2.76])
  Q=sweep(g,a,P*V([s,1.,1.]),np.linspace(1.41,.053,23),n=6,q=23,col='f5ce7d')
  for ix in (6,12,18):
   q=pt(*P[ix]);q1=q+V([s*(-1 if ix==12 else 1)*.0051,-.0023,.0053])
   g.tube([q,q1],u*.44,c,3,n=4);lozenge(g,q1,3.04*u,1.24*u,'edce88',3,ry(.67*s*(-1 if ix==12 else 1)))
 for j in range(2):
  pp=pt(107+58*j,-67,94+18*j)
  h=np.linspace(0,1,14)[:,None]
  q=pp+V([s*(4.3+j),-3.23,-32.-11.*j])*h*u
  g.tube(q,.44*u,c,3,n=4)
  for i,x in enumerate(q[1::4]):
   g.orb(x,[u*.976]*3,'eac791',3,n=6,m=4)
  lozenge(g,q[-1]-Z*.005,.007,.0021,c,3)
 # inner star
 for i in range(6):
  q=pt(69+9*i,-51,69+i*5.1)
  g.plate(q,V([s*.003,-.004,.017]),-Y,.004,.002,a.gold,3)
  g.orb(q-Y*u*4,[1.785*u]*3,'dcc380',3,n=8,m=5)
def dream(g,a):
 u=a.mm
 for s,sd in sidePairs():antler(g,a,s)
 # hammered negative crescent: the tips rise and curl inwards
 t=np.linspace(-1.,1.,39);x=32.*np.sin(t*1.917)
 z=118.+32.*(1.-np.cos(t*1.917));P=np.stack([x,-73.-5.78*np.cos(t*1.181),z],1)
 w=(1.-np.abs(t)**1.51)*4.26+.076;W=samples(w,len(P))
 Q,fc=sweep(g,a,P,W,12,39,spin=.0,col='fae0a3')
 for j,t0 in enumerate(range(3,37,2)):
  q=fc[t0]-Y*4.06*u
  g.orb(q,[u*0.867]*3,'f4eaff' if j%4 else 'd1afff',28,n=7,m=5)
 chain(g,fc[19],fc[19]-Z*.034,.584*u,a.gold,.0,n=8)
 lozenge(g,fc[19]-Z*.038,.006,.0022,'d3c7d1',3)
 g.tube(fc-Y*3.3*u,np.maximum(.173,W*.226)*u,'f3d181',6,n=6)
 for s in [-1,1]:
  pp=a.point([s*58,-66,106])
  chain(g,pp,fc[14 if s<0 else 24],.581*u,a.gold,.0044)
  chain(g,pp,fc[6 if s<0 else -7],.476*u,a.gold,.012)
  P=V([[57,-61,67],[45,-77,60],[33,-86,52],[19,-95,54],[9,-98,60],[0,-98,59]])*[s,1,1]
  sweep(g,a,P,[2.4,1.1,1.6,.861,1.27,.15],n=7,q=18)
  for j in (1,2,4):g.orb(a.point(P[j]),1.688*u*V([1,1,1]),a.gold,3,n=7,m=4)
 g.tube(a.point([[0,-99,61],[0,-103,46]]),.573*u,a.gold,3,n=6)
 lozenge(g,a.point([0,-102,48]),.008,.004,'d4ae64',3)
 lozenge(g,a.point([0,-105,48]),.0056,.0028,'77dcad',28)
def flame(g,a):
 k=a.k;u=a.mm;c=a.gold
 # dark ridged ram horns with fluted growth seams and forged gold cuffs
 for s,side in sidePairs():
  def pt(x,y,z):return a.point([s*x,y,z])
  pole=V([[50,-22,52],[77,-15,73],[93,-6,103],[111,2,123],[135,4,122],[154,7,101],[161,6,72],[161,-1,41],[154,-14,16],[146,-31,-1],[139,-51,-8],[137,-71,1],[138,-81,21]])*V([s,1,1])
  Q,P=sweep(g,a,pole,[28,38,41,39,37,31,27.13,23.6,17.9,10.3,7.1,4.12,.109],31,139,spin=s*2.34,ridges=31,horn=True)
  for x in (9,12,15,54,57,111):
   loop=Q[x];p=P[x];r=1.46 if x in (9,15,54,111) else .849
   g.tube(np.vstack([loop,loop[:1]]),u*r,c if x!=12 else 'f6e5b1',3,n=6)
   if x==12 or x==54:
    for j in range(0,len(loop),3):
     p1=loop[j]
     g.orb(p1,V([1.92,1.92,2.44])*u,a.cream,3,n=6,m=5)
  for j in [3,17,24]:
   g.tube(Q[10:36,j],V(np.linspace(1.27,.181,26))*u,c,3,n=5)
  # central crest with independently curved fire petals on a tilted circlet
  main=V([[0,-104,43],[18,-98,51],[39,-94,55],[59,-84,56],[79,-67,60],[91,-45,67],[102,-39,83]])*[s,1,1]
  Q,_=sweep(g,a,main,[3.57,3.82,3.21,4.58,6.239,3.4,.24],n=13,q=37,col='c38e4a',ridges=8)
  for j in [0,4,9]:g.tube(Q[:,j,:],u*V(np.linspace(1.65,.44,37)),a.cream,3,n=6)
  for j in range(7):
   rr=V([.058,4.2,4.91,4.07,2.13,.04])
   i=2+j*4;P=Q[i].mean(0)
   h=([54,48,42,37,29,24,27][j]);l=([14,19,17,25,19,21,16][j])
   x0=(P-a.eyes)/u
   D=V([[0,0,-3],[7,-3,6],[l*.53,-3,h*.38],[l*.62,-2,h*.62],[l*.69,3,h*.78],[l,7,h]])*V([s,1,1])
   Q1,F=sweep(g,a,x0+D,rr,n=10,q=21,col='dfad5a')
   g.tube(F-Y*V(np.sin(np.linspace(0,pi,21)))[:,None]*7*u,.87*u,'f9d78a',3,n=4)
   if j<6:
    V0=Q[i+1].mean(0)-Y*u*4
    g.orb(V0,V([2.38,2.81,2.67])*u,'be412c',28,n=10,m=7)
  chain(g,pt(66,-76,52),pt(111,-34,103),.869*u,c,.022)
  chain(g,pt(81,-61,59),pt(139,-23,95),.918*u,c,.028)
 # tear centre
 q=a.point([0,-106,41])
 for j,h in enumerate([21.,17.,11.]):
  lozenge(g,q-Y*u*j*3.2,h*u,h*.531*u,[a.cream,'924720','d33121'][j],3 if j<2 else 28)
 g.tube([q-Z*21*u,q-Z*26*u],.761*u,c,3,n=5)
 g.orb(q-Z*27*u,[u*1.937]*3,'eea34d',6,n=9,m=6)
def earwire(g,a,s):
 k=a.k;u=a.mm
 p,f,_=baseHead(a.gen);x,y,z=p.T
 sel=(s*x>67)&(z>-45)&(z<-25)&(y> -30)&(y<11)
 v=a.deform(p[sel]);ear=v[(v[:,0]*s+.124*v[:,1]-.127*v[:,2]).argmax()]
 co=a.point(ear+V([-s*2.4,-4.,-7.2]))
 R=rz(s*.39)@rx(pi*.5)
 if k!='S' or s<0:
  g.ring(co,[6.21*u,9.11*u],1.16*u,a.gold,3,R=R,n=28,m=6)
  g.orb(co+Z*9*u,V([2.526]*3)*u,a.gold,3,n=8,m=4)
 if a.fem or k=='N':
  d=V([s*3,-1,-21])*u
  g.tube([co-Z*u*9,co+d],.822*u,a.gold,3,n=6)
  for i in (1,2,3):
   g.orb(co+(d-Z*8*u)*(.399+.102*i),V([1.6*u]*3),a.gold,3,n=8,m=6)
  p=co+d-Z*8*u
  lozenge(g,p,11*u,4.3*u,a.gold,3)
  lozenge(g,p-Y*u*3,8*u,3.2*u,a.stone if k!='A' else 'b12a26',28)
 if k=='Y':
  for j in range(2):
   p=co+V([s*(6.1+2.2*j),-.5,-3.-1.5*j])*u
   q=p+V([s*(7.4+3.*j),-9.,-61.+15.*j])*u
   C=chain(g,p,q,.681*u,a.gold,.0,n=16)
   for t in [6,11,16]:
    lozenge(g,C[t],5.13*u,2.22*u,a.gold,3,ry(-s*.32))
 if k=='K' and s>0:
  for j in range(2):
   pos=at(a,[51.+3.*j,-79+3*j,15.-j*2])
   g.orb(pos,V([1.66]*3)*u,'d5dee1',3,n=9,m=5)
 if k=='N':
  for i in range(3):
   q=a.point([s*(83+2*i),-8+i*2.7,1+4*i])
   g.ring(q,[6.*u,11.*u],1.64*u,a.gold,3,R=rz(s*.7)@ry(-s*.81),n=16,m=5)
def crests(g,a):
 k=a.k;g.group(k+' · '+people[k]+' / 冠饰与耳坠',maskOf[k],k+'.');g.bone('head')
 for s,sd in sidePairs():earwire(g,a,s)
 if k=='A':flame(g,a)
 if k=='Y':dream(g,a)
