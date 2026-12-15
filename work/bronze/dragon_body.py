from beasts import *
from drakebio import *
from muscle import limb,layered
neckN=18;tailN=26
def serpent(g,id,neck):
 base,sc,mid,light,dark,bone,under,gilt,gem,web=pal[id];king=id in 'ND';T=id=='T'
 n=neckN if neck else tailN;name='neck' if neck else 'tail'
 t=np.linspace(0,1,n)
 x=t*(3.56 if neck else 7.72)
 r=(.367+.823*(1.-t)**1.756+.026*np.cos(t*6.5)) if neck else .033+.762*(1.-t)**1.61
 a=np.arange(28)*2*pi/28
 tube=np.stack([np.broadcast_to(x[:,None],(n,len(a))),r[:,None]*np.cos(a),r[:,None]*np.sin(a)*(1.18 if neck else 1.07)],-1)
 cl=(1.+.13*np.sin(a)+.03*np.cos(8*a))[None,:,None]*np.ones((n,1,1))*tone(base,.89)
 bs=np.array([g.bindex(name+str(i)) for i in range(n)])[:,None]
 g.grid(tube,cl,1,bone=np.repeat(bs,len(a),axis=1))
 if neck:chin_fan(g,id,x,r,n,under)
 for i,(xx,w) in enumerate(zip(x,r)):
  g.bone(name+str(i))
  # ridged back spines and folded cheek scales
  d=1 if neck else -1;f=i/(n-1)
  mantle(g,id,i,xx,w,f,neck,sc,mid,under)
  length=((.42+.238*f) if king else .301)*(.834 if neck else .79*(1.-f)+.15)
  if (not neck or i>0) and (i%2==0 or i>n-6):
   p=V(xx,0,w*(1.04 if neck else .94));A=.144 if neck else .04+.1*(1.-f)
   g.tube([p+V(d*.076,0,-.14),p+V(-d*.051,0,.077),p+V(-d*.295,0,length*.78),p+V(-d*.385,0,length)],[(A*.78,A*2.1),(A,A*1.81),(A*.56,A*.71),(.003,.002)],dorsal(id),4,n=12,q=12,shade=True)
  # broad overlapping throat scutes and narrow lateral upturned spines
  if neck:
   ang=np.linspace(-pi*.5-1.046,-pi*.5+1.046,19)
   lines=[];tones=[]
   for offset,mag,sh in [(-.223,.924,.44),(-.202,1.042,.671),(-.057,1.04,.89),(.065,1.078,1.04),(.164,1.027,.86),(.212,.881,.39)]:
    q=(1.+.12*abs(np.sin(ang))**3)*w*mag
    lines.append(np.stack([xx+.31*np.cos(ang)**2+.07*cos(i*.347)*np.cos(ang*2.2)+offset+0*ang,np.cos(ang)*q,np.sin(ang)*q*1.157],1))
    tones.append(tone(under,sh)*(.696+.344*abs(np.sin(ang)))[:,None])
   g.grid(V(lines),V(tones),1,False)
   if i%2==1 and i>6:
    for s in (-1,1):
     a=V(xx,s*w*.645,w*.78)
     g.tube([a,a+V(-.142,s*.131,.139),a+V(-.335,s*.247,.393),a+V(-.631,s*.248,.368)],[.124,.129,.071,.002],dorsal(id),4,n=11,q=11,shade=True)
     g.plate([xx,s*w*.811,-w*.526],[-.497,s*.093,-.12],V(0,s,-.53),.29*w,.115,mid if i<5 else sc,1)
  else:
   for s in (-1,1):
    if i%2==0:
     a=V(xx,s*w*.86,.27*w)
     g.tube([a,a+V(.187,s*.163,.075),a+V(.558,s*.246,.245)],[.084,.074,.002],bone,4,n=7)
   if i>=n-5:
    for s in (-1,1):
     g.plate([xx,s*w,0],[.49,s*(.23-(i-(n-5))*.024),.03],[0,0,1],.13,.06,bone,4)
def torso(g,id):
 base,sc,mid,light,dark,bone,under,gilt,gem,web=pal[id]
 g.bone('chest')
 H=loft(g,[(-2.64,.44,2.612,1.972),(-2.04,.861,3.017,1.203),(-1.54,.912,3.216,1.154),(-.685,.891,3.315,1.324),(.178,1.291,3.712,.881),(.947,1.279,3.798,.894),(1.531,1.062,3.453,1.144),(1.816,.815,3.277,1.523),(1.988,.065,2.867,2.299)],base,q=44,ex=.93)
 for i in range(14):
  x=1.697-i*.289;w,hi,lo=H(x)
  for j in range(0,16):
   a=(j+.5)*pi/8
   n=V(0,cos(a),sin(a))
   p=V(x,w*cos(a),.5*(hi+lo)+.5*(hi-lo)*sin(a))
   g.plate(p,[-.534,.048*cos(a),.035*sin(a)],n,.279,.106,tone(mid if sin(a)<-.55 or j%4==0 else sc,.839+.154*sin(i*4.5+j*.347)),2)
  if i>=4:
   p=V(x,0,hi-.05)
   g.tube([p,p+V(-.146,0,.268),p+V(-.415,0,.488)],[(.116,.241),(.112,.156),(.003,.003)],bone,4,n=12,q=9)
 for s in (-1,1):
  sinew(g,V([[1.164,.474,3.673],[1.062,.808,3.412],[.945,.909,3.105],[.791,.882,2.719],[.764,.942,2.078],[.729,.847,1.697],[.803,.625,1.384],[.931,.464,1.213]])*V(1,s,1),[(.11,.181),(.384,.543),(.556,.77),(.642,.998),(.647,.958),(.493,.717),(.192,.468),(.061,.09)],base,q=32,n=27,facet=.811)
  if s==-1 or id!='Z':
   for k in range(6):
    for j in range(5):
     angle=-.78+.356*j
     radius=.633*(1.-.066*abs(k-3.))
     normal=V(sin(angle),s*cos(angle),.083*(k-2))
     center=V(.937-.047*(4-k),s*.907,1.921+.261*k)
     cod=V(sin(angle)*1.033,s*cos(angle)*radius,.0)
     pos=center+cod
     D=V(-.147,-.026*s,-.338)+V(-cos(angle),s*sin(angle),.0)*.322
     layered(g,pos-.25*D,pos+D,.221,.126,normal,tone(sc if k<3 or j==4 else dorsal(id),.89+.168*cos(j*1.774+k)))
  if id=='Z' and s==1:
   for j in range(3):
    P=V([[1.337,s*1.384,2.986],[1.134,s*1.443,2.792],[1.048,s*1.429,2.598],[.877,s*1.421,2.521],[.74,s*1.441,2.222]])+V(-j*.197,s*.012*sin(j),-.118*j)
    g.tube(P,[.002,.046,.078,.063,.002],'4a271d',0,n=9)
    g.tube(P+V(0,.021*s,0),[.003,.028,.051,.028,.001],'ffb236',14,n=9)
legs={'fore':V([[1.019,.841,2.503],[.383,1.113,1.541],[1.168,1.207,.435],[1.339,1.195,.187]]),'hind':V([[-1.689,.685,2.311],[-.777,.985,1.305],[-1.888,1.104,.661],[-1.572,1.192,.192]])}
def leg(g,id,side,front):
 limb(g,id,side,front,legs,pal)
# articulated wing membrane follows finger bones
shoulder=V(.593,.791,2.981)
elbow=V(-.845,2.512,3.744)
wrist=V(1.32,4.671,4.683)
tips=V([[-.24,9.6,4.551],[-2.114,8.054,4.112],[-3.58,6.402,3.822],[-4.122,4.552,3.323],[-4.202,2.71,2.866],[-3.166,1.024,2.452],[-1.69,.688,2.543]])
def wing(g,id,s,low=False):
 base,sc,mid,light,dark,bone,under,gilt,gem,web=pal[id]
 label='wing'+('L' if s==1 else 'R')
 S=V(1,s,1);sh=shoulder*S;el=elbow*S;wr=wrist*S;wt=tips*S
 for j,(a,b,r) in enumerate([(sh,el,.334),(el,wr,.244)]):
  g.bone(label+str(j))
  if not low:wingarm(g,id,j,a,b,r,s,base,sc,light,mid,dark,bone)
  else:g.tube([a,lerp(a,b,.352)+Z*.116,b],[r*1.19,r,r*.681],base,1,n=5,q=3)
 def finger(j,t):
  return wr+(wt[j]-wr)*t+V(1.42 if j==0 else .03,s*.49,.87-j*.051)*t*(1-t)
 for j in range(7):
  g.bone(label+str(j+2))
  u=np.linspace(0,1,4 if low else 31)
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
   ff=u*(1.-(.156 if j<5 else .078)*scallop)
   Q=np.stack([lerp(finger(j,k),finger(j+1,k),f) for k in ff])
   Q+=Z*(scallop*(.166*ff+.344*ff*(1.-ff)-.059*ff**10))[:,None]
   p.append(Q);bb.append([g.id]*len(u))
   intensity=1.188-.139*u-.42*abs(cos(pi*f))**4+.082*np.sin(6.*f+u*3.)+.036*np.sin(27.*f+u*4.)-.197*u**14
   cc.append(tone(web,1)*intensity[:,None])
   if not low and index in (1,5,10):
    g.tube(Q+Z*.006,(.013+.008*(index!=5))*(1.-u*.933),tone(web,.791 if index!=5 else .718),2,n=5)
  g.grid(np.stack(p),np.stack(cc),5,False,bone=bb)
 # inner propatagium
 idx=lambda i:g.bindex(label+str(i))
 g.mesh([sh,el,wr,wt[-1]],[[0,1,3],[1,2,3]],under,5,bone=[idx(0),idx(0),idx(1),idx(8)])
def beast(g,id,mask):
 g.group(dict(R='红龙 · 焰帆',N='诺兹多姆 · 日轮冠',T='提克 · 赤翼',Z='兹里昂 · 断角',D='永恒之影 · 月蚀')[id],mask,id+'.')
 torso(g,id);serpent(g,id,True);serpent(g,id,False);head(g,id)
 for side in 'LR':
  for fore in (True,False):leg(g,id,side,fore)
  wing(g,id,1 if side=='L' else -1)
