"""The crown over the summit. A distant heroic vista and the well at its feet."""
from forest import *
home=V([0.,59.,2.])
lake_z=-1.34
def peak(g,rng,p,w,h,c,seed,n=19,q=15):
 # Glacial ridgelines, a sharp lip of snow on the eastern lee of each face.
 t,b=np.meshgrid(np.linspace(0,1,q),np.linspace(0,2*pi,n,endpoint=False),indexing='ij')
 rv=.723+.131*np.sin(b*5-seed+t*1.681)+.069*np.cos(9.*b+seed-t*4.)+.056*np.sin(3.*b+seed+t*1.61)
 rv*=w*((1.-t)**.814*.964+.033+.163*bell(t,.477,.173)+.076*bell(t,.879,.061))
 k=rng.uniform(-.229,.246);z=rng.uniform(.671,1.012)
 y=np.sin(b)*rv*z+w*.091*t
 x=np.cos(b)*rv+t*w*k+.048*w*np.sin(6.66*t+seed)
 H=h*t*(.959+.021*np.sin(6.34*t+seed)+.017*np.sin(8.*b+seed))
 q=p+np.stack([x,y,H],-1)
 s=.85+.096*np.cos(3.*b+seed)+.091*np.sin(b*7-t*2.241)
 snow=step(.694,.934,t-.069*np.sin(4.*b+seed)-.041*np.sin(11.*b+6.*t))*step(24.,68.,H)
 col=paint(rgb(c),rgb('c9d8de'),snow)*s[...,None]
 f=gridfaces(len(t),n,True);S=q.reshape(-1,3)
 v=S[f.ravel()]
 kl=np.arange(len(v)).reshape(-1,3)
 N=unit(normals(v,kl)*.52+.48*normals(S,f)[f.ravel()])
 g.mesh(v,kl,col.reshape(-1,3)[f.ravel()],71,norm=N)
def evergreen(g,rng,p,h,shade='284348',layers=6):
 # small Alpine conifers with jagged tiered edges
 a=np.arange(10)[None,:]*2.*pi/10
 t=np.arange(layers)[:,None]/layers
 g.tube([p-Z*.011*h,p+Z*h*.9],[.031*h,.006*h],'473536',67,n=5)
 twist0=a+rng.uniform(0,2*pi)
 for j in range(layers):
  t0=j/layers
  tw=twist0+j*.227
  R=h*.186*(1.-t0*.802)*rng.uniform(.817,1.076)
  radius=R*(1.+.185*np.cos(5.*a)+.091*np.sin(3*tw+5.*j))
  offset=.047*np.cos(a*5+t0*3.266)+.031*np.sin(tw*4+1.721)
  H=h*(.177+.638*t0+offset*(1.-t0*.673))
  P=p+np.stack([np.cos(tw)*radius,np.sin(tw)*radius,H],-1)[0]
  q=np.stack([P,p+V([.0,.0,h*(.656+.38*t0)])+.004*(P-p)],0)
  col=rgb(shade)*(.69+.27*t0+rng.uniform(.0,.22))
  g.grid(q,col,66)
def land(g):
 start(g,'海加尔山 / 峰峦与湖水',TREE,'high')
 rng=random_(391)
 for j in range(79):
  a=j*2.4-.625
  w=rng.uniform(18.,68.)
  h=rng.uniform(31.,92.)* (.63 if j%4==0 else 1.)
  p=home+circle(a)*rng.uniform(127.,243.)+V([0,0,-21.6])
  if p[1]<-11. and abs(p[0])<135.:continue
  peak(g,rng,p,w,h,rng.choice(['506179','655b67','48495d','565c6c','396269']),1.919*j,23,18)
 for i in range(23):
  a=i*2.399963
  p=home+circle(a)*rng.uniform(77.,139.)
  if p[1]<0 and abs(p[0])<61.:continue
  x,y=p[:2]
  w=rng.uniform(16.,39.)
  h=rng.uniform(12.,37.)
  peak(g,rng,p-Z*8,w,h,rng.choice(['454954','394551','3f4751','59515a']),.79*i,17,14)
  for l in range(8):
   v=circle(l*.947+i)
   evergreen(g,rng,p+v*w*.359+Z*h*.19,rng.uniform(6.,16.),rng.choice(['274554','203642','23433c']),4)
 # lake and its reflection surface
 def water():
  t,a=np.meshgrid(np.linspace(0,1,29),np.linspace(0,2*pi,82,endpoint=False),indexing='ij')
  x=t*236.*np.cos(a);y=t*236.*np.sin(a)
  p=np.stack([x,y,np.zeros_like(x)+lake_z],2)
  g.grid(p+V([0,8,0]),'1c6973',56,norm=np.broadcast_to(Z,p.shape))
 water()
def spring(g,rng,p,width,height,theta):
 d=circle(theta);v=circle(theta+pi/2)
 for j in range(6):
  w=width*(.184+rng.random()*.151)
  t,u=np.meshgrid(np.linspace(.0,1.,38),np.linspace(-1.,1.,9),indexing='ij')
  left=(j*.319-.868)*width
  length=height-p[2]+lake_z+height
  floor=p[2]-lake_z
  x=left+w*u*(1.-.431*np.sin(3.7*t))+.067*np.sin(u*12.+t*6.+j)
  y=-2.34*(1.-step(0.,.27,t)) +height*(.191*(t*2.-1.076*t*t)+.097*np.sin(.636*t)+.086*t)+.183*np.sin(6.22*u+2.126*t+j)+.072*np.sin(t*21.11+j)
  z=-floor*(.027*t+.981*t*t)+.111*np.sin(4.091*u+j)*t
  Q=p+v*x[...,None]+d*y[...,None]+Z*z[...,None]
  g.grid(Q,tone('548ead',.879+.124*j/6),63,False)
  if j%2==0:
   for k in range(4):g.tube(Q[:,k*2]+d*.047,.031,'659cc4',63,n=4)
  for m in range(4):
   q=Q[-1,4]+v*rng.uniform(-1.61,1.61)+Z*.061
   mosaic(g,q,V([w*1.167,w*.873,rng.uniform(.121,.524)]),'6897ae',63,m+j*1.251,I,9,6)
def island(g):
 start(g,'永恒之井 / 水崖与瀑布',TREE,'high')
 rng=random_(527)
 mosaic(g,home-Z*3.1,[35.,30.,7.7],'445053',71,2.381,rz(.071),68,17)
 # The east and west banks end in a pair of broken lips, fed by the pool.
 for j in range(33):
  a=2*pi*j/33
  p=home+circle(a)*(30.34+2.117*cos(3.717*j))
  height=rng.uniform(2.32,7.781)+3.423*(1.+sin(3*a))
  w=rng.uniform(2.931,6.921)
  q=p+Z*.61
  k=V([w*.836,w*1.314,height])
  mosaic(g,q-Z*height*.354,k,rng.choice(['6e686a','514852','654e4e','594a54','434447']),71,j,rz(a),18,11)
  mosaic(g,q+Z*height*.418,k*V([1.,.96,.271]),rng.choice(['364e31','486439','64703f']),51,j+.221,rz(a),14,9)
  for i in range(3):
   if j%4==2:continue
   loc=p+circle(a+pi/2)*rng.uniform(-2.7,2.72)-circle(a)*rng.uniform(.17,2.641)+Z*(height*.612)
   evergreen(g,rng,loc,rng.uniform(3.63,9.51),rng.choice(['354935','365644','235047','355359']),6)
  for i in range(3):
   loc=p+circle(a+.147*i)*(w+.214)+Z*(lake_z-2.51)
   mosaic(g,loc,[1.93,2.47,rng.uniform(.864,2.47)],'4a4b54',71,i+j*.43,rz(a),9,6)
 for a,h,w in [(-.982,11.4,2.391),(-2.121,12.15,2.184),(-2.23,11.421,1.143),(-1.479,8.93,1.873),(-.76,9.342,1.531),(-2.74,8.837,2.184),(-.163,10.146,2.283)]:
  p=home+circle(a)*36.1+Z*(h-2.081)
  mosaic(g,p-Z*h*.581,[6.812,w*1.371,h*.594],'51565a',71,a,rz(a),19,13)
  # Additional surface rivulets lie beneath the exterior cliffs.
def roots(g,rng):
 start(g,'诺达希尔 / 巨根与伤痕',TREE,'oak')
 colors=['604039','583735','724434','764e40','8f5540','764638','6c3d36','604035']
 for j in range(15):
  a=(j+.289)*2.*pi/15.+rng.uniform(-.069,.069)
  v=circle(a);n=circle(a+pi*.5)
  fac=rng.uniform(.734,1.178)
  R=rng.uniform(4.26,7.184)
  P=[]
  for x,y,z in [(7.,1.,34.),(9.,-.1,25.),(15.,-1.,19.),(23.,-1.,16.4),(30.,-.6,10.3),(36.,1.1,6.4),(43.,-.1,2.6),(51.,-1.2,-1.2),(56.,-.2,-3.34)]:
   P.append(home+v*x*fac+n*(y+rng.normal()*.911+(5.17-x)*sin(.81*j)*.221)+Z*(z+rng.normal()*.747))
  P=V(P);r=R*V([.37,.76,1.,.952,.785,.661,.395,.28,.131])
  if j in (4,8,14):P[-5:,2]+=V([.0,2.1,3.9,2.4,-1.])
  twist(g,P,r,rng.choice(colors),67,n=28,q=35,rng=j*.61,tex=.154,rib=.089,wave=.79)
  for s in range(6):
   phi=np.linspace(.0,1.637,9)+s*1.147+rng.normal()*.5
   d=(np.cos(phi)[:,None]*n+np.sin(phi)[:,None]*unit(.56*v+Z))
   path=P+d*r[:,None]*(.896+rng.uniform(-.086,.05))
   wk=rng.uniform(.134,.333)
   k0=67;c=rng.choice(colors)
   if s==3 and j%3==0:
    k0=65;c='7dc9a3';wk=.032
   twist(g,path,r*wk,c,k0,9,24,tex=.219,rng=s*1.719+j,rib=.073,wave=.746)
  for s in (-1,1):
   w=P[4]
   pts=V([w,w+v*4.18+n*4.*s-Z*.538,P[5]+n*7.64*s+Z*1.56,P[6]+n*9.13*s-Z*1.,P[6]+v*4.843+n*11.02*s-Z*5.])
   twist(g,pts,R*V([.46,.417,.333,.221,.104]),rng.choice(colors),67,15,18,rng=j*1.81+s,tex=.176)
  for t in range(5):
   loc=P[2+t//2]+n*rng.normal()*.711+Z*r[2+t//2]*.791
   mosaic(g,loc,V([4.311,3.21,1.427])*rng.uniform(.794,1.272),rng.choice(['355439','365333','324e3f','586037']),51,.473*j+t,rz(a),11,8)
def sap(g,rng):
 start(g,'诺达希尔 / 古老心材',TREE,'oak')
 colors=['693e37','654238','754233','683838','774941','804332','70433a','593635']
 # A long upright shaft below widely spread boughs.
 C=V([[0.,0.,.0],[-.04,.02,12.],[-1.66,.0,22.31],[-2.114,1.18,31.12],[-1.172,2.41,39.87],[.637,1.44,52.91],[1.84,-.653,65.13],[.01,-1.,74.726],[-2.,.5,82.14],[.341,-1.,91.37],[-1.,2.03,96.41]])
 C+=home;r=V([21.,18.32,13.82,11.83,10.17,10.111,11.776,9.341,6.11,4.218,.917])
 twist(g,C,r,'774b3a',67,122,104,tex=.119,up=Y,rib=.047,wave=.292,rng=.421)
 for i in range(37):
  phi=(i/37)*pi*2
  t=np.linspace(0,1,11)
  a=phi+t*.919+sin(i*4.21)*.187+np.cos(t*6.83+phi*3.11)*.082+.068*np.sin(t*9.441+i*4.17)
  n=V([circle(x) for x in a])
  rad=r*(.933+rng.normal(0,.054,11))
  Q=C+n*rad[:,None]
  wd=r*(.103+.119*rng.random(11))
  twist(g,Q,wd,rng.choice(colors),67,n=15,q=74,rng=i*3.71,tex=.16,wave=.523,rib=.046)
  for j in range(3):
   a0=a+(.081*j-.071)+.047*np.cos(t*7.42+j)
   side=V([circle(x) for x in a0])
   path=C+side*(rad+wd*.828)[:,None]
   if j==0 and i%6==1:
    k,c,w=65,'9dffcd',.054
   else:k,c,w=67,rng.choice(colors),.14+rng.random()*.074
   twist(g,path,wd*w,c,k,7,42,rng=i*.964+j,tex=.18)
 # A split narrows into the living bark. Narrow green lines mark new growth.
 for i in range(7):
  t=np.linspace(0,1,17);a=-2.36+i*.292+.071*np.sin(t*11.141+i*3.61)+t*.33
  Q=CubicSpline(np.linspace(0,1,len(C)),C)(.212+t*.437)
  rd=PchipInterpolator(np.linspace(0,1,len(C)),r)(.212+t*.437)
  P=Q+V([circle(x) for x in a])*(rd*1.11)[:,None]
  twist(g,P,.053*np.sin(.116+t*2.958),'48937a' if i%2 else '88c79a',65,6,36,rng=i)
 return C
def leaves_mass(g,rng,p,r,col,sd,n=145):
 # Turbulent, scalloped surface underneath separate sprays of leaves.
 R=rz(sd*3.736)@ry(.18*sin(sd*1.49))
 v=sphgrid(14,10)
 x,y,z=np.moveaxis(v,2,0)
 h=1.+.116*np.sin(7*x+sd+4*y+z*9)+.081*np.cos(11.*y+4.72*x-6*z+sd)+.091*np.sin(7.1*y+z*2.81)
 verts=(v*h[...,None])*r
 mesh=p+verts@R.T
 c=rgb(col)*np.maximum(.11,.735+.332*z+.37*(h-1.))[...,None]
 g.grid(mesh,c,75)
 for block in range(2):
  m=n//2
  a=unit(rng.normal(size=(m,3)))
  a[:,2]*=.726
  d=unit(a+rng.normal(size=a.shape)*.567)*rng.uniform(.106,.284,(m,1))*r[0]
  q=p+a*r*rng.uniform(.79,1.096,(m,1))@R.T
  leaflets(g,q,d,rng.uniform(.042,.133,m)*r[0],rgb(col)*rng.uniform(.654,1.339,(m,1)),k=66)
def branches(g,rng,C):
 start(g,'诺达希尔 / 六层枝桠与垂藤',TREE,'oak')
 sub=[]
 colors=['693a32','583539','513238','67403b','755142','6a413e']
 hues=['1e4543','294e43','45654b','35665a','36645a','42664f','404b5a','225455','195849','48694f','4c6664']
 for i in range(24):
  k=i//8
  angle=i*2.399963+1.43
  v=circle(angle);n=circle(angle+pi*.5)
  length=(1.-k*.177)*rng.uniform(59.,86.)
  h=rng.uniform(9.,24.)+k*2.36
  startpt=C[5+k]+v*(3.04+rng.random())+Z*(rng.uniform(-5.761,4.71)+k*.31)
  rise=V([.0,.181,.420,.483,.576,.72,.992,1.])[None,:]
  depths=V([.0,.04,.191,.319,.59,.713,.885,1.])
  P=startpt+v*(depths*length)[:,None]+Z*(rise.T*h+np.sin(depths*pi*.916)[:,None]*4.123)+n*(np.sin(depths*pi*2.2+1.6*i)*2.954)[:,None]
  P+=rng.normal(0,1.311,P.shape)
  wd=V([1.08,.981,.813,.657,.548,.433,.248,.117])*rng.uniform(4.15,6.777)
  twist(g,P,wd,rng.choice(colors),67,18,33,rng=i*1.531,rib=.081,wave=.541,tex=.149)
  for j in range(4):
   a=j*1.371+.11
   U=n*cos(a)+Z*sin(a)
   path=P+wd[:,None]*(U+rng.normal(0,.127,P.shape))*.94
   twist(g,path,wd*.228,rng.choice(colors) if j<3 else '3b583b',67 if j<3 else 51,8,22,rng=j+i*.234,tex=.168)
  for j in range(2,8):
   side=1 if j%2==0 else -1
   base=P[j]
   end=base+v*(rng.uniform(.06,.163)*length)+n*side*rng.uniform(7.91,16.837)+Z*rng.uniform(6.,18.743)
   path=V([base,mix(base,end,.27)+n*side*1.744+Z*2.381,mix(base,end,.61)+v*2.33+n*2.,end-Z*1.91,end])
   twist(g,path,V([1.,.836,.59,.343,.15])*min(3.982,wd[j]*.827+.686),rng.choice(colors),67,11,16,rng=i*3.435+j,tex=.197)
   sub.append((end,rng.uniform(9.941,18.941),rng.choice(hues)))
   for kk in range(3):
    O=path[1+kk]
    b=O+v*rng.uniform(2.,12.)+n*side*rng.uniform(-6.72,8.26)+Z*rng.uniform(4.,9.)
    twist(g,[O,mix(O,b,.42)-Z*1.17,b],[1.321,.681,.113],rng.choice(colors),67,8,9,rng=j*9.83+k+kk,tex=.247)
    if kk%2==0:sub.append((b,rng.uniform(6.041,11.342),rng.choice(hues)))
  # a loose curtain of moss descending below some of the branches
  for h0 in range(4):
   a0=rng.integers(3,8);pos=P[a0]+rng.normal(size=3)*wd[a0]*.55
   t=np.linspace(.0,1.,12)
   f=rng.uniform(4.31,14.714)*t
   path=pos-Z*f[:,None]+n*(.616*np.sin(6.7*t+i))[:,None]+v*(.42*np.sin(8.67*t+h0))[:,None]
   g.tube(path,.234-.163*t,'314a31',67,n=5)
   leaflets(g,np.repeat(path,5,axis=0),rng.normal(size=(60,3))*.626-Z*.858,rng.uniform(.24,.373,60),rng.choice(hues),k=66)
 for j in range(20):
  a=j*2.4
  p=C[-1]+circle(a)*rng.uniform(1.,22.)+Z*rng.uniform(-2.,9.)
  sub.append((p,rng.uniform(6.,13.6),rng.choice(hues)))
 start(g,'诺达希尔 / 新叶',TREE,'oak',1)
 global canopies
 canopies=sub
 for j,(p,r,c) in enumerate(sub):
  R=r*V([1.,.824,rng.uniform(.421,.771)])
  leaves_mass(g,rng,p,R,c,j,92 if r>=10 else 54)
  for z in range(4):
   a=j*1.37+z*pi*.5
   loc=unit(circle(a)-Z*rng.uniform(.23,1.21))*R*rng.uniform(.71,1.082)
   pt=p+loc
   rad=rng.uniform(.041,.336)
   orb(g,pt,rad,rng.choice(['fcd688','95efea','7ccccb']),68,5,4)
def garden():
 g=Skin();rng=random_(9134)
 land(g);island(g);roots(g,rng);C=sap(g,rng)
 branches(g,rng,C)
 from valley import pines
 pines(g,canopies)
 finalize(g,'garden')
if __name__=='__main__':garden()
