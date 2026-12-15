from hands import *
from costume import brooch
from fibre import tresses
from regalia import crests
# Tailored layers are lofted along ring sections. UV carries a continuous thread direction.
def lathe(g,p,profile,c,kind,depth=1.,fold=0,flutes=11,n=38,q=None,twist=.0,drape=0,thick=0.,phase=0.,start=0.,end=2*pi,mod=None,detail=.0):
 r=V(profile);q=q or len(r);R=samples(r,q,'pchip')
 z=R[:,0:1];w=R[:,1:2];d=R[:,2:3]*depth if R.shape[1]>2 else w*depth
 cen=R[:,3:4] if R.shape[1]>3 else np.zeros_like(w)
 loop=abs(end-start-2*pi)<.00001
 th=np.linspace(start,end,n,endpoint=not loop)[None,:]
 t=np.linspace(0,1,q)[:,None];u=th+twist*t
 ridge=np.cos(flutes*u+phase+1.36*np.sin(u*3.5+.5+t*2.8)+t*1.53)
 shading=.8*ridge-.198*(2*ridge*ridge-1)+.214*np.cos(u*flutes*2.-t*3.44)
 delta=shading*fold*(1.08-.71*t)+thick
 X=(w+delta)*np.sin(th);Y=cen-(d+delta)*np.cos(th);Z=z+np.cos(u*flutes*.42)*drape*(1.-t)**3
 pos=np.stack([X,Y,Z],axis=-1)+V(p)
 inv=0 if z[-1,0]>z[0,0] else 1
 if mod is not None:pos=mod(pos,th,t)
 col=rgb(c) if isinstance(c,str) else V(c)
 col=col*(.953+.047*t+(.092 if fold else .0)*shading)[...,None]
 aux=np.stack(np.broadcast_arrays(th/(2*pi),t,np.full_like(t,detail)),axis=-1)
 g.grid(pos,col,kind,loop=loop,aux=aux,flip=bool(inv))
 return pos
def lineTrim(g,P,col,r=.003,closed=False,n=6):
 pts=P
 if closed:pts=np.concatenate([P,P[:2]])
 g.tube(pts,r,col,3,n=n)
def weave(g,cen,rad,c,k=23,n=17,q=None,folds=0.,spin=0.,up=Z):
 # local transverse frame with shaping at the cuffs
 p=V(cen);q=q or len(p)
 C=samples(p,q);R=V(rad)
 if not R.ndim:R=np.full(len(p),R)
 if R.ndim==1:R=np.column_stack((R,R))
 R=np.maximum(.0001,samples(R,q,'pchip'))
 d=unit(np.gradient(C,axis=0));U=unit(np.cross(up if abs(d[0]@up)<.97 else X,d))
 for i in range(1,q):U[i]=unit(U[i-1]-d[i]*(U[i-1]@d[i]))
 W=np.cross(d,U)
 t=np.linspace(0,1,q)[:,None];v=np.arange(n)[None,:]*(2*pi/n)+spin*t
 groove=folds*(np.sin(8*v+t*1.8)+.615*np.cos(v*3-t*4.86))
 pos=C[:,None,:]+U[:,None,:]*((R[:,0:1]+groove)*np.cos(v))[:,:,None]+W[:,None,:]*((R[:,1:2]+groove)*np.sin(v))[:,:,None]
 col=rgb(c) if isinstance(c,str) else V(c)
 col=col*(.937+.073*np.cos(v*8+t*1.8)+.055*np.sin(pi*t))[...,None]
 aux=np.stack(np.broadcast_arrays(v/(2*pi),t,np.zeros_like(t)),2)
 g.grid(pos,col,k,aux=aux)
 return pos
def deform_upper(g,a,start):
 for d in g.v[start:]:
  z=d[:,2];h=step(a.hip+.035,a.ch[2]+.038,z)
  g.weight({'hip':1-h,'chest':h},d)
def torso(g,a):
 k=a.k;wide=a.sw;D=a.depth;h=a.H;ch=a.ch[2];hip=a.hip;u=a.scale
 coat=a.coat;silk=a.silk;gold=a.gold;gem=a.stone
 g.bone('chest')
 start=len(g.v)
 # A fitted under-robe, turned collar, separate darts and sash
 sex=a.fem
 top=a.shoulder[2];levels=V([[0,.713,.771,-.065],[.079,.693,.786,-.088],[.241,.556 if sex else .692,.715 if sex else .834,-.09],[.39,.616 if sex else .739,.821,-.031],[.597,.762 if sex else .879,.948,-.075],[.699,.838 if sex else .956,1.009,-.071],[.821,.912 if sex else 1.011,.921,-.018],[.925,.995,.749,.018],[.981,.817,.592,.011],[1.016,.47,.557,.035],[1.049,.296,.447,.018]])
 profile=levels*V(top-hip,wide,D,D)
 body=lathe(g,[0,0,hip],profile,coat,23,fold=.0076 if a.orc else .004,flutes=17,n=92,q=37,phase=.684)
 if k in 'KNSA':
  d=g.v[-1];fac=step(top-.208,top+.028,d[:,2])
  d[:,2]-=fac*.076;d[:,1]+=.036*fac*step(-.026,-.094,d[:,1])
 if k=='Y':
  data=g.v[-1];vert=data[:,:3]
  fac=(step(top-.275,top-.065,vert[:,2])*step(-.02,-.065,vert[:,1]))
  vert[:,1]+=.061*fac
  vert[:,2]-=.078*fac
 # waist cinch
 z=hip+.188*(top-hip)
 waist=wide*(.661 if sex else .778);depth=D*(.813 if sex else .92)
 belt=lathe(g,V([0,-D*.062,z]),[[-.052,waist+.01,depth+.005],[-.048,waist+.011,depth+.008],[-.034,waist+.001,depth+.006],[.016,waist-.001,depth+.004],[.038,waist,depth+.004],[.045,waist+.003,depth+.008]],'3b302a' if k=='S' else tone(silk,.531),24,n=57,q=14,fold=.0024 if k=='S' else .0)
 for j in [1,3,10,12]:lineTrim(g,belt[j],gold if k!='S' else silk,.00242 if j in (1,12) else .00108,True)
 if k!='S':
  for q in range(0,57,3):
   x,y,z0=belt[7,q];N=unit(V(x,y,0));g.plate([x,y,z0-.011],V([0,0,.033]),N,.012,.004,gold,3)
  if k=='A':brooch(g,[0,-depth-D*.062-.019,z],-Y,Z,.041*u,.058*u,gold,'c14431')
  elif k=='K':brooch(g,[0,-depth-D*.062-.019,z],-Y,Z,.037*u,.031*u,gold,gem,1,.785)
  elif k=='N':
   for i in range(3):g.ring([0,-depth-D*.062-.021,z],.034+i*.006,.00265,gold,3,rx(pi/2))
  else:brooch(g,[0,-depth-D*.062-.019,z],-Y,Z,.026*u,.048*u,gold,'388e63')
 else:
  for i in range(3):g.ring([0,-D*.067,z-.028+.022*i],[waist+.008,depth+.012],.00931,'997857',24,n=52,m=6)
 # sash and collar deformation
 deform_upper(g,a,start)
 g.bone('chest')
 from crafters import attire
 if a.orc:
  import earthward
  earthward.cloth(g,a)
 else:attire(g,a,body)
def sleeve(g,a,s,sd):
 B,E,W=a.arms[sd];k=a.k;u=a.scale;R=a.girth
 r=(.052 if a.fem else .066)*R;w=R*1.04
 arm='arm.'+sd;lo='fore.'+sd;hand='hand.'+sd
 g.bone(arm)
 # inner sleeve with blended elbow and shoulder loops
 p0=B+V([-s*.019,.006,.008])*R;p1=mix(B,E,.89)
 seq=[p0,B,mix(B,E,.3),mix(B,E,.63),p1,E,mix(E,W,.15),mix(E,W,.47),mix(E,W,.81),mix(E,W,.889),mix(E,W,.921),mix(E,W,.936)]
 if a.orc:rad=V([.751,1.168,1.16,1.12,1.01,1.,.984,.801,.62,.54,.477,.309])
 else:rad=V([.621,1.11,1.102,1.04,.91,.94,.89,.801,.68,.653,.539,.461])
 Q=weave(g,seq,rad*r,a.coat if k!='K' else '19273b',23,n=32,q=31,folds=.00353,spin=.161*s,up=Y)
 t=g.v[-1][:,:3];el=step(E[2]+r*1.4,E[2]-r*1.4,t[:,2])
 wt=step(W[2]+.064*w,W[2]-.014*w,t[:,2])
 act=(1.-el)
 g.weight([(arm,act),(lo,el*(1-wt)),(hand,el*wt)])
 for i in range(int(k not in 'NS')):
  t=.601+i*.135
  P=weave(g,[mix(B,E,t),mix(B,E,t+.052)],V([1.22,1.212])*r*(1.164 if k=='S' else 1.01),tone(a.silk,.9+i*.036),23,n=26,q=4,folds=.00247,up=Y)
  lineTrim(g,P[0],a.gold if not a.orc else '715a41',u*.0017,True)
 g.bone(lo)
 d=unit(W-E)
 pts=[mix(E,W,t) for t in [.25,.33,.386,.443,.61,.78,.901,.95]]
 br=V([.986,1.028,1.081,1.069,.955,.889,.834,.812])*r
 bracer=weave(g,pts,br,'624734' if k in 'NS' else tone(a.coat,.881),24,n=27,q=17,folds=.0015,up=Y)
 for j in [2,4,13,15]:lineTrim(g,bracer[j],a.gold if not a.orc else a.silk,(.0036 if j in [2,15] else .0017)*u,True)
 # narrow interlacing at the forearm
 for j in range(0,24,6):
  P=bracer[np.arange(2,16),(j+np.arange(14))%27]
  lineTrim(g,P,a.gold if not a.orc else a.silk,.0013*u)
  P=bracer[np.arange(2,16),(j-np.arange(14))%27]
  lineTrim(g,P,a.silk,.001656*u)
 if k in 'KA':
  brP=mix(E,W,.586)+V([s,-.26,0])*r
  brooch(g,brP,V([s,-.26,.04]),Z,.021*u,.042*u,a.gold,a.stone,0)
 # close the last visible seam between sleeve and wrist
 P=weave(g,[mix(E,W,.77),mix(E,W,.888),mix(E,W,.928),mix(E,W,.956)],V([.71,.693,.582,.446])*r,a.silk if not a.orc else a.skin,20 if a.orc else 23,n=20,q=9,up=Y)
 wt=step(W[2]+.046*u,W[2]-.017*u,g.v[-1][:,2]);g.weight([(lo,1-wt),(hand,wt)])
 # Wrapped transition in front of the hard bracer. Joint is inside the soft cuff.
 g.bone(hand)
 hscale=a.handscale
 g.orb(W+Z*.018*hscale,V(.0266,.035,.041)*hscale,a.skin,20,n=23,m=11)
 g.ring(W+Z*.0182*hscale,V(.029,.034)*hscale,.005*hscale,'6b563d' if a.orc else a.silk,24,n=30,m=7)
 if k=="Y":
  # edge of the cuff is carried by the wrist, even when fully extended
  g.bone(hand)
  P=lathe(g,W,V([[-.009,.025,.0342,0.],[-.006,.028,.0351,0.],[-.004,.025,.0349,0],[.011,.024,.0337,0.],[.021,.0253,.0347,0.],[.029,.032,.0383,0.]])*hscale,'17262b',23,n=48,q=15,fold=.0007,phase=.1)
  for j in [0,2,6,12,14]:lineTrim(g,P[j],a.gold,.0011 if j!=6 else .00056,True)
  for j in range(0,46,3):
   p=P[5,j];N=unit(p-W)
   g.plate(p+N*.00066-Z*.009,Z*.022,N,.00467,.00149,a.gold,3)
   g.plate(p+N*.0018-Z*.0051,Z*.009,N,.0021,.00092,'449472',28)
  g.bone(lo)
  for j in [3,5,7,10,13]:lineTrim(g,bracer[j],'976e43',.00049,True)
  for j in range(0,27,2):
   P=bracer[np.arange(0,15),(j+np.arange(15)//2)%27]
   g.tube(P,.00074,'765d3c',3,n=5)
 from crafters import caps
 g.bone(arm);L=len(g.v)
 caps(g,a,s,sd)
 for d in g.v[L:]:
  fac=step(-.08,.066,(d[:,0]-B[0])*s)*.56+.11
  fac=1.-(1.-fac)*(1.-step(B[2]+.039,B[2]-.121,d[:,2]))**.786
  g.weight([('chest',1.-fac),(arm,fac)],d)
 g.bone(arm)
 # a loop of bunched fabric above the elbow gives a noncircular contour
 P=[];Rr=[]
 for j,t0 in enumerate([.216,.275,.375,.51,.554,.60,.69,.736,.793,.887,.92]):
  P.append(mix(B,E,t0));Rr.append(r*[.832,1.134,1.27,1.213,1.24,1.13,1.033,1.135,1.229,1.108,.96][j])
 Q=weave(g,P,V(Rr),tone(a.coat,.858 if not a.orc else 1.29),23,n=36,q=24,folds=.00426 if k in "NAK" else .00346,spin=.343,up=Y)
 d=g.v[-1];wv=step(E[2]+.126,E[2]-.018,d[:,2])*.48
 g.weight([(arm,1-wv),(lo,wv)],d)
 if k in 'NSK':
  for idx in [4,8,13]:
   p=Q[idx].copy();p[:,2]+=s*.0086*np.sin(np.linspace(0.,pi*2,len(p))+.13*idx)
   g.tube(np.vstack([p,p[:1]]),.00364 if k!='S' else .00531,'734731' if k in 'SN' else '23324c',24,n=6)
 if k in 'AK':
  for d in g.v[L:]:
   if d[0,7]==28:d[:,8:11]*=.68
 fingers(g,a,s,sd)
def legParams(a,s):
 d=a.sw/.217
 p=V([s*.094*d,0.,a.hip])
 knee=V([s*.107*d,-.015,a.hip*.524])
 ankle=V([s*.115*d,.0,.091*a.scale])
 return p,knee,ankle
def legs(g,a):
 k=a.k;u=a.scale;r=a.girth
 for s,sd in sidePairs():
  h,p,t=legParams(a,s)
  thigh='thigh.'+sd;shin='shin.'+sd;foot='foot.'+sd
  g.joint(thigh,h,'hip',np.linalg.norm(h-p),p-h)
  g.joint(shin,p,thigh,np.linalg.norm(t-p),t-p)
  g.joint(foot,t,shin,.16,-Y)
  g.bone(thigh)
  Q=weave(g,[h+Z*.04,h,mix(h,p,.47),p,mix(p,t,.25),mix(p,t,.74),t],V([.059,.094,.086,.066,.071,.052,.045])*r,tone(a.coat,.713),23,n=23,q=20,spin=.162,folds=.0026,up=Y)
  x=g.v[-1][:,2];bend=step(p[2]+.09,p[2]-.09,x);g.weight([(thigh,1.-bend),(shin,bend)])
  g.bone(shin)
  Q=weave(g,[mix(p,t,.22),mix(p,t,.27),mix(p,t,.46),mix(p,t,.87),t,t-Z*.024],V([.075,.084,.076,.061,.063,.052])*r,'412e29',24,n=21,q=13,up=Y)
  for j in (1,4,10):lineTrim(g,Q[j],a.gold if not a.orc else a.silk,.0046,True)
  g.bone(foot)
  ctr=t+V([s*.006,-.061,-.032])*u
  g.orb(ctr,V([.066*r,.15*u,.061*u]),'51382b',24,rz(s*.079),n=21,m=13)
  ctr[2]=.026*u
  g.orb(ctr,V([.069*r,.155*u,.024*u]),'2c201e',24,rz(s*.079),n=23,m=8)
def mantle(g,a):
 k=a.k;u=a.scale;wide=a.sw;D=a.depth;hip=a.hip
 e1=hip*.674;e2=hip*.37;e3=hip*.135
 for j,h in enumerate([e1,e2,e3]):g.joint('hem'+str(j),[0,0,h],'hip',.176,-Z)
 g.bone('hip');start=len(g.v)
 w=wide*1.449;d=D*1.749
 if k in 'NK':w*=.93
 if k=='S':w*=.838;d*=.88
 x0=wide*.751/w
 pr=V([[.124,1.,1.,.094],[.147,1.004,.993,.09],[.206,.969,.981,.085],[.368,.892,.884,.062],[.544,.789,.775,.046],[.676,.733,.679,.041],[.884,.661,.607,.009],[1.02,x0,.513,-.021],[1.13,.921*x0,.483,-.041]])*V([hip,w,d,d])
 if k=='K':pr[:5,0]+=[.264,.251,.216,.162,.041]
 if k=='Y':pr[:6,:3]*=V([.871,1.126,1.119])
 if k=='A':pr[:5,:3]*=V([.78,1.17,1.23])
 if k=='N':pr[:6,:3]*=V([.915,.967,.91])
 base=lathe(g,[0,0,0],pr,a.coat if k!='S' else a.silk,23,fold=.0121,flutes=19,n=134,q=34,drape=.018)
 for j in [0,2,4]:lineTrim(g,base[j],a.gold if j!=2 else a.silk,.002526 if j==2 else .00425,True)
 for s,sd in sidePairs():
  startA,endA=(.081,2.9) if s>0 else (-2.9,-.081)
  def curve(P,ang,t):
   P[:,:,2]+=(1.-t)**1.65*(.121+.116*np.cos(ang*2.451)+.045*np.sin(ang*6.019))
   return P
  layer=lathe(g,[0,0,0],pr,a.silk if k not in 'SK' else a.coat,25,n=69,q=29,fold=.0113,flutes=17,twist=.106*s,start=startA,end=endA,mod=curve,thick=.011)
  for per in (layer[0],layer[2],layer[:,0 if s==1 else -1]):lineTrim(g,per,a.gold if k!='S' else a.silk,.0042)
 # A continuous central panel with an embroidered V end
 def end_shape(P,ang,t):
  P[:,:,2]+=(1.-t)**1.734*(.127*abs(ang)*2.61+.031)
  return P
 center=lathe(g,[0,0,0],pr,tone(a.coat,1.124),25,n=18,q=34,fold=.0041,flutes=9,thick=.025,start=-.306,end=.306,mod=end_shape,detail=1.)
 for p in (center[0],center[2],center[:,0],center[:,-1]):lineTrim(g,p,a.gold,.0034)
 for d in g.v[start:]:
  x=d[:,2];w0=step(hip+.046,e1-.014,x);w1=step(e1+.049,e2-.041,x);w2=step(e2+.06,e3-.114,x)
  g.weight([('hip',1-w0),('hem0',w0*(1-w1)),('hem1',w1*(1-w2)),('hem2',w2)],d)
def seatedLayer(g,a):
 # Transfer the mantle's box pleats onto a fully cut cloth surface over bent knees.
 if a.k not in 'YS':return
 u=1. if a.fem else 1.229
 v=.404 if a.fem else .488
 base=V([0,-.138*u,v*.944])
 g.joint('lap',base,'hip',.058,-Y)
 w=a.sw/a.scale;D=a.depth/a.scale
 prof=V([[.151,.151,.141,-.006],[.116,.166,.164,-.016],[.107,.263,.246,-.12],[.131,.36,.291,-.167],[.105,.407,.331,-.183],[.022,.45,.339,-.193],[-.056,.458,.344,-.191],[-.123,.439,.341,-.195],[-.215,.384,.323,-.164],[-.274,.328,.309,-.133]])
 if not a.fem:prof[0:2,1:3]*=1.278
 def f(p,ang,t):
  p[:,:,2]+=u*((.031*np.sin(ang*9.4)+.038)*np.sin(pi*t)**2-.061*np.maximum(.0,np.cos(ang))**9*np.sin(pi*t)**3)
  p[:,:,2]+=.062*u*bell(abs(np.sin(ang)),.681,.34)*np.sin(pi*t)**3
  # Balance the apron over each knee. Diagonal tension folds at the side,
  # a deeper valley in the centre, and an uneven weighted lower edge.
  front=step(-.34,.514,np.cos(ang))
  extent=step(.19,.67,t)*step(1.34,.841,t)
  knee=bell(abs(np.sin(ang)),.828,.236)*front
  side=abs(np.sin(ang))**1.866
  wave=2.826*np.sin(ang*3.27+t*.823)+.631*np.sin(ang*7.11-.574*t)
  ripple=np.sin(19.23*t+wave)
  across=np.cos(21.*ang-2.116*t+wave)
  strain=(.0166*ripple+.009*across+.013*np.sin(10.*ang-1.44*t**2))*extent*front
  p[:,:,0]+=np.sin(ang)*u*(strain+(.071 if a.orc else .034)*extent*knee+.0087*side*np.sin(31*t+wave)*extent)
  p[:,:,1]-=u*np.cos(ang)*(strain+.041*extent*knee)
  p[:,:,2]+=u*(.842*strain-.086*front*(1.-side*.627)*np.sin(t*pi)**1.61+.036*knee*extent-.053*side*step(.611,1.,t))
  return p
 P=lathe(g,[0,0,v],prof*u,a.coat if a.orc else a.silk,25,fold=.021,n=164,q=62,twist=.146,flutes=24,mod=f)
 for i in [1,48,52,59,61]:lineTrim(g,P[i],a.silk if a.orc else a.gold,.0032*u,True)
 for j in range(-24,25,4):
  p=P[19:57,j%164]
  g.tube(p,.00133*u,a.coat if j%8 else a.silk,23,n=5)
 for i in [32,44]:
  path=np.vstack([P[i],P[i,:2]])
  g.tube(path,.00181*u,'844c37' if a.orc else '34675f',23,n=5)
 for i in [-14,-12,12,14]:
  g.tube(P[:,i,:]+V([0,-.002,.004]),.0021*u,a.silk if a.orc else a.gold,3,n=6)
from emblems import couture,fronds
def fullmodel(g,a):
 k=a.k;modelHead(g,a);tresses(g,a);crests(g,a);body0=len(g.v)
 g.group(k+' · '+people[k]+' / 衣冠',maskOf[k],k+'.')
 armsJoints(g,a);torso(g,a)
 for s,sd in sidePairs():
  g.group(k+' · '+people[k]+' / '+('左臂及手' if s==1 else '右臂及手'),maskOf[k],k+'.')
  if a.orc:
   import earthward
   earthward.sleeve(g,a,s,sd)
  else:sleeve(g,a,s,sd)
 g.group(k+' · '+people[k]+' / 袍摆与靴',maskOf[k],k+'.')
 legs(g,a);mantle(g,a);seatedLayer(g,a)
 if a.orc:earthward.hood(g,a)
 # a different waist-to-chest ratio and palette for each wearer
 for d in g.v[body0:]:
  x,y,z=d[:,:3].T
  frac=step(a.hip+.484,a.hip+.191,z)*step(a.hip-.24,a.hip+.071,z)*step(a.sw*1.041,a.sw*.79,abs(x))
  d[:,0]*=1+{'Y':.064,'A':.121,'S':.109,'N':.079,'K':.115}[k]*frac
  d[:,1]*=1+.037*frac
  if d[0,7]==3:
   d[:,8:11]*={'K':(.611,.624,.658),'A':(.91,.841,.813),'Y':(.882,.796,.811),'N':(.866,.779,.714),'S':(.784,.749,.721)}[k]
  if d[0,7]==25:
   if k!='Y':
    d[:,7]=42 if a.orc else 41 if k=='K' else 40
    d[:,8:11]=V([.844,.725,.623]) if a.orc else V([.782,.429,.386]) if k=='A' else V([.834,.857,.93]) if k=='K' else V([.765,.566,.44])
    d[:,12]*=3.61;d[:,13]*=2.66;d[:,14]=.853
   else:
    d[:,7]=23;d[:,8:11]*=.651
if __name__=='__main__':
 from occlude import bake
 g=Skin()
 for k in ids:
  fullmodel(g,A[k]);print(k,g.n,flush=True)
 from solo import flit
 flit(g)
 g.save('wardrobe');bake('wardrobe',76)
