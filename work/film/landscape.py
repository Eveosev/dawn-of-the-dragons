from craft import *
# Layer bitfield 1 highlands, 2 summit, 4 N, 8 T, 16 Z, 32 D, 64 vision, 128 astrolabe, 256 flock, 512 rift, 1024 spell
stone='394854'; warm='976138'; gild='d2a662'; ice='afc5cf'
rng=random.Random(809);rand=rng.random
def ridge(g,foot,w,h,n=43,m=19,c='344960',kind=8):
 o=V(foot)
 ph=np.arange(n)*pi*2/n;rr=np.random.default_rng(rng.randrange(999999))
 t=np.linspace(0,1,m)[:,None]
 ridge=rr.uniform(.68,1.2,n)+.172*np.sin(5*ph+rand()*3)+.102*np.sin(10*ph)
 d=V(rand()-.5,rand()-.5)*.53
 t=np.clip(t+rr.uniform(-.25/m,.25/m,(m,n)),0,1)
 rad=np.maximum(.006,(1.-t)**(.69+.44*rand()))*(ridge[None,:]+rr.uniform(-.114,.128,(m,n)))
 v=ph[None,:]+.161*t+rr.uniform(-.028,.028,(m,n))
 A=np.stack([(np.cos(v)*rad+d[0]*t)*w,(np.sin(v)*rad*.882+d[1]*t)*w,h*t],2)
 cc=tone(c,1)*(.81+rr.random((m,n,1))*.316)
 A[:,:,2]+=rr.normal(0,.011*h,(m,n))+np.sin(13*ph[None,:]+t*7.3)*.073*h*t**.815
 A[:,:,:2]+=rr.normal(0,.029*w,(m,n,2))*(1.-.92*t[...,None])
 g.grid(A+o,cc,kind,loop=True)
def rock(g,p,r,c,kind=8,n=7):
 ph=np.arange(n)*2*pi/n+rand()*1.381
 d=np.array([.71+.5*rand() for i in range(n)])
 R=rz(rand()*6.28)@rx(rand()*.31)@ry(rand()*.5)
 vs=[]
 for z,s in ((-.8,.94),(.057,1.),(.824,.61),(1,.05)):
  vs.append([V(cos(t)*f*s,sin(t)*f*s,z+(.16*rand() if z<.9 else .0))*V(r) for t,f in zip(ph,d)])
 g.grid(V(vs)@R.T+V(p),c,kind,flat=True)
def pine(g,p,h,detail=True):
 n=21 if detail else 11;t=np.arange(n)*2*pi/n
 origin=V(p);dx=V(rand()-.5,rand()-.5,0)*.149
 rows=[];cc=[]
 for i in range(10 if detail else 7):
  a=i/(10 if detail else 7);l=.181+.78*a;w=.168*(1.-a*.908)
  for z,r in [(l-.024,.13*w),(l,w),(min(1.,l+.194*(1.-.66*a)),.014*w)]:
   v=t+1.916*i+rand()*.167
   wv=V([.29+1.21*rand() for j in range(n)])*r
   d=V([z+.074*rand()+(rand()-.549)*a*.029 for j in range(n)])
   P=np.stack([np.cos(v)*wv,np.sin(v)*wv,d],1)+dx*d[:,None]
   rows.append(P*h+origin);cc.append(tone('1b3439' if r>.56*w else '355054',.726+.265*rand())*np.ones((n,3)))
 g.grid(V(rows),V(cc),10)
 if detail:g.tube([p,origin+V(0,0,.74*h)+dx*h*.7],[.029*h,.014*h],'241e24',10,n=6)
def peaks(g):
 g.group('海加尔 · 雪线',1,'山.');rr=random.Random(87)
 for count,dist,h,size,offset in [(32,130,56,47,0),(27,84,41,31,.13),(21,48,24,19,.042)]:
  for j in range(count):
   a=j*2*pi/count+offset;D=dist*(.81+.33*rr.random())
   center=V(cos(a)*D,sin(a)*D,-15-5*rand())
   H=h*(.58+.81*rand())+3
   if abs(a-1.29)<.176:H*=.42
   if abs(a-pi)<.36:H*=.44
   ridge(g,center,size*(.71+.64*rand()),H,29,17,rr.choice(['3e5667','385365','324558','4d6079']))
   if j%2==0:ridge(g,center+V(6,4,1),size*.43,H*.892,21,12)
 # high approach
 for j in range(27):
  p=V(-24.-rand()*152,(-1 if j%2 else 1)*(14+36*rand()),-31.)
  H=19+rand()*32
  ridge(g,p,13+rand()*13,H,21,12)
 for i in range(20):
  a=pi*2*i/20;r=26.+rand()*9.06;p=V(cos(a)*r,sin(a)*r,-14.685)
  h=(12.+rand()*4 if i%4 else 22.+rand()*6)
  if abs(a-pi)<.32:h=7.
  ridge(g,p,8.+rand()*6,h,24,12,'293745')
  for j in range(14):
   A=a+(.5-rand())*.6;d=r+.28+rand()*6
   tree=V(d*cos(A),d*sin(A),p[2]+h*.49)
   pine(g,tree,rr.uniform(3.8,11.6),j%4==0)
 for j in range(12):
  a=2*pi*(j+.17)/12;rr1=20.8+4.5*rand()
  peak=V(rr1*cos(a),rr1*sin(a),-10.)
  if j in (5,6,9,10):continue
  rock(g,peak,V(4.,5.,10.7),'2b3749')
  for i in range(5):
   pt=peak+V(rand()*4-2,rand()*4-2,7.2)
   pine(g,pt,3.+rand()*6.)
def tile(g,a,b,r0,r1,top,bot,c,rad=.019,n=7):
 r0=max(r0,.066)
 pp=[]
 for z,d in [(bot,.029),(top-.045,.0),(top,rad)]:
  aa=np.linspace(a+d/r0,b-d/r0,n)
  bb=np.linspace(a+d/r1,b-d/r1,n)
  P=[[(r1-d)*cos(f),(r1-d)*sin(f),z] for f in bb]+[[(r0+d)*cos(f),(r0+d)*sin(f),z] for f in aa[::-1]]
  pp.append(P)
 F=gridfaces(3,2*n,True);B=4*n;face=[]
 for i in range(n-1):
  j=B+2*n-1-i;face+=[[B+i,B+i+1,j],[j,j-1,B+i+1]]
 g.mesh(V(pp),np.vstack((F,face)),c,0,flat=True)
def rune(g,loc,R,size,k=3,c=gild,seed=0):
 sym=[[(0,1),(.07,.62),(.59,.12),(0,-.61),(-.59,.12),(-.07,.62),(0,1)], [(-.4,.61),(0,.861),(.42,.61),(-.4,-.61),(0,-.861),(.42,-.61),(-.4,.61)],[(-.52,.01),(0,1),(.52,.01),(0,-1),(-.52,.01)],[(0,.85),(-.45,-.256),(.45,-.256),(0,.85)],[(0,-.9),(-.12,-.474),(-.621,.23),(.0,.0),(.62,.284),(.0,.916),(-.621,.23)]][seed%5]
 g.tube([V(loc)+R@V(x*size,y*size,0) for x,y in sym],.041*size,c,k,n=6)
 g.tube([V(loc)+R@V(0,-.51*size,0),V(loc)+R@V(0,.397*size,0)],.032*size,c,k,n=5)
def streamer(g,p,h,ang,w):
 # split fabric banner
 R=rz(ang);p=V(p)
 g.tube([p,p+Z*h*1.28],[.117,.056],warm,3,n=8)
 g.tube([p+Z*h,p+Z*h+R@Y*w*1.22],.06,gild,3,n=7)
 for j in range(2):
  m,n=24,7;u,v=np.meshgrid(np.linspace(0,1,m),np.linspace(0,1,n),indexing='ij')
  v=.084+v*.469+j*.479
  z=h-u*(.477*h+.119*h*np.sin(pi*v*2)+.082*rand()*v)
  A=np.stack([.11*np.sin(13*v+6*u)*u+.65*u**2,v*w,z],2)
  col=tone('962d22',1)*np.ones_like(A);col[(v-.084-j*.479<.02)|(v-.084-j*.479>.45)]=tone('edab51',1)
  col[(u>.8)&(u<.844)]=tone('efa550',1)
  g.grid(p+A@R.T,col,11,False,aux=np.stack([u,v,u*0],2))
def summit(g):
 g.group('至高峰 · 青铜日晷',2,'殿.')
 for i in range(24):
  a=pi*2*i/24;rad=14.3+rand()
  s=(2.412+rand()*1.744,2.824+rand(),10+rand()*5)
  rock(g,[cos(a)*rad,sin(a)*rad,-s[2]-.9],s,'3c4b55',8)
 g.tube([[0,0,-24],[0,0,-5],[0,0,-.77],[0,0,-.115]],[10,15.8,16.2,15.18],'26333f',0,n=100)
 for r0,r1,n in [(.038,1.96,6),(1.96,4.636,16),(4.636,7.80,24),(7.80,11.27,32),(11.27,13.53,42),(13.53,15.36,42)]:
  for j in range(n):
   a=(j+.212)*tau/n;b=a+tau/n
   tile(g,a+.001,b-.001,r0,r1,-.011+rand()*.019,-.33,tone('475360',.739+rand()*.345),.016,9)
 for r,sz in [(1.896,.032),(2.038,.023),(4.581,.045),(4.732,.026),(7.52,.042),(7.729,.035),(8.17,.019),(10.8,.029),(11.32,.042),(13.38,.069),(13.57,.043),(15.12,.092)]:
  g.ring([0,0,-.016],r,sz,gild,3,n=155)
 for i in range(120):
  a=i*tau/120;R=rz(a)
  g.box(R@V(7.907,0,.005),[.162 if i%5 else .374,.019 if i%5 else .051,.012],gild,3,R)
  g.box(R@V(13.167,0,-.001),[.142 if i%5 else .328,.024 if i%5 else .082,.014],gild,3,R)
 for j in range(12):
  R=rz(j*tau/12)
  p=R@V(9.432,0,.014);g.ring(p,1.021,.019,gild,3,n=40)
  rune(g,p,R@rz(pi/2),.863,3,gild,j)
  for s in (-1,1):
   g.tube([R@V(2.0,s*.05,.009),R@V(5.168,s*.836,.009),R@V(7.377,s*.025,.009)],.022,gild,3,n=5)
 for j in range(330):
  a=rand()*tau;r=10.977+rand()*4.343 if j<250 else rand()*10.
  sz=.02+rand()**4*(.071 if j>=250 else .63)
  rock(g,V(r*cos(a),r*sin(a),.003),[sz,sz*.67,sz*.62],rng.choice(['3f4953','7a8183','515867']),0,n=5)
 # broken stone and brass arch behind the figures
 O=V(-1,12.86,.15);R=rx(pi/2)
 for l,r in enumerate([8.366,9.052,10.016]):
  for a,b in ([(.005,1.117), (1.502,1.686),(2.027,pi-.006)] if l==2 else [(-.06,pi+.06)]):
   g.ring(O,r,.21 if l==2 else .094,warm if l==1 else gild,3,R,n=94,m=9,ab=(a,b))
 for i in range(42):
  f=i*pi/41
  if 1.069<f<2.1:continue
  v=V(cos(f),0,sin(f));p=O+v*9.27
  g.box(p,[.817,.27,.324],stone,0,ry(-f))
  g.box(p-Y*.273,[.81,.038,.044],gild,3,ry(-f))
 for j in range(19):
  t=(j+1)*pi/20
  p=O+V(cos(t),0,sin(t))*8.72
  g.box(p,[.38,.082,.067],gild,3,ry(-t))
  if j in [2,5,9,13,16]:
   g.tube([p,p-Z*1.66],.018,gild,3,n=5)
   g.ring(p-Z*1.92,.266,.03,gild,3,R,n=22)
   g.tube([p-Z*1.647,p-Z*1.987,p-Z*2.33],[.002,.137,.002],'f0ab53',6,n=6)
 for j,a in enumerate([.12,.47,.717,2.372,2.677,3.61,4.09,5.61,5.99]):
  h=rng.choice([2.44,3.36,5.457,7.272])
  p=V(14.01*cos(a),14.01*sin(a),0)
  R=rz(a)
  g.tube([p-Z*.36,p+Z*.392,p+Z*(h-.542),p+Z*h,p+Z*(h+1.05)],[1.192,.975,.562,.633,.01],stone,0,n=7)
  for f,sz in [(.27,1.01),(.68,.851),(h-.605,.655),(h-.222,.69)]:
   g.ring(p+Z*f,sz,.061,gild,3,n=7)
  rune(g,p-R@V(.751,.0,-h*.55),R@ry(-pi/2)@rz(pi/2),.571,6,'eba255',j)
  if j in (1,2,3,5,7):
   streamer(g,p+R@V(0,.871,.076),h+1.682,a,1.19)
tau=2*pi
