from regalia import *
from drape import weave,lathe,lineTrim
from scipy.spatial.transform import Rotation as Rot
# Mechanical, textile and feather details in the rest pose
def drop(g,Q,w,col,metal,stone,bias=0):
 B=Q-Z*w*.27
 g.ring(B,[w*.436,w*.844],w*.061,col,3,rx(pi/2),n=40,m=6)
 for s in [-1,1]:
  P=V([[0,0,1.56],[.28,-.053,.77],[.438,-.076,.282],[.316,-.052,-.43],[.0,-.039,-1.246]])*V(s,1,1)*w+B
  g.tube(P,V([.006,.069,.046,.061,.009])*w,metal,3,q=16,n=6)
  for j in [1,2,3]:g.orb(P[j],V([w*.079]*3),metal,3,n=7,m=5)
 lozenge(g,B,w*.751,w*.413,stone,28)
 lozenge(g,B-.938*w*Z,w*.224,w*.077,metal,3)
def ribbon(g,centers,widths,col,mat,curl=.0,folds=.0026,waves=3.14,density=3.,n=21,q=40,axis=Y,phase=0.,mix0=.97,gold='',hem=.002,relief=0.):
 C=samples(centers,q);T=unit(np.gradient(C,axis=0))
 if np.ndim(axis)>1:axis=unit(samples(axis,q))
 else:axis=np.broadcast_to(axis,C.shape)
 W=unit(np.cross(axis,T));A=unit(np.cross(T,W))
 if not np.ndim(widths):widths=[widths]*len(centers)
 r=samples(widths,q,'pchip')
 t=np.linspace(0,1,q)[:,None];v=np.linspace(-1,1,n)[None,:]
 spin=curl*(t-.5)+.068*np.cos(t*13.+phase)
 U=W*np.cos(spin)+A*np.sin(spin);D=A*np.cos(spin)-W*np.sin(spin)
 d=folds*(np.sin(v*(pi*waves)+t*7.46+.46*np.cos(13.*t+phase)+phase)+.68*np.sin(v*5.82-t*5.46)+.61*np.sin(v*17.3+1.92*np.sin(t*11.+v*.417)+.66))
 roll=relief*(1.-v**2)
 Q=C[:,None,:]+U[:,None,:]*(r[:,None]*v)[:,:,None]+D[:,None,:]*(d+roll)[:,:,None]
 T=np.cumsum(np.linalg.norm(np.diff(C,axis=0),axis=1))
 u=np.concatenate([[0],T])[:,None]*density
 w=v*r.mean()*density
 aux=np.stack(np.broadcast_arrays(u,w+.5,t*0+mix0),-1)
 c=tone(col,1)*(.896+.047*np.sin(v*11.-t*8.)+.043*np.sin(v*3.-t*6.4))[:,:,None]
 g.grid(Q,c,mat,loop=False,aux=aux)
 if gold:
  for ix in (0,-1):
   g.tube(Q[:,ix],hem,gold,3 if mat!=42 else 24,n=5)
 return Q
def feather(g,start,end,up,rng,w,eu=.53,shine=False):
 up=unit(up);d=V(end)-V(start)
 axis=unit(np.cross(d,up));n=unit(np.cross(axis,d))
 t=np.linspace(0,1,10)[:,None,None];v=V([-1.,-.68,-.21,0,.23,.71,1])[None,:,None]
 wide=np.maximum(.012,(1.-t)**.62*np.sin(.15+2.91*t)**.637*1.596)
 offset=w*rng.uniform(-.74,.623)*np.sin(t*pi)
 keel=np.sin(pi*t)**.63*w*(.314+.721*eu)-t*t*w*.226
 wave=np.sin(4.32*t+v+rng.uniform(0,pi))*t*v*w*.174
 Q=start+t*d+axis*(w*wide*v+offset)+n*(keel+wave+w*.384*wide*(1.-abs(v)**.65))
 Q+=unit(d)*w*wide*abs(v)*(.246-.39*t)
 col=rng.choice(['1d4240','254542','223942','182e35','265454','193531'])
 H=step(.35,1.,t)
 C=rgb(col)*(.872+.452*t+.106*v)
 C=paint(C,rgb('818d4c' if shine else '41787a'),(abs(v)*H*.37+H**2*.53)[...,0])
 C=paint(C,rgb('d7b867'),step(.87,1.,t[...,0])*float(shine)*.637)
 aux=np.stack(np.broadcast_arrays(t[...,0],v[...,0],t[...,0]*0+rng.uniform(0,1)),-1)
 g.grid(Q,C,34,False,aux=aux)
 g.tube(Q[:,3]+n*.00042,np.linspace(.00119,.00017,len(Q)),rng.choice(['bf9854','967544','7f8358']) if shine else '435f5c',3 if shine else 34,n=4)
 return Q
def plumage(g,a,B):
 rng=np.random.default_rng(917)
 z=a.shoulder[2];O=Z*z
 # feather cape settling down and out from a high front cusp, a lighter second layer projecting
 for s,sd in sidePairs():
  # Lapels supporting the plumage
  body=[(.082,.091,.038),(.137,.034,.047),(.149,-.031,.026),(.134,-.097,-.053),(.094,-.143,-.116),(.067,-.161,-.189),(.027,-.162,-.265),(-.018,-.166,-.339)]
  def front(P):return V(P)*[s,1,1]+O
  Q=front(body)
  G=ribbon(g,Q,[.043,.081,.102,.094,.084,.087,.073,.064],a.coat,23,curl=.27,folds=.005,axis=V([[.5*s,.4,.6],[s,0,.73],[s,-.3,.52],[s,-.87,.5],[s,-1,.4],[s*.71,-1,.2],[s*.47,-1,.0],[s*.23,-1,.1]]),gold=a.gold)
  for li in range(3):
   for j in range(16):
    t=(j+.7)/16
    q=t*1.714-.274
    X=.053+.113*cos(q)*(.75+.141*li)
    Y=.021-.201*sin(q)
    Z0=.03-.194*t**1.58+.015*li
    root=front([X-.016*li,Y-.019*li,Z0])
    end=root+V([s*(.115+.013*li-.033*t),-.041-.019*li,-.127+.096*li*.49-.068*t])*(1.047+.061*rng.random())
    end[1]=min(end[1],-.033-.166*t)
    feather(g,root,end,unit([s*.6,-.83,.34+.72*(1-t)]),rng,.024+rng.uniform(.0,.01),.36,li==2 or j%4==1)
  # long narrow feathers inward, held with a cord of gold
  for j in range(9):
   h=j/8
   P=front([.127-.101*h,-.137-.032*sin(h*1.73),-.034-.142*h])
   end=P+V([s*(.065+.026*h),.0,-.157])
   feather(g,P,end,unit([s*.4,-.98,.3]),rng,.0211,.74,j%2==0)
  pts=front([[.067,.012,.046],[.074,-.054,.023],[.065,-.091,-.001],[.046,-.129,-.045],[.036,-.146,-.084],[0,-.179,-.132]])
  for j in range(3):
   q=pts+V([s*.008,-.007,-.012])*j
   g.tube(q,[.0022 if j<1 else .000981]*len(q),a.gold,3,q=31,n=6)
   for i in range(4):
    chain(g,q[i+1],q[i+2],.00083,a.cream,.005+.003*j)
  for hp in range(4):
   p=front([.066-.011*hp,-.121-.025*hp,.009-.046*hp])
   lozenge(g,p,.012-.001*hp,.0044,a.gold,3,ry(s*.318))
 drop(g,O+V([0,-.219,-.137]),.041,a.cream,a.gold,'49a585')
 drop(g,O+V([0,-.22,-.218]),.019,a.cream,a.gold,'42888a')
def laminae(g,B,a,shoulder=False):
 # flowing rows of individually lipped lamellar scales
 rng=np.random.default_rng(73)
 Step=4 if shoulder else 13
 n=.017 if not shoulder else .0147
 for j in range(Step):
  for i in range(-11,12):
   f=i+(j%2)*.5
   ang=f*.143
   if shoulder:ang*=1.394
   if abs(ang)>1.39:continue
   if shoulder:
    dP=V([.103*sin(ang),-.118*cos(ang),.011-j*.018])
    Z0=B+dP;N=unit(dP*V([1.,1.,.162]))
    d=unit(-Z+.21*N)
   else:
    uv=21.5+(j-5.5)*1.17
    A=int(uv);l=uv-A
    p=((1.-l)*B[A]+l*B[A+1])
    t=ang*len(p)/(2*pi)
    idx=int(np.floor(t));lt=t-idx
    normal=V([sin(ang),-cos(ang),.0])
    Z0=mix(p[idx%len(p)],p[(idx+1)%len(p)],lt)+.011*normal
    N=unit(normal+V([.0,.0,.312*sin((j-5)*.48)]));d=unit(-Z+.059*N)
   q=unit(np.cross(N,d))
   R=V([-.015,-.009,.007,.015,.021,.025])[:,None,None]
   v=V([-1.,-.851,-.42,.0,.42,.85,1.])[None,:,None]
   w=V([.71,1.,1.02,.91,.613,.019])[:,None,None]*n
   h=V([-.003,.002,.006,.008,.009,.01])[:,None,None]
   Q=Z0+R*d+w*q*v+(h+.0021*(1.-abs(v))-.0025*(abs(v)**4))*N
   c=mix(rgb('49121c'),rgb('8d2b2b'),rng.uniform(.31,.89))*(.82+.23*(1.-abs(v))+.154*R/.026)
   g.grid(Q,c,35,False)
   if j%2 and i%3==0:
    Q1=np.concatenate([Q[1:,-1],Q[-2:0:-1,0]])
    g.tube(Q1,.000783,'97603c',3,n=5)
def regent(g,a,B):
 O=Z*a.shoulder[2]
 laminae(g,B,a)
 def flute(P,ang,t):
  P[:,:,2]+=t**2*(.044-.032*np.cos(ang)-.029*bell(np.cos(ang),1.,.172))
  P[:,:,1]-=.033*(1.-t)*np.maximum(.0,np.cos(ang))
  return P
 Q=lathe(g,O+Z*.025,[[-.121,.194,.132],[-.108,.187,.126],[-.073,.164,.102],[-.038,.141,.094],[-.019,.09,.082],[.025,.074,.078],[.048,.09,.093]],a.coat,35,n=82,q=27,mod=flute)
 for j in [1,4,21,24,26]:lineTrim(g,Q[j],a.gold,.0034 if j in (1,24,26) else .00196,True)
 for s,sd in sidePairs():
  def fp(P):return V(P)*V([s,1,1])+O
  for j in range(2):
   pp=fp([[.197,.027,.035],[.193,-.051,.01],[.153,-.122,-.069],[.102,-.155,-.096],[.047,-.161,-.119],[0,-.173,-.179]])
   if j==1:pp+=V([[0,0,0],[-.013,0,-.026],[-.02,0,-.018],[-.018,-.008,-.031],[-.011,-.021,-.028],[0,-.021,-.023]])*[s,1,1]
   G=ribbon(g,pp,[.022,.024,.018,.012,.009,.005],a.cream,43,axis=V([[s,0,1],[s,-.6,1],[s,-1,.5],[s*.4,-1,.4],[s*.1,-1,.3],[.0,-1,.204]]),folds=.00126,n=11,q=31,relief=.0032,density=7.2,gold=a.gold)
  for i in range(3):
   p=fp([[.04,.0,.058],[.061,-.073,.045],[.053,-.088,.019],[.039,-.118,-.046],[0,-.162,-.09]])+s*X*i*.006
   p[1:,2]-=.009*i
   g.tube(p,V([.00022,.0038,.0026,.00197,.00041]),a.gold,3,n=7,q=26)
  p=fp([[0,-.169,-.224],[.049,-.198,-.161],[.085,-.18,-.146],[.127,-.163,-.182],[.145,-.132,-.235],[.112,-.132,-.292],[.066,-.169,-.32],[.031,-.192,-.299],[.051,-.193,-.261],[.077,-.189,-.27]])
  for j in range(1):
   P=samples(p,61)+Y*.002-X*s*j*.008-Z*j*.008
   P[:,1]+=step(-.19,-.30,P[:,2]-O[2])*.028
   g.tube(P+Y*.013,V(np.linspace(.0126,.0047,len(P))),"642426",35,n=8)
   g.tube(P,np.linspace(.0041,.001423,len(P)),a.gold,3,n=6)
   for r in range(1,57,7):
    d=P[r+3]-P[r];g.plate(P[r],d*.723,-Y,.0061,.002,a.gold,3)
  for j in range(6):
   q=fp([.016+j*.013,-.173+j*.00061,-.137-j*.009])
   v=V([s*(.038+j*.006),-.003+j*.004,.073-.011*j])
   g.plate(q,v,-Y,.011,.005,a.gold,3,1)
 drop(g,O+V([0,-.203,-.192]),.043,a.cream,a.gold,'d33924')
def shoulder_mantle(g,a,s,B):
 k=a.k;c=a.gold
 cover=[(.108,.091,.022),(.112,.014,.048),(.111,-.079,.029),(.109,-.128,-.036),(.1,-.154,-.099),(.076,-.174,-.2),(.046,-.164,-.294),(.025,-.145,-.406)]
 def front(P):return V(P)*[s,1,1]+Z*B[2]
 p=front(cover)
 if k=='K':
  p[:,0]+=s*V([0,.001,.014,.028,.024,.012,-.006,-.016])
  p[:,2]+=V([0.,.017,.014,0,0,0,0,0])
  p[:,1]-=.012
 w=V([.051,.079,.085,.079,.065,.061,.057,.032])
 normals=V([[.13*s,.79,1],[.11*s,.216,1],[.28*s,-.8,1],[.42*s,-1,.48],[.43*s,-1,.29],[.21*s,-1,.1],[.11*s,-1,0],[.12*s,-1,.0]])
 M=ribbon(g,p,w,'e5eaf3' if k=='K' else 'e6c99c',41 if k=='K' else 40,density=2.15,n=27,q=51,curl=.052,folds=.00183 if k=='K' else .0067,axis=normals,phase=s,mix0=.917,gold=c,relief=.008)
 g.tube(M[:,3],.001135,a.cream,3,n=5)
 g.tube(M[:,-4],.001135,a.cream,3,n=5)
 if k=='K':
  # turned back stiff lapels
  T=front([[.037,.08,.115],[.097,.071,.136],[.114,.015,.124],[.126,-.068,.106],[.086,-.105,.026],[.062,-.144,-.052],[.019,-.192,-.18],[.0,-.181,-.246]])
  L=front([[.03,.067,-.031],[.084,.067,-.041],[.076,.014,-.033],[.067,-.078,-.031],[.044,-.127,-.063],[.027,-.16,-.118],[.0,-.19,-.214],[.0,-.177,-.251]])
  t=np.linspace(0,1,47)[:,None,None];v=np.linspace(0,1,16)[None,:,None]
  U=samples(T,len(t))[:,None,:]*(1.-v)+samples(L,len(t))[:,None,:]*v
  U+=V([.021*s,-.017,0])*np.sin(pi*v)*(1.-t)
  aux=np.stack(np.broadcast_arrays(t[:,:,0]*1.51,v[:,:,0]*.74,.89+v[:,:,0]*0),-1)
  g.grid(U,'d4cfd6',41,False,aux=aux)
  for j in [0,1,13,15]:
   lineTrim(g,U[:,j],'a88958' if j>1 else c,.00131 if j else .0027)
  G=np.stack([U[:,0],U[:,0]+Y*.004-X*s*.003,U[:,0]+Y*.007-X*s*.006],1)
  g.grid(G,'654025',24,False)
 return p
def star(g,Q,w,a):
 rank=rz(.088)@rx(1.487)
 q1=Q-rank[:,2]*.009
 for i in range(3):
  t=i*.836+.21
  R=rank@rz(t)
  g.box(q1,[w*.728/(1+i*.1)]*2+[.008],['352e2f','8d7761','4b6580'][i],24 if not i else 3,R)
  vv=np.arange(5)*pi*.5+pi*.25
  G=q1+(R@np.stack([np.cos(vv)*w,np.sin(vv)*w,vv*0+.008],0)).T
  lineTrim(g,G,a.cream if not i else a.gold,.00213)
 for j in range(8):
  direction=rank@V([cos(j*pi*.25),sin(j*pi*.25),0])
  g.plate(Q+.024*direction,direction*w*.982,rank[:,2],.012,.007,a.gold,3,1)
 g.orb(Q-Y*.006,[w*.68,w*.63,w*.294],'213985',28,rank,n=11,m=7)
 g.orb(Q-Y*.019,[w*.48,w*.481,w*.171],'1f3672',28,rank,n=6,m=5)
 g.ring(Q-Y*.009,w*.685,.003,a.cream,3,rank,n=20,m=7)
def midnight(g,a,B):
 T=a.shoulder[2];O=Z*T
 for s,sd in sidePairs():shoulder_mantle(g,a,s,a.shoulder)
 # leather crossbody with buckle
 p=V([[-.143,.027,.062],[-.146,-.055,.057],[-.137,-.123,-.017],[-.116,-.167,-.058],[-.057,-.19,-.167],[.042,-.206,-.249],[.115,-.138,-.315],[.124,-.095,-.396]])+O
 Q=ribbon(g,p,[.03,.032,.03,.034,.028,.027,.029,.028],'402920',24,axis=V([[0,.5,1],[-.3,-.75,1],[-.4,-1,.3],[0,-1,.2],[0,-1,0],[0,-1,0],[.58,-1,0],[.7,-1,0]]),folds=.000481,n=14,q=51,relief=.00239,gold='897357')
 for i in range(6,49,2):
  for j in (2,-3):g.orb(Q[i,j],V([.00131]*3),'e1b982',3,n=6,m=4)
 for i in [32,34]:
  g.tube([Q[i,0]-Y*.003,Q[i,-1]-Y*.003],.0031,a.gold,3,n=6)
 star(g,O+V([-.121,-.194,-.066]),.048,a)
def wheel(g,a,q):
 # ringed astrolabe with radial hatching, tilted ecliptic and a dropped chain
 R=rz(.338)@rx(1.28)
 shift=lambda x,y,z:q+R@V([x,y,z])
 d=R[:,2]
 g.orb(q,V([.066,.066,.009]),'382624',24,R,n=42,m=11)
 for i,r in enumerate([.017,.024,.041,.054,.061,.066,.076]):
  g.ring(q+d*.0092,r,.00231 if i in [1,4,6] else .00163,a.gold if i!=3 else 'b0813f',3,R,n=54,m=6)
 for j in range(64):
  v=R@V([cos(pi*j/32),sin(pi*j/32),0]);P=q+.0096*d+v*.062
  g.tube([P,P-v*(.021 if j%8==0 else .012 if j%4==0 else .006)],.000836,a.cream,3,n=5)
  if not j%8:
   Q=q+.011*d+v*.072
   g.plate(Q,-v*.039,d,.0066,.00376,'b5803f',3)
   g.orb(Q,V([.00331]*3),'f1d897',3,n=7,m=5)
 for j,theta in enumerate((.241,1.19,2.44)):
  g.ring(q+d*.009,.044,.00247,'c0945c',3,R@rz(theta)@rx(.462+.306*j),n=54,m=6)
  v=R@V([cos(theta),sin(theta),0])
  g.tube([q+d*.025-v*.064,q+d*.02+v*.058],.002,a.gold,3,n=8)
 g.orb(q+d*.028,V([.013,.013,.01]),'c4823b',28,R,n=13,m=8)
 g.ring(q+d*.031,.014,.0022,a.cream,3,R,n=24,m=7)
 chain(g,shift(-.028,-.064,.002),shift(-.133,-.194,.0),.00231,a.gold,dip=.066)
def hour(g,a,B):
 T=a.shoulder[2];O=Z*T
 for s,sd in sidePairs():shoulder_mantle(g,a,s,a.shoulder)
 # asymmetric silk robes wind diagonally round his chest
 paths=[
 [[-.079,.101,.063],[-.092,-.025,.085],[-.106,-.127,-.028],[-.095,-.175,-.118],[-.106,-.184,-.219],[-.107,-.153,-.32],[-.079,-.126,-.447]],
 [[-.127,.087,.021],[-.127,-.021,.06],[-.101,-.113,-.006],[-.056,-.154,-.093],[.031,-.196,-.146],[.116,-.184,-.201],[.178,-.102,-.249]],
 [[-.114,.087,.062],[-.117,-.035,.069],[-.105,-.098,.005],[-.054,-.13,-.034],[.031,-.155,-.072],[.086,-.163,-.093],[.166,-.126,-.091]],
 [[.088,.078,.046],[.141,.013,.071],[.136,-.097,.016],[.069,-.162,-.097],[-.044,-.212,-.191],[-.134,-.19,-.257],[-.175,-.075,-.316]]]
 for i,P in enumerate(paths):
  s=-1 if i!=3 else 1
  N=V([[.3*s,.52,1],[s*.36,-.4,1],[s*.43,-.73,.71],[.24*s,-1,.5],[.11*s,-1,.2],[-.43*s,-1,.0],[-s,-.74,.0]])
  w=[.046,.071,.063,.066,.058,.065,.076] if i!=2 else [.039,.046,.044,.049,.051,.024,.038]
  C=['dfa878','fca445','fcc668','edcba3'][i]
  G=ribbon(g,V(P)+O,w,C,40,curl=.346,folds=.0056,waves=3.7,density=3.27,axis=N,phase=i*3.83,mix0=[.771,.429,.371,.872][i],gold='ae8351',relief=.012)
  for j in [2,17]:
   lineTrim(g,G[:,j],'c39958',.00104)
  if not i:
   for j in range(21):
    pos=G[-1,j];d=V([cos(j*4)*.011,-.015,-.044-.019*sin(j)])
    g.tube([pos,pos+.6*d,pos+d],V([.0027,.002,.00031]),'ad8148',23,n=5)
 wheel(g,a,V([.127,-.186,-.103])+O)
def pilgrim(g,a,B):
 rng=np.random.default_rng(5967);T=a.shoulder[2];O=Z*T
 # loose lowered hood, folded wool and hand-strung bloodstone beads
 pp=[[-.191,.101,.087],[-.107,.168,.116],[.0,.207,.113],[.102,.194,.112],[.182,.081,.068],[.201,-.001,.02]]
 P=weave(g,V(pp)+O,V([[.076,.073],[.093,.081],[.108,.114],[.087,.081],[.079,.082],[.054,.057]]),'753e2e',23,n=39,q=31,folds=.012,spin=.577)
 for s,sd in sidePairs():
  cp=lambda p:V(p)*[s,1,1]+O
  Q=cp([[.125,.157,.077],[.184,.079,.081],[.232,-.03,.061],[.221,-.139,.027],[.199,-.202,-.063],[.149,-.26,-.141],[.047,-.31,-.262],[-.103,-.305,-.354],[-.209,-.194,-.424]])
  Q[:,2]+=s*.018
  ns=V([[s*.4,.7,1],[s*.368,.38,1],[s*.547,-.31,1],[s*.416,-1,.671],[s*.48,-1,.452],[s*.439,-1,.31],[s*.031,-1,.031],[-s*.4,-1,0],[-s,-1,0]])
  T=ribbon(g,Q,[.108,.127,.144,.146,.134,.132,.121,.11,.085],'eee0ca',42,folds=.0082,waves=4.136,density=2.04,axis=ns,phase=s*.431,relief=.028,curl=.21,n=37,q=55,gold='51382b',hem=.007)
  for j in [2,4,32,34]:
   g.tube(T[:,j],.00223,'ac7846' if j%4 else '5a3526',23,n=5)
  for j in range(35):
   p=T[-1,j];d=V([.011*sin(j),-.026,-.075-.026*sin(j*1.11)])
   g.tube([p,p+d*.5+[.013,0,.0],p+d],V([.003,.002,.00022]),'7a5c3e',23,n=5)
  Q=cp([[.141,.167,.054],[.168,.073,.063],[.17,-.106,.031],[.132,-.158,-.029],[.082,-.207,-.076],[.038,-.251,-.11],[-.05,-.248,-.17]])
  weave(g,Q,V([[.06,.05],[.062,.036],[.033,.031],[.045,.033],[.031,.034],[.023,.027],[.019,.025]]),'704737',23,n=28,q=42,folds=.00735,spin=.536)
 beads=V([[-.142,-.003,.06],[-.162,-.141,-.018],[-.183,-.217,-.076],[-.173,-.281,-.156],[-.098,-.348,-.246],[0,-.368,-.309],[.103,-.351,-.251],[.172,-.274,-.161],[.175,-.227,-.081],[.155,-.148,-.021],[.144,-.024,.057]])+O
 C=samples(beads,43);g.tube(C,.0081,'604632',24,n=7)
 for j in range(1,42):
  p=C[j];T=unit(C[j+1]-C[j-1]);R=triad(T)
  if j%2==0:
   r=.0291*rng.uniform(.87,1.21)
   M=sphgrid(8,5)*r*V([.91,.941,1.04])
   M*=(1.+.081*np.sin(M*.87+np.arange(8)[None,:,None]*3.81))
   M=M@(R@rx(rng.uniform(-1.,1.))).T+p
   g.grid(M,rng.choice(['5f5851','66574c','51464a','504d4a','786956']),36,flat=True)
   g.ring(p,[r*1.031,r],.0014,'ac845d',3,R[:,[1,2,0]],n=14,m=5)
  else:
   g.orb(p,V([.013,.018,.019]),'916b41',24,R,n=12,m=6)
   g.ring(p,.018,.00274,'a77642',3,R[:,[1,2,0]],n=18,m=5)
 q=C[21]
 for s in [-1,1]:
  q1=q+V([s*.056,-.003,-.064]);g.tube([q,q1,q-Z*.135],.0067,'b3895a',3,n=6)
 lozenge(g,q-Z*.067,.06,.05,'5c4534',24)
 lozenge(g,q-Z*.068-Y*.023,.041,.028,'527674',36)
def suit(g,a,B):
 {'S':pilgrim,'A':regent,'K':midnight,'N':hour,'Y':plumage}[a.k](g,a,B)
def shoulders(g,a,s,side):
 k=a.k;B,E,W=a.arms[side];u=a.scale;r=.114 if a.orc else .064
 p=B+V([-.01*s,0,-.034])
 if k=='Y':
  rng=np.random.default_rng(912+s)
  g.orb(p,V([.097,.091,.099]),'1a2b2d',23,ry(s*.42),n=25,m=13)
  for j in range(4):
   for i in range(16):
    theta=(i/15-.5)*4.819+.071*j
    D=V(s*cos(theta),sin(theta),0)
    base=p+D*(.052-.011*j)+Z*(.015+.021*j)
    delta=D*(.066+.014*j)+V([s*.019,.013,-.141+.023*j])+rng.uniform(-.015,.015,3)
    feather(g,base,base+delta,D*.872+Z*.643,rng,.023+rng.uniform(0,.012),.736,j==3 or i%5==1)
 elif k=='A':
  laminae(g,B,a,True)
  for j in range(2):
   O=B+V([-.011*s-.022*j*s,0.,.032*j])
   prof=V([[-.046,.089,.092],[-.039,.118,.124],[-.027,.121,.125],[-.018,.114,.119],[.006,.105,.114],[.032,.082,.096],[.05,.046,.057],[.061,.003,.004]])
   Q=lathe(g,O,prof,a.silk,35,n=56,q=21)
   a0=g.v[-1]
   R=ry(s*(.27-.246*j))
   Q=(Q-O)@R.T+O;a0[:,:3]=Q.reshape(-1,3);a0[:,4:7]=a0[:,4:7]@R.T
   for h in [2,5,7]:lineTrim(g,Q[h],a.gold,.00285,True)
   if j:
    for h in range(0,56,4):
     lineTrim(g,Q[5:19,h],a.gold,.0018)
     g.plate(Q[5,h],Q[10,h]-Q[5,h],unit(Q[5,h]-O),.013,.004,a.gold,3)
 else:
  r=.139 if k=='S' else .089 if k=='K' else .085
  coef=.96 if k=='K' else 1.
  profile=V([[-1.13,1.096],[-1.02,1.11],[-.68,.993],[-.23,1.134],[.13,1.044],[.426,.961],[.763,.736],[.886,.434],[.92,.046]])*r
  Q=lathe(g,p,profile,'e4cbae' if k=='S' else 'e6d4be' if k=='N' else 'd5e1eb',42 if k=='S' else 40 if k=='N' else 41,n=51,q=24,fold=.00675 if k=='S' else .0035,detail=.921)
  for i in [2,4,9]:
   g.tube(np.vstack([Q[i],Q[i,:2]]),.004 if k=='S' else .0023,'694b36' if k=='S' else a.gold,24 if k=='S' else 3,n=6)
  if k=='K':
   p0=Q[13,11 if s==1 else -11]
   g.ring(p0,.039,.002,a.gold,3,ry(1.57),n=24,m=5)
def throat(g,a):
 # cloth insets behind the lapels wrap the complete upper chest
 O=a.shoulder[2]*Z;u=a.scale;c=a.gold;k=a.k
 if k=='S':m=42
 else:m={'Y':40,'A':40,'K':41,'N':40}[k]
 P=V([[-.245,.138,.161,-.019],[-.203,.163,.174,-.012],[-.172,.176,.165,-.012],[-.101,.171,.147,-.011],[-.059,.157,.121,-.003],[-.021,.143,.10,-.006],[.014,.094,.091,-.002],[.041,.074,.075,.003],[.052,.072,.072,.004],[.056,.058,.052,.003]])
 def shape(Q,ang,t):
  front=np.maximum(0,np.cos(ang))**2
  Q[:,:,2]-=.024*(1.-np.sin(ang*1.153+.91))*.35*t**2+.016*front*t*t
  Q[:,:,2]+=.014*front*t*np.sin(ang*3.046)
  return Q
 Q=lathe(g,O,P*V([u,1.58 if a.orc else 1.,1.566 if a.orc else .912 if k=='A' else 1.,u]),{'Y':'62baa2','N':'9a6a48','A':'972539','K':'8c99aa','S':'a68866'}[k],m,n=63,q=28,fold=.0031 if k!='A' else .0016,mod=shape,detail=.76)
 g.v[-1][:,12]*=3.4
 if k!='Y':
  if k in 'KS':
   for j in range(3):
    p=V([[-.085,.018,.032],[-.067,-.060,.036],[-.042,-.092,.013],[.014,-.125,-.035],[.061,-.137,-.065],[.115,-.108,-.082]])*V([1 if j%2==0 else -1,1,1])+V([0,-.0041*j,-.023*j])
    if k=='S':p*=V([1.31,1.74,1.31])
    g.tube(p+O,V([.017,.028,.024,.031,.022,.018]),'493735' if a.orc else '1c243b',23,n=16,q=23,rib=6)
    g.tube(p+O-Y*.026,V([.0012,.0021,.0019,.0022,.0021,.0014]),'88614a' if a.orc else '645849',24 if a.orc else 3,n=6,q=23)
  return
 # deep collar of many narrow crossed fillets
 for j in range(3):
  R=Q[20+j*3]*1.
  R[:,1]-=.0022
  g.tube(np.vstack([R,R[:2]]),(.00291 if j!=1 else .00113),a.gold,3,n=6)
 for j in range(5):
  for s in [-1,1]:
   P=V([[.075,-.042,.034],[.072,-.071,.022],[.061,-.099,.018],[.041,-.126,-.019],[.0,-.159,-.058]])*V([s,1,1])+O
   P+=V([s*j*.0039,-.0064*j,-.018*j])
   c1='cda76d' if j in (0,4) else '649984'
   g.tube(P,V([.001,.0013,.0019,.0012,.00243]),c1,3,n=6,q=17)
   for i in [1,2,3]:
    p=P[i];v=unit(P[i+1]-p)
    g.orb(p,V([.0032,.0027,.0042]),c1,3,n=8,m=5)
    g.plate(p,v*.026,V([.41*s,-1,.31]),.0056,.00216,c1,3)
 drop(g,O+V([0,-.192,-.054]),.018,a.cream,a.gold,'4cb888')
