from beasts import *
neckN=18;tailN=26
def serpent(g,id,neck):
 base,sc,mid,light,dark,bone,under,gilt,gem,web=pal[id];king=id in 'ND';T=id=='T'
 n=neckN if neck else tailN;name='neck' if neck else 'tail'
 t=np.linspace(0,1,n)
 x=t*(3.56 if neck else 7.72)
 r=(.495+.477*(1.-t)**2+.036*np.cos(t*6.5)) if neck else .033+.762*(1.-t)**1.61
 a=np.arange(28)*2*pi/28
 tube=np.stack([np.broadcast_to(x[:,None],(n,len(a))),r[:,None]*np.cos(a),r[:,None]*np.sin(a)*(1.18 if neck else 1.07)],-1)
 cl=(1.+.13*np.sin(a)+.03*np.cos(8*a))[None,:,None]*np.ones((n,1,1))*tone(base,.89)
 bs=np.array([g.bindex(name+str(i)) for i in range(n)])[:,None]
 g.grid(tube,cl,1,bone=np.repeat(bs,len(a),axis=1))
 for i,(xx,w) in enumerate(zip(x,r)):
  g.bone(name+str(i))
  # ridged back spines and folded cheek scales
  d=1 if neck else -1;f=i/(n-1)
  length=((.414+.274*f) if king else .4)*(1 if neck else .79*(1.-f)+.15)
  if (not neck or i>0) and (i%2==0 or neck or i>n-6):
   p=V(xx,0,w*(1.04 if neck else .94));A=.125 if neck else .04+.1*(1.-f)
   g.tube([p+V(d*.076,0,-.14),p+V(-d*.051,0,.077),p+V(-d*.295,0,length*.78),p+V(-d*.385,0,length)],[(A*.78,A*2.1),(A,A*1.81),(A*.56,A*.71),(.003,.002)],light if i%3==0 else mid,2,n=10,q=8,shade=True)
  for j in range(10 if neck else 8):
   angle=(j+.5)*(2*pi/(10 if neck else 8))
   nor=V(0,cos(angle),sin(angle))
   vent=sin(angle)<-.55
   cc=(light if vent else mid if j%3==1 else sc)
   offs=V(xx,0,0)+nor*w*V(1,.96,1.146 if neck else 1.032)
   size=.234 if neck else .274+.091*(1-f)
   g.plate(offs,V(-size*d*1.69,0,0)+nor*(w*.098+.057),nor,w*(.37 if neck else .46),.031+.107*w,tone(cc,.85+.13*sin(i*3.348+j*.798)),2,detail=int(king and neck and j in (0,4) and i%3==0))
  if neck and king and i in (2,3,5,6):
   g.ring([xx,0,0],(w*1.28+.096,w*1.065+.092),.064 if i in (3,5) else .03,gilt,3,ry(pi/2),n=38)
  if neck and (i%2==1):
   for s in (-1,1):
    a=V(xx,s*w*.694,w*.701)
    g.tube([a,a+V(-.14,s*.13,.108),a+V(-.504,s*.232,.37)],[.088,.102,.002],sc if i%4==1 else mid,2,n=7)
  if not neck and i>=n-5:
   for s in (-1,1):
    g.plate([xx,s*w,0],[.49,s*(.23-(i-(n-5))*.024),.03],[0,0,1],.13,.06,mid,2)
def torso(g,id):
 base,sc,mid,light,dark,bone,under,gilt,gem,web=pal[id]
 g.bone('chest')
 H=loft(g,[(-2.64,.44,2.612,1.972),(-2.04,.861,3.017,1.203),(-1.54,.912,3.216,1.154),(-.685,.891,3.315,1.324),(.178,1.016,3.502,1.059),(.947,1.093,3.537,1.088),(1.531,.873,3.33,1.377),(1.816,.596,3.177,1.822),(1.988,.065,2.867,2.299)],base,q=44,ex=.93)
 for i in range(14):
  x=1.697-i*.289;w,hi,lo=H(x)
  for j in range(16):
   a=(j+.5)*pi/8
   n=V(0,cos(a),sin(a))
   p=V(x,w*cos(a),.5*(hi+lo)+.5*(hi-lo)*sin(a))
   g.plate(p,[-.558,.048*cos(a),.035*sin(a)],n,.255,.141,tone(mid if sin(a)<-.55 or j%4==0 else sc,.839+.154*sin(i*4.5+j*.347)),2)
  if i>=4:
   p=V(x,0,hi-.05)
   g.tube([p,p+V(-.146,0,.268),p+V(-.415,0,.488)],[(.116,.241),(.112,.156),(.003,.003)],light if i%3==0 else mid,2,n=10,q=7)
 for s in (-1,1):
  g.orb([.878,s*.828,2.436],[.794,.463,.964],base,1,ry(-.224),20,17)
  for j in range(5):
   a=V(1.226-j*.222,s*1.127,2.842-.213*j)
   g.plate(a,V(-.976,s*.12,.18),V(.33,s,.24),.377,.26,mid if j<2 else sc,2,detail=1)
  if id=='Z':
   # fissures with a thin luminous core
   for j in range(4):
    st=V(1.437-j*.454,s*1.321,2.636-j*.103);P=[st+V(-.11*i,s*.017*sin(i),-.186*i+.098*sin(i*5+j)) for i in range(6)]
    g.tube(P,[.01,.052,.073,.04,.038,.001],'462720',0,n=8)
    g.tube(V(P)+V(0,s*.033,0),[.006,.028,.044,.025,.018,.001],'ffc953',14,n=6)
 if id in 'ND':
  g.orb([1.755,0,2.112],[.295,.715,.67],under,3,n=20)
  for j in (1,2,3):
   g.ring([2.03-j*.038,0,2.166],.211*j,.044,gilt,3,ry(pi/2),n=38)
  g.orb([2.075,0,2.167],[.106,.184,.187],gem,6,n=8)
legs={'fore':V([[1.019,.841,2.503],[.383,1.113,1.541],[1.168,1.207,.435],[1.339,1.195,.187]]),'hind':V([[-1.689,.685,2.311],[-.777,.985,1.305],[-1.888,1.104,.661],[-1.572,1.192,.192]])}
def leg(g,id,side,front):
 base,sc,mid,light,dark,bone,under,gilt,gem,web=pal[id]
 label=('fore' if front else 'hind')+side
 s=1 if side=='L' else -1
 p=legs[label[:-1]]*V(1,s,1)
 for j in range(3):
  g.bone(label+str(j));a,z=p[j],p[j+1];v=z-a
  r=(.457 if front else .615) if j==0 else (.322 if j==1 else .212)
  if not front and j==1:r=.299
  R=triad(v)
  g.orb(a,[r,r,r*1.055],sc if j else base,1,R,n=15,m=10)
  g.tube([a-.091*v,a+v*.298,a+v*.687,z],[r*.86,r*1.037,r*.744,r*.7],base,1,n=16,q=11)
  if j<=1:
   for i in range(5):
    a1=a+v*(.04+i*.18);w=r*(1-.057*i)
    for k in range(5):
     theta=pi*2*k/5.;n=R@V(0,cos(theta),sin(theta))
     g.plate(a1+n*w*.856,v*.37+n*r*.218,n,r*.691,r*.327,mid if (k==1 or i==0) else sc,2)
  if j==1:
   g.tube([a,a+V(-.293,s*.061,.11),a+V(-.619,s*.081,.305)],[.196,.126,.002],bone,4,n=9,q=7)
   if id in 'ND':
    for t in (.56,.66,.85):
     g.ring(a+v*t,.33-.016*t,.046 if t==.66 else .024,gilt,3,R@ry(pi/2),n=23)
 g.bone(label+'3')
 a=p[3];g.orb(a,[.415,.376,.208],base,1,n=18,m=10)
 for i in range(4):
  f=i-1.5
  b=a+V(.22,.163*f,-.004)
  c=b+V(.398-.062*abs(f),.081*f,-.078)
  g.tube([b-V(.16,0,0),b,b+V(.133,.045*f,.066),c],[.121,.151,.132,.088],sc,1,n=12,q=11)
  g.orb(b+V(.091,.03*f,.081),[.161,.107,.092],mid,2,n=10,m=7)
  g.tube([c-V(.081,0,-.029),c+V(.038,.009*f,.012),c+V(.21,.037*f,-.095)],[.097,.078,.002],bone,4,n=11,q=9)
 g.tube([a+V(-.13,-.152*s,.08),a+V(-.124,-.333*s,.036),a+V(.151,-.484*s,.015)],[.105,.099,.003],bone,4,n=10,q=7)
# articulated wing membrane follows finger bones
shoulder=V(.593,.791,2.981)
elbow=V(-.845,2.512,3.744)
wrist=V(1.32,4.671,4.683)
tips=V([[-.24,9.6,4.551],[-2.114,8.054,4.112],[-3.58,6.402,3.822],[-4.122,4.552,3.323],[-4.202,2.71,2.866],[-3.166,1.024,2.452],[-1.69,.688,2.543]])
def wing(g,id,s,low=False):
 base,sc,mid,light,dark,bone,under,gilt,gem,web=pal[id]
 label='wing'+('L' if s==1 else 'R')
 S=V(1,s,1);sh=shoulder*S;el=elbow*S;wr=wrist*S;wt=tips*S
 for j,(a,b,r) in enumerate([(sh,el,.268),(el,wr,.202)]):
  g.bone(label+str(j))
  g.tube([a,lerp(a,b,.352)+Z*.116,b],[r*1.19,r,r*.681],base,1,n=12 if not low else 5,q=9 if not low else 3)
  if not low:
   g.orb(b,[r*1.178]*3,mid,2,n=15,m=10)
   for i in range(8):
    p=lerp(a,b,.081+i*.115)+Z*(r*.967+.053)
    g.plate(p,(b-a)*.19+Z*.036,Z,r*.88,r*.379,light if i==0 else sc,2)
   g.tube([b,b+V(.128,s*.091,.31),b+V(.468,s*.105,.569)],[r*.771,r*.51,.003],bone,4,n=10,q=7)
 def finger(j,t):
  return wr+(wt[j]-wr)*t+V(1.42 if j==0 else .03,s*.49,.87-j*.051)*t*(1-t)
 for j in range(7):
  g.bone(label+str(j+2))
  u=np.linspace(0,1,4 if low else 20)
  path=np.stack([finger(j,k) for k in u]);r=(.148 if j==0 else .093)
  g.tube(path,r*(1.-u*.941),mid if j==0 else sc,2,n=5 if low else 9)
  if not low:
   g.tube(path+Z*(r*(.85-u*.82))[:,None],.031*(1.-u*.926),light if j==0 else mid,2,n=5)
   g.tube([path[-2],path[-1],path[-1]+(path[-1]-path[-2])*.67-Z*.16],[.041,.043,.001],bone,4,n=9)
  if j==6:continue
  # ribs joined by interpolated plates. Distinct matrices at either edge
  count=5 if low else 12
  v=np.linspace(0,1,count)
  p=[];cc=[];bb=[]
  for index,f in enumerate(v):
   g.bone(label+'web%d_%d'%(j,index))
   scallop=sin(pi*f)**.78
   ff=u*(1.-(.092 if j<5 else .055)*scallop)
   Q=np.stack([lerp(finger(j,k),finger(j+1,k),f) for k in ff])
   Q+=Z*(scallop*(.166*ff+.344*ff*(1.-ff)-.059*ff**10))[:,None]
   p.append(Q);bb.append([g.id]*len(u))
   intensity=1.-.316*u-.235*abs(cos(pi*f))+.101*np.sin(6.*f+u*3.)
   cc.append(tone(web,1)*intensity[:,None])
   if not low and index in (1,5,10):
    g.tube(Q+Z*.006,(.009+.008*(index!=5))*(1.-u*.888),mid if index!=5 else sc,2,n=5)
  g.grid(np.stack(p),np.stack(cc),5,False,bone=bb)
 # inner propatagium
 idx=lambda i:g.bindex(label+str(i))
 g.mesh([sh,el,wr,wt[-1]],[[0,1,3],[1,2,3]],under,5,bone=[idx(0),idx(0),idx(1),idx(8)])
def beast(g,id,mask):
 g.group(dict(N='诺兹多姆 · 日轮冠',T='提克 · 赤翼',Z='兹里昂 · 断角',D='永恒之影 · 月蚀')[id],mask,id+'.')
 torso(g,id);serpent(g,id,True);serpent(g,id,False);head(g,id)
 for side in 'LR':
  for fore in (True,False):leg(g,id,side,fore)
  wing(g,id,1 if side=='L' else -1)
