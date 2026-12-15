from craft import *
# local +X is forward, +Z is dorsal
pal={
 'N':('936039','bd7d3f','e3ad5e','f1c878','433028','d7b881','603721','ffd88a','54e0ec','b65726'),
 'T':('754331','b34d29','dc7a3c','ffbc7b','452b31','dcaa80','542231','f3b865','87eeb8','c44926'),
 'Z':('625349','846d50','afa27d','d5c49c','3e3540','b9b4a5','3a3242','d6baa0','ffc273','836559'),
 'D':('202435','37394d','525569','9eb1cd','15141f','73758a','231b34','96acce','ed5cfa','442850')}
eyes=lambda s: (V(.37,s*.619,.227),rz(s*1.20)@ry(-.05)@rx(-s*.155))
jaw_origin=V(-.34,0,-.17)
def loft(g,controls,c,k=1,n=48,q=32,ex=.76,pattern=0):
 # x y-radius upper-z lower-z
 H=PchipInterpolator(V(controls)[:,0],V(controls)[:,1:],axis=0)
 t=np.linspace(controls[0][0],controls[-1][0],q)
 w,hi,lo=H(t).T;u=np.arange(n)[None,:]*2*pi/n
 l=lambda x: np.sign(x)*np.abs(x)**ex
 y=w[:,None]*l(np.cos(u));z=(hi+lo)[:,None]/2+((hi-lo)/2)[:,None]*l(np.sin(u))
 p=np.stack([y*0+t[:,None],y,z],2)
 shade=.84+.18*np.sin(u)+.028*np.cos(6*u+t[:,None]*4)
 g.grid(p,tone(c,1)*shade[...,None],k)
 return H
def head(g,id):
 base,sc,mid,light,dark,bone,under,gilt,gem,web=pal[id]
 big=id in ('N','D');T=id=='T';rnd=random.Random(23)
 g.bone('skull')
 H=loft(g,[(-1.06,.07,.16,.02),(-.88,.53,.49,-.25),(-.48,.715,.67,-.32),(-.09,.748,.745,-.29),(.22,.69,.64,-.185),(.5,.598,.45,-.128),(.83,.45,.284,-.084),(1.16,.416,.281,-.117),(1.43,.39,.334,-.105),(1.67,.274,.265,-.159),(1.79,.047,.083,-.245),(1.799,.002,-.14,-.17)],base,n=56,q=58)
 # inner palette, gum and a sharply articulated lower jaw
 g.orb((.66,0,-.134),(1.05,.377,.059),'2b131a',0,n=28)
 for s in (-1,1):
  g.tube([(-.37,s*.59,-.22),(.04,s*.624,-.159),(.52,s*.476,-.07),(.94,s*.342,-.041),(1.38,s*.287,-.069),(1.708,s*.153,-.111)],[.095,.08,.076,.063,.058,.027],under,1,n=10,q=23)
  g.tube([(-.22,s*.493,-.15),(.31,s*.47,-.104),(.79,s*.356,-.056),(1.16,s*.32,-.081),(1.47,s*.277,-.079),(1.666,s*.17,-.128)],[.109,.089,.069,.071,.071,.045],base,1,n=14,q=25)
  for i in range(13):
   x=.336+i*.103;w,hi,z=H(x);y=s*w*.750
   L=(.16 if i in (2,10) else .073+.04*rnd.random())
   g.tube([(x,y,z+.048),(x+.01,y+s*.034,z-.024),(x-.038,y-s*.016,z-L)],[.056,.043,.002],bone,4,n=8,q=5)
 g.bone('jaw')
 loft(g,[(-.69,.15,-.179,-.315),(-.48,.477,-.223,-.464),(-.11,.603,-.245,-.587),(.178,.575,-.214,-.558),(.58,.446,-.166,-.456),(1.08,.362,-.155,-.376),(1.49,.319,-.175,-.363),(1.72,.086,-.187,-.276),(1.734,.003,-.211,-.241)],base,1,n=38,q=32)
 g.orb((.664,0,-.184),(.97,.377,.058),'421921',0,n=24)
 g.orb((.617,0,-.141),(.89,.285,.056),'924844',1,n=24)
 for s in (-1,1):
  g.tube([(-.57,s*.322,-.339),(-.16,s*.561,-.31),(.177,s*.55,-.27),(.69,s*.405,-.207),(1.18,s*.354,-.201),(1.58,s*.29,-.223),(1.717,s*.072,-.242)],[.05,.07,.061,.057,.044,.03,.005],mid,2,q=23)
  for i in range(9):
   x=.39+i*.133;y=s*(.471-.135*x);z=-.23+.052*sin(x*2.15)
   g.tube([(x,y,z-.012),(x+.009,y+s*.029,z+.032),(x-.022,y+s*.025,z+(.147 if i in (0,7) else .086))],[.048,.034,.001],bone,4,n=7,q=4)
  for i in range(9):
   f=i/8;x=1.46-f*1.58;y=s*(.21+.267*f);z=-.29-.145*f
   g.plate([x,y,z],[-.27-f*.16,s*.034,-.083-.106*f],[.0,s*.66,-.8],.094+.04*f,.066+.061*f,mid if i%3 else sc)
  for j in range(3):
   a=V([.23-.266*j,s*(.43-j*.026),-.4])
   g.tube([a,a+V(-.24,s*.094,-.12),a+V(-.5-.15*j,s*.2,-.139-.09*j)],[(.14,.121),(.116,.096),(.002,.002)],light if j==1 else sc,2,n=12,q=9)
 # chin spear, serrated beard feathers
 for i in range(7 if big else 4):
  f=i/6;a=V(1.44-i*.16,0,-.336-i*.027)
  L=(.22+.446*f) if big else .19
  g.tube([a,a+V(-.15,0,-L*.52),a+V(-.42,0,-L)],[(.12,.109),(.092,.118),(.002,.002)],mid if i%2==0 else light,2,n=9,q=8)
 g.bone('skull')
 for s in (-1,1):
  # cheek layering
  for j in range(3):
   for i in range(6 if j<2 else 4):
    f=i/5;x=.52-.18*i-.085*j;w,hi,lo=H(x)
    y=s*(w*(.882+.09*j)+.013);z=-.092+j*.12+.055*sin(f*3.1)
    g.plate([x,y,z],[-.28-.38*f,s*(.092+.206*f),-.135+.087*j+.054*f],[.06,s,-.44+.35*j],.13+.062*f,.076+.072*f,tone(sc if j!=1 else mid,.87+.16*rnd.random()),detail=int(i>=4 and j==1 and big))
  # swept blade whiskers
  for j in range(4):
   a=V(-.335-j*.09,s*(.61-.03*j),-.167+j*.139)
   L=(.89+j*.145)*(.71 if T else .87 if not big else 1)
   g.tube([a,a+V(-.243,s*.18,.003),a+V(-L*.6,s*.33,.0+j*.057),a+V(-L,s*(.37+.13*(3-j)),.173*j-.246)],[(.139,.135),(.132,.143),(.087,.105),(.001,.001)],light if j in (0,3) else mid,2,n=13,q=12,shade=True)
  # nostrils, muzzle ridges
  nr=rz(s*.97)@ry(-.6)
  g.orb([1.423,s*.293,.189],[.138,.215,.138],sc,2,nr,22,12)
  np0=V(1.438,s*.288,.214)+nr@V(.098,0,0)
  g.orb(np0,[.044,.121,.068],'1e1418',0,nr,20,9)
  g.tube([np0+nr@V(.006,.117*cos(a),.065*sin(a)) for a in np.linspace(-.5,pi+.35,14)],np.linspace(.024,.012,14),light,2,n=7)
  g.tube([(.3,s*.6,.064),(.61,s*.536,.111),(.98,s*.423,.103),(1.26,s*.373,.066),(1.486,s*.329,.112)],[.099,.077,.051,.045,.008],mid,2,n=12,q=23)
  for i in range(8):
   x=.67+i*.101;w,hi,lo=H(x)
   g.plate([x,s*w*.858,hi*.67],[-.196,s*.058,-.015],[.2,s,.65],.076,.042,mid if i%2 else sc)
  # large socket, eye and two moving lids
  E,R=eyes(s);suffix='L' if s==1 else 'R'
  g.orb(E-R[:,0]*.033,[.167,.29,.222],dark,0,R,n=34,m=16)
  g.bone('eye'+suffix)
  g.orb(E,[.198,.198,.198],gem,7,R,44,26,aux=True)
  for sign in (1,-1):
   g.bone(('up' if sign==1 else 'dn')+suffix)
   u,v=np.meshgrid(np.linspace(-pi/2,pi/2,33),np.linspace(.0,pi*.66,13))
   phi=v+.05*(np.sin(u)**2)
   shape=np.stack([np.cos(phi)*np.cos(u),np.sin(u),sign*np.sin(phi)*np.cos(u)],2)
   lid=E+(.208*shape)@R.T
   g.grid(lid,base if sign<0 else sc,1,False,flip=sign<0)
   g.tube(lid[0],np.linspace(.015,.021,33),under,1,n=7,up=Z)
   g.tube(lid[1],.012,mid,2,n=6)
  g.bone('skull')
  g.tube([E+R@V(.076,.28*cos(t),.187*sin(t)) for t in np.linspace(pi,2*pi,21)],.04,mid,2,n=8)
  # mobile brow and two long crown ridges
  g.bone('brow'+suffix)
  g.tube([(.76,s*.433,.264),(.59,s*.569,.366),(.316,s*.693,.444),(-.096,s*.721,.573),(-.542,s*.743,.558),(-1.011,s*.865,.681)],[.016,.081,.114,.159,.14,.005],mid,2,n=13,q=23,shade=True)
  for j in range(5):
   a=V(.556-.169*j,s*(.557+.035*j),.341+j*.044)
   g.plate(a,V(-.334-j*.044,s*.133,.177+j*.034),V(.3,s,1),.118+j*.009,.07+j*.014,light if j==2 else mid,2,detail=1 if j==3 else 0)
  g.bone('skull')
  # primary horns and bands
  ha=V(-.487,s*.453,.513)
  offs=V([(0,0,0),(-.292,.115,.239),(-.746,.27,.49),(-1.19,.37,.591),(-1.648,.448,.868),(-1.81,.465,1.178)]) if big else (V([(0,0,0),(-.362,.17,.208),(-.784,.36,.27),(-1.23,.57,.347),(-1.54,.539,.659),(-1.46,.44,.883)]) if T else V([(0,0,0),(-.251,.092,.161),(-.567,.195,.243),(-.907,.303,.261),(-1.224,.355,.361),(-1.401,.361,.483)]))
  if id=='Z' and s==-1:offs[-2:]=offs[3]+(offs[-2:]-offs[3])*.26
  hp=ha+offs*V(1,s,1);hr=(1 if big else .798)*V([.192,.252,.178,.119,.066,.002])
  if id=='Z' and s==-1:hr[-1]=.043
  g.tube(hp,hr,bone if id!='D' else mid,4,n=26,q=90,rib=15,shade=True,twist=1.1)
  for i in ([.53,1.09,1.31,2.64,2.77,3.77] if big else [.8,1.12,2.87]):
   pos=CubicSpline(np.arange(6),hp);dr=unit(pos(i,1));rad=PchipInterpolator(np.arange(6),hr)(i)
   g.ring(pos(i),rad*1.036,.022 if i>1.16 else .047,gilt if i>1 else mid,3,triad(dr)@ry(pi/2),n=28,m=8)
  g.tube([(-.331,s*.486,.091),(-.732,s*.691,.185),(-1.09,s*.798,.34),(-1.69,s*1.015,.381),(-1.906,s*1.15,.578)],[.13,.176,.132,.075,.003],bone,4,n=16,q=54,rib=9,shade=True)
  if big or T:
   a=V(-.726,s*.887,.018)
   g.ring(a,.16,.023,gilt,3,rx(pi/2),n=28)
   g.orb(a-Z*.188,[.052,.047,.08],gilt,3,n=12)
   g.tube([a-Z*.207,a-Z*.299,a-Z*.498],[.009,.064,.002],gem,6,n=6)
  # ridge along nasal bridge
  g.tube([(-.631,s*.368,.586),(-.285,s*.382,.669),(.048,s*.34,.688),(.419,s*.297,.511),(.689,s*.219,.31),(1.076,s*.176,.264),(1.387,s*.131,.313)],[.14,.121,.119,.1,.076,.058,.017],sc,2,n=12,q=24)
 # forehead dorsal blades
 for i in range(13):
  x=1.55-i*.165;w,z,lo=H(x);L=i/12
  g.plate([x,0,z-.012],[-.14-.31*L,0,.057+.172*L],[.267,0,1],.123+.157*L,.056+.127*L,light if i%3==0 else mid,2,detail=int(i%2==0))
 for i in range(5):
  a=V(.143-.233*i,0,.633-.023*i)
  g.tube([a,a+V(-.163,0,.21),a+V(-.363,0,.445),a+V(-.66,0,.599+.07*i)]*1,[(.103,.118),(.126,.16),(.076,.086),(.003,.002)],light if i==0 else mid,2,n=11,q=12,shade=True)
 if big:
  # ecliptic jewel
  R=ry(-.46);c=V(.514,0,.594)
  g.ring(c,.153,.032,gilt,3,R@ry(pi/2),40)
  g.orb(c,[.113,.112,.117],gem,6,R,n=14,m=8)
  for s in (-1,1):
   g.tube([c+R@V(.015,0,-.274),c+R@V(.04,s*.183,.0),c+R@V(.022,0,.386)],[.009,.034,.005],gilt,3,n=8,q=7)
