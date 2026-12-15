from skin import *
# Coordinates in millimetres in the neutral face. The lifted outer brow arches over
# a deep orbit. Underbite and mandibular ramus carry both pairs of lower teeth.
def mass(x,y,z):
 s=np.sign(x);a=np.abs(x)
 front=step(-29,-87,y)
 j=step(-15,-69,z)*step(-141,-100,z)
 mand=step(-43,-93,z)*step(-131,-108,z)
 edge=step(19,53,a)
 mouth=bell(z,-72,19)*step(44,28,a)*front
 snout=step(-24,-57,z)*step(-108,-81,z)*step(-51,-94,y)
 low=step(-68,-79,z)
 orb=bell(z,.0,12)*bell(a,32.5,19)*front
 cheek=bell(z,-19.,21)*bell(a,47,23)*step(-41,-78,y)
 en=step(-64,-98,y)
 # Widen the mouth at its corners, taper smoothly into square masseter.
 wide=1.23+.199*j+.18*mand+.104*cheek-.066*orb+.079*edge*j
 wide+=.282*snout*step(62,24,a)+.178*mouth
 wide+=.077*step(-111,-137,z)
 # nasal side walls widen by the same amount as the alae
 nose=bell(z,-31.,19)*step(-81,-104,y)
 baseN=step(37,19,a)*bell(z,-35,14.)
 X=x*wide+s*(12.64*np.tanh(a/14.)*nose*step(56.,21.,a)+3.14*baseN*np.tanh(a/10.)*en)
 # From the top lip to the chin make a continuous wedge rather than separate bulbs
 fore=step(-8.,-46.,z)*front
 cheekball=step(-15.,-46.,z)*step(-48.,-86.,y)*step(-128,-89,z)
 angle=step(-42,-82,z)*step(-127,-96,z)*step(-18.,-84.,y)
 Y=y-9.37*cheek-8.86*cheekball-7.52*angle
 Y-=step(43,20,a)*fore*(8.21-.147*(z+47))*step(-127,-108,z)
 Y-=step(47.,15.,a)*angle*(4.17+15.41*low)
 # square chin and lower lip, wider gap between the corner and front
 Y-=step(-69.,-81.,z)*step(-127.,-104.,z)*step(60.,26.,a)*step(-54,-97,y)*4.32
 Y+=bell(z,-66.,8.13)*step(31,15,a)*front*3.619
 Y-=bell(z,-56.,9.91)*step(28.,11.,a)*front*1.37
 # Nasal bony ledge, broad, softly downturned. Planar vestibule.
 hid=step(28,12,a)*step(-82,-108,y)*bell(z,-28.,14.)
 Y+=3.128*hid
 Y-=4.391*step(-70.,-93.,y)*bell(z,-31.,13.)*bell(a,16.,7.81)
 # Heavy swept supraorbitals blending into the bridge and cheek.
 arch=12.7+.214*(a-21.)-.0032*(a-25.)**2
 supra=bell(z,arch,13.38)*step(-41,-83,y)*step(65,46,a)
 arch2=bell(z,arch+1.32,6.94)*step(-54,-87,y)*step(68,45,a)
 Y-=supra*(8.146+3.85*bell(a,17.,16.))+1.36*arch2
 Y-=3.18*step(-72.,-102.,y)*bell(z,28.,23.)*.96
 Y+=orb*2.13
 # nose/mouth creases, temple hollow, two furrows in the forehead
 Y+=2.284*bell(a,18.-(z+40)*.459,2.147)*bell(z,-54.,18.)*front
 Y+=2.84*bell(a,54,13.)*bell(z,-42.,16.)*front
 Y+=1.36*bell(a,5.-.02*(z-19),1.923)*bell(z,17.,13.081)*front
 Z=z+8.61*step(42.,12.,a)*bell(z,-36.,26.)*step(-68.,-102.,y)
 Z-=supra*2.771
 Z+=1.135*orb*(a-33.)/12.-4.91*snout+.834*cheek
 Z-=.122*step(18.,75.,z)*z+9.837*mand
 Z+=2.644*bell(z,-73.,11.)*front*step(7.,26.,a)
 return X,Y,Z
def canines(g,a,s,sd,at):
 u=a.mm
 g.bone('jaw')
 center=at(a,(24.4*s,-108.,-77.63))
 points=V([[0.,8,-5.],[-.35,-1.,-3.5],[1.36,-5.5,-1.41],[2.94,-8.76,2.76],[3.29,-10.8,10.29],[2.6,-10.3,17.98],[1.46,-7.26,25.56],[-.033,-3.25,32.18],[-1.21,.65,36.83]])
 pts=center+u*points*V(s,1,1)
 def build(pts,radius,opal):
  # brushed ivory enamel and a warm porous base
  K=77;T=samples(pts,K,'pchip');r=samples(V(radius),K,'pchip')*u
  f=unit(np.gradient(T,axis=0));S=unit(np.cross(f,X));R=unit(np.cross(S,f))
  v=np.linspace(0,1,K)[:,None];theta=np.linspace(0,np.pi*2,33,endpoint=False)[None,:]
  d=r[:,None]*(1.+.019*np.sin(76*v+3*theta**.83)*bell(v,.33,.3)+.016*np.sin(7.*theta+v))
  P=T[:,None]+(d*np.sin(theta))[:,:,None]*S[:,None]+(d*.934*np.cos(theta))[:,:,None]*R[:,None]
  weather=step(.08,.73,v)+.041*np.sin(theta*7.31+v*.72)
  col=paint(rgb('906042'),rgb(opal),np.clip(.19+.894*weather,0.,1.))
  g.grid(P,col,27,flip=True)
 build(pts,[5.04,8.195,8.128,7.436,6.525,4.833,3.013,1.558,.121],'e4d5b6')
 base=at(a,(15.81*s,-114.1,-75.7))
 pp=base+u*V([[0.,3.,-4.],[.3*s,-1.31,-.71],[.73*s,-2.,2.8],[.51*s,-1.76,6.26],[.19*s,-.046,10.7]])
 build(pp,[2.4,3.61,2.86,1.831,.24],'dfc89f')
def beard(g,a,rng):
 from fibre import flow,locks,plait,ferrule,fn
 face=fn('M');g.bone('jaw')
 unitScale=a.mm
 start=len(g.v)
 def haircol(f=1.):
  m=mix(rgb('100f15'),rgb('453732'),rng.uniform(.027,.743))
  return m*f if rng.random()>.064 else rgb('6b6357')*.9
 for j in range(187):
  x=rng.uniform(-43.1,43.1)
  f=abs(x)/43.
  z=-91.-4.83*np.sin(x*.083+1.563)+rng.uniform(-6.,3.21)-3.4*(1.-f)
  basis=a.deform([x,float(face(x,z))-.3,z])
  h=np.sign(x)
  var=rng.normal(0.,4)
  offs=h*(10.+rng.normal()*.56)
  P=V([basis,basis+V([h*1.8,-5.11,-6.16]),[basis[0]*.995,-152.+48.*f**2,-119.+var],[basis[0]*.843,-157.+38.*f**2,-137.+var],[x*.93,-162.+22.*f**2,-162.+var],[x*.653,-168.+11.*f**2,-187+var*2.],[x*.224,-166.,-201.+var]])
  P[2:]+=rng.uniform(-4.33,4.33,(len(P)-2,3))
  flow(g,a,P,V([.72,2.87,4.543,5.029,4.34,2.758,.036])*rng.uniform(.617,1.27),haircol(),q=22,fan=.246,key=j)
 # dark sideburns narrowing below the ear, blending into cheek stubble
 for sign in [-1,1]:
  for j in range(46):
   x=sign*rng.uniform(53.,69.)
   z=rng.uniform(-44.,11.)
   y=float(face(x,z))
   base=a.deform([x,y-.185,z])
   r=rng.uniform(.38,1.01)
   pp=V([base,base+V([2.3*sign,-1.47,-4.]),[sign*(88.-7.5*r),-49.-16.*r,-59.+8.*r],[sign*(88.-11.1*r),-56.-19.*r,-79.+rng.normal()*6.],[sign*(75.-6*r),-58.-31.*r,-101.+rng.normal()*4.]])
   flow(g,a,pp,V([.52,2.22,2.78,2.41,.026])*r,haircol(),q=14,key=j)
 # flatten into a broad plait on the chest. Binding ends before the first cord.
 pp=V([[0,-164,-146],[0,-170,-168],[0,-173,-185],[.6,-181,-203],[1,-194,-221],[-1,-215,-248],[0,-233,-268],[2,-244,-283],[3,-245,-310]])
 plait(g,a,pp,[14,24,21,20,17,18,15,12,6],a.hair,a.hl,3.142,n=9)
 for ix in [3,7]:ferrule(g,a,pp[ix],pp[ix+1]-pp[ix-1],21 if ix==3 else 13.,17.2,'a77b4c')
 for j in range(22):
  P=pp[-1]+V([[0,0,11],[0,0,0],[0,-3,-14],[7,-3,-21.]])+rng.uniform(-8,8,(4,3))
  flow(g,a,P,[1.,4.326,3.859,.09],haircol(),q=12,key=j)
 locks(g,g.v[start:].copy(),9,rng,4,1.13)
 for h in g.v[start:]:
  t=step(-96,-212,(h[:,2]-a.H)/a.mm)
  g.weight([('jaw',1.-.915*t),('lock',.915*t)],h)

