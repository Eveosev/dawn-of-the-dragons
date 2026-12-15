from drakebio import *
def layered(g,A,B,w,th,N,col,k=2):
 # Convex inset scales that sit in a muscular surface. Lateral edges curl back into the limb.
 F=unit(B-A);S=unit(np.cross(N,F));U=unit(np.cross(F,S))
 t=np.linspace(0.,1.,8)
 width=PchipInterpolator([0.,.234,.578,.857,1.],[.36,.968,1.,.623,.051])(t)
 d=PchipInterpolator([0.,.23,.68,.851,1.],[-.413,.28,.688,.295,-.31])(t)
 a=np.arange(12)*pi/6;v=np.cos(a)[None,:];z=np.sin(a)[None,:]
 f=t[:,None]+.221*t[:,None]**.516*(1.-abs(v))-.017-.091*v**2
 cross=th*(d[:,None]+(.892*z-.439*v*v)*width[:,None])
 P=A+f[:,:,None]*(B-A)+S*(w*width[:,None]*v)[...,None]+U*cross[...,None]
 col=tone(col,1)*(.617+.188*t[:,None]+.277*z+.053*np.cos(4.*a+.66)+.037*np.sin(23.*f))[...,None]
 g.grid(P,col,k)
def paw(g,id,front,s,a,base,sc,mid,dark,tip):
 seed=random.Random(ord(id)*19+front+s)
 F=V([1.,0,0]);J=V(1,s,1)
 skin=tone(sc,.71);warm=tone(mid,.764)
 # A low arched sole, prominent toe flexors and uneven knuckles
 O=a+V(-.093,.008*s,.021)
 sinew(g,O+V([[-.332,0,-.017],[-.203,0,-.029],[.023,0,.039],[.291,0,.028],[.502,0,-.057],[.569,0,-.091]]),
       [(.056,.068),(.226,.131),(.391,.192),(.466,.194),(.361,.113),(.193,.031)],skin,n=20,q=19,facet=.765)
 sole=O+V(.149,.011*s,-.11)
 g.orb(sole,[.394,.342,.068],tone(dark,.855),0,n=14,m=7)
 for j in range(4):
  i=(j-1.5)*s
  r=.151-.014*abs(i)
  y=i*.201
  short=.104*abs(i)+.044*(j==0)+.084*(not front)
  basepoint=a+V(.063,y*.684,.026)
  toe=a+V(.706-short,y*1.278,-.068)
  claw=toe+V(.106,y*.143,.012)
  arched=.043+.036*seed.random()
  Q=V([basepoint-V(.097,0,-.026),basepoint,basepoint+V(.134,y*.093,.103),toe+V(-.201,-y*.075,.11),toe+V(-.114,-y*.021,.151+arched),toe,claw])
  w=[.062,r*1.16,r*1.07,r*.96,r,r*.897,r*.792]
  sinew(g,Q,w,skin,n=14,q=23,facet=.681,seed=.163*j)
  for m in range(3):
   p=Q[m+1]+V(.041,y*.027,r*(.71-.04*m))
   layered(g,p-F*.085,p+F*(.201-.021*m),r*.79,.053-.005*m,Z,tone(warm,.78+.144*m))
  for k in (-1,1):
   sinew(g,Q[1:-1]+V(.029,k*r*.81,.012),[.031,.026,.032,.044,.024],tone(sc,.738),n=7,q=9,facet=.753)
  L=.428-.046*abs(i)+.078*front
  p=claw+V(-.078,-.021*i,.046)
  keratin(g,[p+V(-.119,-.013*i,.018),p+V(.036,.017*i,.049),p+V(L*.442,i*.041,.031),p+V(L*.783,i*.054,-.072),p+V(L*.972,i*.072,-.144)],
    [.078,.118-.012*abs(i),.081,.044,.0009],['725138','383134','212328','262429','8d7857'],n=16,q=18,section=1.32,twist=.048*i,seed=j*.183)
 # inward gripping spur
 a0=a+V(-.062,-.192*s,.161)
 sinew(g,a0+V([[-.021,0,.086],[.012,-.147,.011],[.042,-.264,-.017],[.186,-.284,-.049]])*J,[.122,.124,.083,.056],skin,q=12,n=12)
 keratin(g,a0+V([[.053,-.25,-.023],[.122,-.279,-.029],[.251,-.342,-.049],[.328,-.374,-.181]])*J,[.073,.081,.064,.0001],['614330','261f23','212127'],n=11,q=11)
def limb(g,id,side,front,legs,pal):
 base,sc,mid,light,dark,bone,under,gilt,gem,web=pal[id]
 label=('fore' if front else 'hind')+side
 s=1 if side=='L' else -1
 p=legs[label[:-1]]*V(1,s,1)
 S=V(1,s,1);ridge=dorsal(id)
 def frame(a,b):
  F=unit(b-a)
  W=unit(V(0,s,0)-F*s*F[1])
  T=unit(np.cross(F,W))*s
  return F,W,T
 for j in range(3):
  g.bone(label+str(j));a,z=p[j],p[j+1];v=z-a
  F,W,T=frame(a,z)
  # Body contours carry through the elbows rather than ending in round joints
  length=np.linalg.norm(v)
  if j==0:
   t=V([-.372,-.232,-.042,.173,.492,.737,.918,1.083,1.243])
   profile=V([.07,.39,.598,.621,.529,.423,.338,.199,.027])*(1 if front else 1.196)
   bias=V([.012,.097,.167,.124,.07,-.047,-.139,-.093,-.049])*(1 if front else -.84)
   Q=a+t[:,None]*v+bias[:,None]*T+W*np.sin((t[:,None]+.374)*pi*.631)*.097
   sinew(g,Q,np.stack([profile*.968,profile*1.11],1),tone(base,.887),n=23,q=24,facet=.824)
   Q2=Q[1:8]+T*(profile[1:8,None]*.491)+W*(profile[1:8,None]*.327)
   sinew(g,Q2,V([.119,.356,.377,.324,.221,.176,.037]),base,n=16,q=15,facet=.879)
   for u in range(4):
    for k in range(5):
     phi=(k-2)*.504-.248*(u%2)
     N=W*cos(phi)+T*sin(phi)
     v0=.032+.209*u-.146*abs(phi)
     r1=np.interp(v0,t,profile)
     h=np.array([np.interp(v0,t,Q[:,m]) for m in range(3)])
     A=h+N*r1*.971+T*.073
     B=A+F*(.448-.029*u)+N*(.031-.021*u)-X*.104
     layered(g,A-F*.132,B,r1*.284+.081,.142-.018*u,N,tone(ridge if k in (0,1) and u<3 else sc,.924+.192*sin(k+2*u)))
   # elbow spur, the lower side of the upper arm
   A=z-X*(.181 if front else -.173)
   d=V(-1 if front else 1,.173*s,.088)
   keratin(g,[z,A,A+d*.216+Z*.051,A+.384*d+Z*.259],[.145,.16,.089,.003],[base,ridge,bone],q=15,n=11)
  elif j==1:
   t=V([-.226,-.087,.064,.194,.372,.654,.853,1.067,1.162])
   profile=V([.033,.266,.366,.384,.329,.267,.226,.172,.04])*(1. if front else .891)
   bias=V([.0,.001,.028,.06,.052,-.033,-.044,-.02,0.])
   Q=a+t[:,None]*v+bias[:,None]*T+W*np.sin(t[:,None]*pi)*.061
   sinew(g,Q,np.stack([profile*.996,profile*1.109],1),tone(sc,.799),n=21,q=26,facet=.791)
   for k in (-1,1):
    Q2=Q[1:-1]+(W*.676+T*(.573*k))*profile[1:-1,None]
    sinew(g,Q2,[.077,.119,.124,.116,.103,.092,.029],tone(sc,.806),n=13,q=16,facet=.628)
   for i in range(5):
    f=.124+.178*i
    q=lerp(a,z,f)+W*sin(f*pi)*.06
    rad=np.interp(f,t,profile)
    for k in range(5):
     phi=.028+.967*(k-2)-.199*(i%2)
     N=W*cos(phi)+T*sin(phi)
     A=q+rad*.997*N+T*np.interp(f,t,bias)
     B=A+F*.322-N*.022
     layered(g,A-F*.121,B,rad*.457,.076 if i>2 else .113,N,tone(sc if k in (0,1) else mid,.63+.13*cos(.83*k+1.64*i)))
   if id in 'ND' and front:
    # Three weathered ridges on the forged cuff follow a shallow V.
    t=np.arange(41)*2*pi/41
    radius=1+.11*np.cos(2*t)
    sweep=np.cos(2*t)*.058
    panels=[];colors=[]
    for u,d,mag in [(.592,.039,.86),(.633,.071,1.21),(.681,.059,.633),(.714,.048,.843),(.777,.05,.521),(.806,.069,1.114),(.861,.071,.721),(.884,.022,.373)]:
     r=(np.interp(u,[.592,.884],[.336,.261])+d)*radius
     pr=a+(u+sweep[:,None])*v+np.cos(t[:,None])*W*r[:,None]+np.sin(t[:,None])*T*r[:,None]
     panels.append(pr);colors.append(tone(gilt,mag)*(.81+.174*np.sin(7*t)[:,None]))
    g.grid(V(panels),V(colors),3)
    q=a+.711*v+W*.432
    layered(g,q-F*.256,q+F*.216,.227,.071,W,tone(gilt,.832),3)
    layered(g,q-F*.115+W*.058,q+F*.071+W*.068,.081,.041,W,'3c7063',3)
  else:
   Q=V([a-.198*v,a,a+v*.227,a+v*.522,a+v*.813,z,z+.124*v])
   Q[2:5]-=X*.072
   sinr=.826 if front else .898
   sinew(g,Q,sinr*np.array([.123,.237,.3,.276,.251,.194,.097]),tone(sc,.77),n=21,q=20,facet=.715)
   for j1 in range(6):
    phi=j1*pi/3
    n=W*cos(phi)+T*sin(phi)
    layered(g,a-.054*v+n*.176,a+.811*v+n*.214,.124,.084,n,tone(sc,.834-.129*sin(phi)))
 g.bone(label+'3')
 paw(g,id,front,s,p[3],base,sc,mid,dark,bone)
