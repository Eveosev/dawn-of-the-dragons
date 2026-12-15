from hands import *
from costume import hairstyle,brooch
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
 # Brocade insert with tapered outer edge, high quality chest folds
 m=35;t=np.linspace(.0,1,37)[:,None]
 v=np.linspace(-1,1,m)[None,:]
 wid=(.531 if k=='Y' else .615 if k=='A' else .633 if k=='K' else .475 if k=='N' else .52)
 angle=v*wid*(.773+.446*t)+(.02 if k!='S' else -.35*(t-.15))
 angle+=.023*np.sin(t*11.+v**2)
 prof=samples(profile,len(t),'pchip');z=prof[:,0:1]+hip
 d=.01+.0035*np.cos(9*angle+2.148*t)+.00236*np.cos(angle*18-2.29*t)
 panel=np.stack([(prof[:,1:2]+d)*np.sin(angle),prof[:,3:4]-(prof[:,2:3]+d)*np.cos(angle),z+v*0],2)
 aux=np.stack(np.broadcast_arrays(v*.5+.5,t,t*0+1.),-1)
 g.grid(panel,silk,25,False,aux=aux)
 for s,sd in sidePairs():
  for j,r in [(0,.00326),(2,.00126)]:
   V0=panel[:,j if s<0 else -j-1,:]
   lineTrim(g,V0,gold if not a.orc else a.cream,r*u)
  # crossing mantle from shoulder to centre
  x0=s*wide
  if k=='S':
   continue
  P=V([[.752*x0,.06,top-.004],[x0*.782,.0,top+.064],[x0*.773,-D*.599,top+.026],[x0*.648,-D*.924,top-.055],[x0*.485,-D*1.059,top-.137],[x0*.24,-D*1.136,top-.189],[0,-D*1.124,top-.202]])
  O=V([.023,.046,.042,.038,.028,.019,.014])*u
  pad=weave(g,P,np.stack([O,O*.646],-1),tone(silk,1.113),23,n=28,q=27,folds=.0012,up=X)
  for j in [0,5,7,15,19]:
   lineTrim(g,pad[:,j,:],gold,.00136*u if j%5 else .00226*u)
 # waist cinch
 z=hip+.188*(top-hip)
 waist=wide*(.661 if sex else .778);depth=D*(.813 if sex else .92)
 belt=lathe(g,V([0,-D*.062,z]),[[-.052,waist+.01,depth+.005],[-.048,waist+.011,depth+.008],[-.034,waist+.001,depth+.006],[.016,waist-.001,depth+.004],[.038,waist,depth+.004],[.045,waist+.003,depth+.008]],'3b302a' if k=='S' else tone(silk,.531),24,n=57,q=14,fold=.0024 if k=='S' else .0)
 for j in [1,3,10,12]:lineTrim(g,belt[j],gold if k!='S' else silk,.00242 if j in (1,12) else .00108,True)
 if k!='S':
  for q in range(0,57,3):
   x,y,z0=belt[7,q];N=unit(V(x,y,0));g.plate([x,y,z0-.011],V([0,0,.033]),N,.012,.004,gold,3)
  brooch(g,[0,-depth-D*.062-.019,z],-Y,Z,.041*u,.058*u,gold,gem)
 else:
  for i in range(3):g.ring([0,-D*.067,z-.028+.022*i],[waist+.008,depth+.012],.00931,'997857',24,n=52,m=6)
 # sash and collar deformation
 deform_upper(g,a,start)
 # anatomical neck bridge under turned collar
 g.bone('neck');ystep=a.H
 y=[[-.254,.076,.068,.005],[-.18,.065,.066,.007],[-.128,.061,.062,.009],[-.092,.061,.064,.007],[-.068,.058,.066,.006]]
 rr=V(y)*V([u, u*(1.63 if a.orc else 1.),u*(1.42 if a.orc else 1.),u])
 neck=lathe(g,[0,0,h],rr,a.skin,20,n=44,q=16)
 d=g.v[-1];z=d[:,2];f=step(h-.22*u,h-.109*u,z);hd=step(h-.115*u,h-.07*u,z)
 g.weight({'chest':1-f,'neck':f*(1-hd),'head':hd*f},d)
 g.bone('chest')
 diag=.087 if not a.orc else .119
 h0=top+.079*u
 if k=='S':h0+=.071
 w0=diag*u;d0=diag*u*1.077
 # collar points at rear and on either side of nape, shorter in front
 def raised(P,seq,t):
  P[:,:,2]+=(.041 if k=='K' else .021 if k=='N' else .011)*(1-np.cos(seq))*t**2
  P[:,:,2]-=(.061 if k in 'KA' else .041)*np.maximum(0,np.cos(seq))**4*t
  return P
 collar=lathe(g,[0,.004,h0],V([[-.144,1.66,1.34],[-.109,1.72,1.23],[-.061,1.193,1.057],[-.029,1.056,1.041],[.026,1.127,1.052],[.032,.976,.943],[.011,.731,.755],[-.077,.522,.61]])*V([u,w0,d0]),coat if k=='S' else tone(silk,.876),23,n=52,q=23,fold=.00342 if k=='S' else .0015,mod=raised)
 for j in (11,13,15):lineTrim(g,collar[j],gold if not a.orc else a.cream,(.0029 if j==13 else .0012)*u,True)
 # pendant and chain
 if k=='S':
  # soft shawl across both shoulders, string of slate and carved wooden beads
  Q=V([[-.83,.15,.04],[-.73,-.47,.014],[-.53,-.82,-.073],[-.201,-1.01,-.158],[0,-1.09,-.201],[.269,-1.061,-.118],[.591,-.928,-.045],[.738,-.61,.001],[.87,.23,.016]])
  P=Q*[wide,D,u]+Z*top
  belt=weave(g,P,.067,'54463b',23,n=32,q=31,folds=.0076,spin=-.408)
  for j in (3,7,10):lineTrim(g,belt[:,j],a.silk,.0033)
  Q=V([[-.13,-.079,.082],[-.139,-.171,.023],[-.11,-.257,-.041],[0,-.325,-.189],[.11,-.261,-.042],[.14,-.157,.041],[.13,-.083,.084]])
  Q=samples(Q+Z*top,35)
  g.tube(Q,.0047,'463929',24,n=6)
  for j,P in enumerate(Q):
   r=.011 if j%4 else .017
   g.orb(P,V(r,r,r*1.129),a.stone if j%4==0 else 'a1865e' if j%2 else '4d3623',24,n=12,m=9)
  brooch(g,[0,-.318,top-.225],-Y,Z,.03,.051,'845c39',a.stone,0)
 else:
  R=V([[-.58,.12,.022],[-.557,-.751,-.02],[-.445,-1.061,-.11],[0,-1.205,-.208],[.445,-1.061,-.11],[.557,-.751,-.02],[.58,.12,.022]])*V([wide,D,u])+Z*top
  Q=samples(R,57)
  g.tube(Q,.00216*u,gold,3,n=6)
  for j,pp in enumerate(Q[::2]):
   if (k!='K' and j%4==2) or k=='A':g.orb(pp,.00485*u*V(1,1,1),a.cream,3,n=9,m=7)
  P=Q[28]-Y*.012
  brooch(g,P,-Y,Z,.032*u,.042*u,a.gold,gem)
  for s,sf in sidePairs():
   for j in range(4):
    base=P+V([s*(.023+.011*j),.009+.002*j,-.014+j*.012])*u
    d=V([s*(.038+.006*j),.007,.003+j*.013])*u
    g.plate(base,d,-Y,.01163*u,.0076*u,a.gold,3,0)
    g.tube([base-Y*.003,base+d*.933],.00126,a.cream,3,n=5)
def sleeve(g,a,s,sd):
 B,E,W=a.arms[sd];k=a.k;u=a.scale;R=a.girth
 r=(.053 if a.fem else .068)*R;w=R*1.04
 arm='arm.'+sd;lo='fore.'+sd;hand='hand.'+sd
 g.bone(arm)
 # inner sleeve with blended elbow and shoulder loops
 p0=B+V([-s*.05,.006,-.017])*R;p1=mix(B,E,.89)
 seq=[p0,B,mix(B,E,.3),mix(B,E,.63),p1,E,mix(E,W,.15),mix(E,W,.47),mix(E,W,.81),mix(E,W,.941),W,mix(E,W,1.044)]
 if a.orc:rad=V([1.,1.45,1.39,1.12,1.01,1.,.984,.801,.62,.54,.477,.309])
 else:rad=V([1.,1.37,1.21,1.04,.91,.94,.89,.801,.68,.653,.539,.461])
 Q=weave(g,seq,rad*r,a.coat if k!='K' else a.silk,23,n=32,q=31,folds=.00353,spin=.161*s,up=Y)
 t=g.v[-1][:,:3];el=step(E[2]+r*1.4,E[2]-r*1.4,t[:,2])
 wt=step(W[2]+.064*w,W[2]-.014*w,t[:,2])
 act=(1.-el)
 g.weight([(arm,act),(lo,el*(1-wt)),(hand,el*wt)])
 for i in range(4):
  t=.43+i*.099
  P=weave(g,[mix(B,E,t),mix(B,E,t+.052)],V([1.12,1.114])*r*(1.108 if k=='S' else 1),tone(a.silk,.9+i*.036),23,n=26,q=4,folds=.00247,up=Y)
  lineTrim(g,P[0],a.gold if not a.orc else '715a41',u*.0017,True)
 g.bone(lo)
 d=unit(W-E)
 pts=[mix(E,W,t) for t in [.25,.33,.386,.443,.61,.78,.901,.95]]
 br=V([.806,1.,1.05,1.047,.958,.84,.82,.744])*r
 bracer=weave(g,pts,br,'624734' if k in 'NS' else tone(a.coat,.881),24,n=27,q=17,folds=.0015,up=Y)
 for j in [2,4,13,15]:lineTrim(g,bracer[j],a.gold if not a.orc else a.silk,(.0036 if j in [2,15] else .0017)*u,True)
 # narrow interlacing at the forearm
 for j in range(0,24,6):
  P=bracer[np.arange(2,16),(j+np.arange(14))%27]
  lineTrim(g,P,a.gold if not a.orc else a.silk,.0013*u)
  P=bracer[np.arange(2,16),(j-np.arange(14))%27]
  lineTrim(g,P,a.silk,.001656*u)
 if k!='S':
  brP=mix(E,W,.586)+V([s,-.26,0])*r
  brooch(g,brP,V([s,-.26,.04]),Z,.021*u,.042*u,a.gold,a.stone,0)
 # close the last visible seam between sleeve and wrist
 P=weave(g,[mix(E,W,.77),mix(E,W,.926),mix(E,W,.986),mix(E,W,1.05)],V([.673,.686,.646,.44])*r,a.silk if not a.orc else a.skin,20 if a.orc else 23,n=20,q=9,up=Y)
 wt=step(W[2]+.046*u,W[2]-.017*u,g.v[-1][:,2]);g.weight([(lo,1-wt),(hand,wt)])
 # dome built from articulated ribs and sculpted leaf trim
 g.bone(arm)
 L=len(g.v)
 if k=='S':
  P=[B-X*s*.047,B+V([0,-.005,-.04]),mix(B,E,.52)]
  armlet=weave(g,P,V([.944,1.514,1.218])*r,a.coat,23,n=44,q=16,folds=.0043,spin=s*.177,up=Y)
  for j in [12,14]:lineTrim(g,armlet[j],a.silk,.0061,True)
 else:
  ang=ry(-s*.18)
  centre=B+V([-.006*s,-.002,.008])
  thick={'Y':.908,'N':.966,'K':1.,'A':1.078}[k]
  rad=V([.109,.116,.082])*thick
  g.orb(centre,rad,tone(a.silk,.806),24,ang,n=27,m=15)
  for j in range(3):
   arc=centre+V([s*.008*j,0,.02-j*.025])*u
   g.ring(arc,[rad[0]*(1.-j*.016),rad[1]*(1.-j*.016)],.00383,a.gold,3,ang,n=46,m=7)
  # Lamellar leaves point outward, each with a tapered inlaid spine
  n=13 if k!='N' else 10
  for j in range(n):
   angle=(j/(n-1)-.5)*4.27
   h=V([s*cos(angle),sin(angle),0])
   nor=unit(h+.91*Z)
   origin=centre+h*.041*thick+Z*.069*thick
   Q=cos(angle*.61)
   delta=h*(.093 if k=='A' else .063 if k=='N' else .076)*thick+Z*(-.101 if k=='N' else -.084 if k=='Y' else -.076)*thick
   if k=='K':delta=delta+.013*Z+.019*h
   g.plate(origin,delta,nor,(.021 if n>10 else .029)*u,.0096,tone(a.silk,1.24) if j%2 else a.coat,24)
   for e in [-1,1]:
    g.tube([origin+.002*nor,origin+.26*delta+e*.018*np.cross(nor,h-Z*.51)+nor*.004,origin+.78*delta+e*.007*np.cross(nor,h-Z*.51)+.004*nor,origin+delta+.002*nor],V([.001,.00222,.00179,.00037]),a.gold,3,n=6,q=9)
   g.tube([origin,origin+delta*.46+nor*.012,origin+delta],V([.002,.0016,.00044]),a.gold,3,n=6,q=7)
  if k in 'AKY':
   Q=centre+X*s*.112*thick;brooch(g,Q,[s,0,.37],Z,.026,.037,a.gold,a.stone)
  if k=='N':
   Q=centre+.098*X*s+.024*Z
   for j in range(3):
    g.ring(Q,[.031+j*.008,.047+j*.004],.001826,a.gold,3,ry(s*1.316),n=32,m=6)
 for d in g.v[L:]:
  fac=step(-.096,.088,(d[:,0]-B[0])*s)*.71+.183
  g.weight([('chest',1.-fac),(arm,fac)],d)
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
 if k in 'NK':w*=.877
 if k=='S':w*=.838;d*=.88
 x0=wide*.751/w
 pr=V([[.124,1.,1.,.094],[.147,1.004,.993,.09],[.206,.969,.981,.085],[.368,.892,.884,.062],[.544,.789,.775,.046],[.676,.733,.679,.041],[.884,.661,.607,.009],[1.02,x0,.513,-.021],[1.13,.921*x0,.483,-.041]])*V([hip,w,d,d])
 if k=='K':pr[:4,0]+=[.186,.161,.127,.073]
 base=lathe(g,[0,0,0],pr,a.coat if k!='S' else a.silk,23,fold=.0121,flutes=19,n=134,q=34,drape=.018)
 for j in [0,2,4]:lineTrim(g,base[j],a.gold if j!=2 else a.silk,.002526 if j==2 else .00425,True)
 for s,sd in sidePairs():
  startA,endA=(.081,2.9) if s>0 else (-2.9,-.081)
  def curve(P,ang,t):
   P[:,:,2]+=(1.-t)**1.65*(.121+.116*np.cos(ang*2.451)+.045*np.sin(ang*6.019))
   return P
  layer=lathe(g,[0,0,0],pr,a.silk if k!='S' else a.coat,25,n=69,q=29,fold=.0113,flutes=17,twist=.106*s,start=startA,end=endA,mod=curve,thick=.011)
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
def fullmodel(g,a):
 k=a.k;modelHead(g,a);hairstyle(g,a)
 g.group(k+' · '+people[k]+' / 衣冠',maskOf[k],k+'.')
 armsJoints(g,a);torso(g,a)
 for s,sd in sidePairs():
  g.group(k+' · '+people[k]+' / '+('左臂及手' if s==1 else '右臂及手'),maskOf[k],k+'.')
  sleeve(g,a,s,sd)
 g.group(k+' · '+people[k]+' / 袍摆与靴',maskOf[k],k+'.')
 legs(g,a);mantle(g,a)
if __name__=='__main__':
 from occlude import bake
 g=Skin()
 for k in ids:
  fullmodel(g,A[k]);print(k,g.n,flush=True)
 g.save('wardrobe');bake('wardrobe',24)
