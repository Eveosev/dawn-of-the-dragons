"""独立制作的龙族造型。全部顶点以龙族 1.0 原始骨骼为基准。"""
from craft import *
def hump(x):
 return np.clip(x,0.,1.)**2*(3.-2.*np.clip(x,0.,1.))
def mixc(x,y,r):
 return tone(x,1)+(tone(y,1)-tone(x,1))*np.asarray(r)[...,None]
def pathFrame(P,up=Z):
 d=unit(np.gradient(P,axis=0))
 w=np.zeros_like(d)
 w[0]=unit(np.cross(up if abs(d[0]@up)<.96 else X,d[0]))
 for i in range(1,len(d)):w[i]=unit(w[i-1]-d[i]*(d[i]@w[i-1]))
 return w,np.cross(d,w)
def keratin(g,p,r,colors,k=4,order=0,section=.92,twist=0.,q=0,n=0,tip=False,seed=0.,up=Z):
 """Long fluted growth, colour changes from cuticle to worn and chipped tip."""
 q=q or [19,43,113][order]
 n=n or [10,18,31][order]
 P=samples(p,q);rad=samples(r,q,'pchip')[:,None]
 w,b=pathFrame(P,up)
 t=np.linspace(0,1,q)[:,None];ph=np.arange(n)*2*pi/n
 v=ph[None,:]+t*twist
 ridge=np.maximum(.0,np.cos(3*ph+.69))**3
 runs=(.071+.052*(1-t))*ridge +.018*np.cos(9*ph+seed+t*1.2)+.02*np.cos(4*ph-.47*t)
 grain=t*[3.4,7.5,17.8][order]+seed+.086*np.sin(2*v)+.04*np.sin(3*ph+t*4.)
 groove=np.maximum(0.,np.sin(grain*2*pi))**2.75
 knob=np.cos(2*pi*(grain-.27))*.024+np.cos(4*pi*grain)*.018
 rad=rad*(.948+runs+knob*(1.2-.9*t)-.028*groove)
 Q=P[:,None,:]+(w[:,None,:]*(np.cos(v)*rad)[...,None]+b[:,None,:]*(np.sin(v)*rad*section)[...,None])
 band=(.831+.177*ridge+.076*np.cos(5*ph+seed)+.111*np.cos(grain*2*pi)-.161*groove+.132*t)
 if tip:band*=.99+.09*np.sin(21*v)
 if not isinstance(colors,(tuple,list)):colors=[colors,tone(colors,1.31)]
 a=np.linspace(0,1,len(colors))
 col=np.stack([np.interp((t+.019*np.cos(3*ph+1.)+.029*np.sin(5*v+seed)),a,y) for y in np.stack([tone(c,1) for c in colors]).T],2)
 g.grid(Q,col*band[...,None],k)
 # dark cut end rather than a hole at a snapped horn
 if tip:
  R=Q[-1];C=P[-1]
  d=unit(P[-1]-P[-2])
  cap=np.stack([R,(R-C)*.79+C+d*.014,(R-C)*.565+C-d*.016,(R-C)*.149+C-d*.028,np.broadcast_to(C-.04*d,R.shape)])
  off=np.array([.64,.932,.695,.268,.16])[:,None,None]
  g.grid(cap,tone('d9bb8b',1)*off*(.86+.17*np.sin(v[-1]*8))[None,:,None],4)
def facet(g,path,width,thick,normal,col,k=2,rows=9,bend=.0,face=.0,outline=.295):
 """Hand-placed tapered lamella. The bevel is continuous along the growth direction."""
 mid=samples(path,rows)
 t=np.linspace(0,1,rows)
 widths=samples(width,rows,'pchip') if np.ndim(width)>0 else width*PchipInterpolator([0,.235,.487,.83,1],[.09,.973,1.,.441,.008])(t)
 h=samples(thick,rows,'pchip') if np.ndim(thick)>0 else thick*PchipInterpolator([0,.2,.524,.813,1],[-.12,.697,1.,.626,.007])(t)
 n=V(normal);D=unit(np.gradient(mid,axis=0))
 if n.ndim==2:n=samples(n,rows)
 S=unit(np.cross(n,D));U=unit(np.cross(D,S))
 f=V([-1.,-.907,-.763,-.362,-.053,.009,.068,.442,.821,.934,1.])[None,:]
 crest=np.maximum(.0,1.-np.abs(f)**1.195)
 pattern=crest*.687+.202*np.maximum(.0,1.-abs(f)*5.2)+.092*np.cos(f*6.)
 pattern-=.328*hump((abs(f)-.752)/.248)
 Q=mid[:,None,:]+S[:,None,:]*(widths[:,None]*f)[...,None]+U[:,None,:]*(pattern*h[:,None])[...,None]
 Q-=U[:,None,:]*(abs(f)**1.7*widths[:,None]*bend)[...,None]
 Q-=D[:,None,:]*(abs(f)**1.5*widths[:,None]*face)[...,None]
 sh=(.748+.249*hump(t[:,None]*1.45)+.093*np.cos(f*5.02+1.)+.102*pattern)
 sh-=outline*hump((abs(f)-.743)/.249)
 sh+=.102*np.cos((t[:,None]+.087)*5.3+f*1.5)
 colors=tone(col,1)*sh[...,None]
 g.grid(Q,colors,k,False,flip=True)
 # close the underside of the pointed tip
 A=np.stack([Q[:,0],mid-U*widths[:,None]*(.13+bend),Q[:,-1]],axis=1)
 g.grid(A,tone(col,.441),k,False)
def cheek_scale(g,center,fore,up,n,w,h,col,ang=0.):
 # tile local tangent frame is supplied by the host surface
 q=V(center);F=V(fore);U=unit(up);N=unit(n)
 patch=V([[-.31,.2,-.303],[-.033,.95,-.102],[.468,.917,-.115],[.814,.525,-.16],[1.,.038,-.071]])
 t,y=np.meshgrid(np.arange(5),np.array([-1.,-.717,-.086,.526,1.]),indexing='ij')
 side=patch[t,1]*y;along=patch[t,0]-.19*abs(side)**1.21
 relief=(1.-np.abs(y)**1.175)*(1.-(patch[t,0]-.533)**2*1.348)
 Q=q+along[...,None]*F+side[...,None]*U*w+N*h*(relief+patch[t,2])[...,None]
 c=tone(col,1)*(.61+.201*relief+.228*(1.-np.abs(y)**2)+.067*np.sin(9*along+ang)+.151*along)[...,None]
 g.grid(Q,c,2,False,flip=np.dot(np.cross(U,F),N)<0)
def sinew(g,path,radius,col,k=1,side=1,n=15,q=26,facet=.69,crease=.21,seed=1):
 p=samples(path,q)
 r=samples(radius,q,'pchip')
 if r.ndim==1:r=np.column_stack([r,r*.81])
 w,b=pathFrame(p)
 t=np.linspace(0,1,q)[:,None];v=np.arange(n)[None,:]*2*pi/n
 def signed(x):return np.sign(x)*abs(x)**facet
 f=1.+.024*np.cos(9*v+seed+t*3.4)+.032*np.sin(4*v+3*t)+.013*np.sin(43*t+3*v+.94)
 Q=p[:,None,:]+w[:,None,:]*(signed(np.cos(v))*r[:,0:1]*f)[...,None]+b[:,None,:]*(signed(np.sin(v))*r[:,1:]*f)[...,None]
 c=tone(col,1)*(.895+.123*np.sin(v)+.062*np.cos(v*4.-.37+seed)+.025*np.cos(t*23+v)-crease*(t-.66)**2)[...,None]
 g.grid(Q,c,k)
def shell(g,controls,col,ex=.64,q=94,n=72,upper=True):
 h=PchipInterpolator(V(controls)[:,0],V(controls)[:,1:],axis=0)
 x=np.linspace(controls[0][0],controls[-1][0],q)
 w,hi,lo=h(x).T
 a=np.arange(n)[None,:]*2*pi/n
 def ss(v):return np.sign(v)*abs(v)**ex
 c=ss(np.cos(a));s=ss(np.sin(a))
 Y=w[:,None]*c*(1.-.114*np.maximum(0,s)**2)
 Zm=.5*((hi+lo)[:,None]+(hi-lo)[:,None]*s)
 Xp=np.broadcast_to(x[:,None],Zm.shape)
 if upper:
  # Under-cut orbits, bridge keel and paired maxillary hollows.
  hollow=np.exp(-((Xp-.392)/.372)**2-((Zm-.241)/.157)**2)
  Y*=1.-.171*hollow
  Y*=1.-.074*np.exp(-((Xp-1.197)/.451)**2-((Zm-.126)/.204)**2)
  Zm+=np.exp(-((Xp-.026)/.66)**2)*(.075*np.cos(a*6.2))*np.maximum(0,s)**2
  Zm-=.046*np.exp(-((Xp-1.114)/.555)**2)*np.exp(-(Y/.104)**2)
 else:hollow=0
 noise=np.cos(Xp*10.+.68*np.sin(6.*a))*.057+.021*np.cos(41*Xp+3*a)+.016*np.sin(23*a+Xp*6.1)
 shape=.99+noise*.16
 shade=.783+.11*s+noise+.058*np.cos(4*a)-.572*hollow
 if upper:shade-=.14*hump((Xp-1.64)/.52)
 P=np.stack([Xp,Y*shape,Zm],axis=-1)
 g.grid(P,tone(col,1)*np.maximum(.21,shade)[...,None],1)
 return h
def sculpt(g,id,pal,eyes):
 base,sc,mid,light,dark,bone,under,gilt,gem,web=pal[id]
 bull=id in 'ND';hen=id=='T';red=id=='R';ghost=id=='D';worn=id=='Z'
 facecol=tone(base,.88)
 rng=random.Random(877+ord(id if not ghost else 'N'))
 tn=lambda c,m=.198:tone(c,1.-m*rng.random())
 SX=lambda x,s=1:x*V(1,s,1)
 hoof=('3c2722','946d4d','e7c793','ead9b7') if not ghost else ('1b1726','4d4255','796984','a596ad')
 ivory=('42322c','905f44','ddc49e','fff0cd') if not ghost else ('130f21','493650','a799ac','cdcbcf')
 shellcol=('44352a','715139','ac8262','f0d39f') if not red else ('39252c','642133','a05d47','de9465')
 if ghost:shellcol=('1c202c','312434','544b63','7f7d98')
 if bull:horncol=('272028','635341','77634d','ba9062','e8d4a6') if not ghost else ('201d24','382841','40364b','6f6589','b8c9db')
 elif red:horncol=('25141e','361a28','6d2b37','ac654d','eeb37d')
 else:horncol=('352322','77513b','c79971','ebd9b2','e7e7cf')
 palecol=tone(under,.879)
 mouth='291516';lip=tone(dark,1.)
 g.bone('skull')
 upper=[(-1.169,.043,.141,-.028),(-1.038,.455,.412,-.26),(-.747,.643,.624,-.327),(-.391,.739,.705,-.29),(-.051,.796,.658,-.223),(.245,.775,.54,-.163),(.449,.732,.419,-.131),(.63,.681,.369,-.136),(.871,.584,.322,-.168),(1.224,.471,.244,-.217),(1.486,.441,.245,-.202),(1.706,.449,.217,-.159),(1.865,.454,.157,-.173),(2.058,.369,.085,-.191),(2.182,.214,-.024,-.251),(2.232,.006,-.114,-.272)]
 lower=[(-.953,.05,-.108,-.175),(-.744,.533,-.084,-.421),(-.437,.718,-.201,-.631),(-.176,.789,-.213,-.665),(.144,.712,-.211,-.58),(.473,.644,-.188,-.45),(.836,.526,-.211,-.407),(1.212,.424,-.261,-.454),(1.61,.386,-.218,-.496),(1.932,.337,-.223,-.512),(2.092,.214,-.239,-.458),(2.138,.038,-.268,-.387)]
 if hen or red:
  upper=[(x,w*(1.-.108*smooth(.47,1.62,x)),t,b) for x,w,t,b in upper]
  lower=[(x,w*(1.-.108*smooth(.47,1.62,x)),t,b) for x,w,t,b in lower]
 H=shell(g,upper,base,.606,111,68)
 g.orb((.714,0,-.143),(1.299,.411,.103),'22151a',0,n=30)
 # massive, backward-pointing zygomatic arch and the masseter
 for s in (-1,1):
  S=V(1,s,1)
  sinew(g,V([(-1.032,.28,.01),(-.67,.61,.042),(-.31,.719,.034),(.053,.754,.07),(.438,.715,.061),(.649,.613,.092)])*S,
        [[.08,.09],[.245,.291],[.252,.291],[.169,.182],[.104,.088],[.014,.011]],tn(base),q=24)
  xes=[-.524,-.266,-.025,.291,.478,.749,1.04,1.35,1.69,1.895,2.076,2.191,2.225]
  arc=[]
  for x in xes:
   w,top,z=H(x);arc.append([x,w*.916,z+.018])
  arc=V(arc)*S
  sinew(g,arc,[.01,.104,.089,.06,.081,.074,.064,.053,.061,.06,.046,.029,.003],base,q=64,facet=.55)
  sinew(g,arc+V(-.007,-s*.017,-.036),[.001,.041,.056,.055,.048,.041,.039,.043,.04,.032,.022,.015,.001],lip,0,n=11,q=55)
  # uneven ivory cutting teeth, inset rather than outside the jaw
  for i in range(18):
   x=.318+i*.1034+.014*rng.uniform(-1,1);w,top,z=H(x)
   rad=.034+rng.uniform(-.007,.009)+.014*(i in (1,2,6,11,14,16))
   L=rad*(2.21+rng.uniform(-.2,.41))+.068*(i in (2,6,14))+.036*(i in (3,12,16))
   if worn and i in (3,4,10):L*=.374
   a=V(x,w*(.863+.047*math.sin(.84*i+.024)),z+.044)*S
   lean=.36+rng.random()*.174
   tip=a+V(-L*lean,s*L*.117,-L)
   keratin(g,[a+V(.002,-s*.021,.029),a,a+V(.0,.031*s,-.32*L),a+V(-.11*L,.034*s,-.677*L),tip],[rad*.49,rad,rad*.89,rad*.595,.001],ivory,q=9,n=9,seed=i*.148)
  for i in range(9):
   x=.782+.142*i;w,top,z=H(x)
   A=V(x,w*.959,z+.096+rng.uniform(-.016,.024))*S
   cheek_scale(g,A,V(-.156,s*.05,.029),Z,V(.22,s,.04),.074,.046,tn(mid,.285),.3*i)
  # Short, folded skin at the commissure, skinned between maxilla and mandible
  # Each edge runs with its matching bone even in an open-mouth roar.
  corner=[]
  x=np.linspace(-.63,.535,19)
  w,ht,bot=H(x).T;q,cap,bottom=PchipInterpolator(V(lower)[:,0],V(lower)[:,1:],axis=0)(x).T
  w0=(.47-.061*np.sin(3.28*x))*(1.-.312*hump((x-.187)/.33))
  upper0=np.column_stack([x,w*s*w0,bot+.122])
  upper1=np.column_stack([x,w*s*(w0+.071),bot-.018])
  lower0=np.column_stack([x-.033,q*s*(w0+.065),cap+.039])
  lower1=np.column_stack([x-.043,q*s*w0,cap-.129])
  g.grid(np.stack([upper0,upper1,lower0,lower1]),tone('40171a',.847),0,False,
     bone=np.broadcast_to(np.array([g.bindex('skull')]*2+[g.bindex('jaw')]*2)[:,None],(4,len(x))))
  # a pair of front teeth and a rough point at the upper lip
  for j in range(2):
   x=2.14+.045*j;w,top,z=H(x);A=V(x,w*.878,z+.024)*S
   keratin(g,[A+Z*.054,A,A+V(-.012,s*.021,-.065),A+V(-.054,s*.026,-.144+.052*j)],[.015,.039,.032,.001],ivory,n=8,q=11)
 g.bone('jaw')
 J=shell(g,lower,under,.658,94,52,False)
 g.orb((.701,0,-.224),(1.308,.394,.093),mouth,0,n=32)
 g.orb((.808,0,-.201),(1.111,.3,.076),'622932',1,n=30,m=14)
 for s in (-1,1):
  S=V(1,s,1)
  line=[]
  for x in [-.756,-.422,-.087,.28,.591,.832,1.088,1.37,1.661,1.944,2.085,2.124]:
   w,z,bot=J(x)
   line.append([x,s*w*.946,z-.085])
  line=V(line)
  sinew(g,line,[.021,.136,.149,.128,.094,.08,.074,.078,.09,.093,.061,.015],sc,q=62)
  sinew(g,line+V(0,-s*.009,.065),[.008,.062,.067,.049,.042,.031,.029,.032,.032,.034,.026,.014],lip,0,q=44)
  for i in range(15):
   x=.416+i*.111;w,z,bot=J(x)
   length=.079+.043*rng.random()+(.094 if i in (0,3,11) else .047 if i in (1,5,9,13) else .0)
   ri=length*.158+.017
   a=V(x,s*(w-.033),z-.048)
   keratin(g,[a+V(.016,-s*.036,-.032),a,a+V(-.015,.055*s,.385*length),a+V(-.022,.082*s,.752*length),a+V(-length*.411,.066*s,length)],
            [ri*.531,ri,ri*.872,ri*.533,.001],ivory,q=11,n=10,seed=i*.65)
  for j in range(13):
   x=.076+j*.153;w,z,bot=J(x)
   A=V(x,s*(w+.057),z-.1053)
   D=V(-.282+j*.005,s*.074,-.068)
   facet(g,[A-.18*D,A+.27*D,A+.785*D,A+D],.121-.0034*j,.058,V(0,s,.03),tn(base),rows=7,bend=.183)
  # Lower gingiva and fine grooves parallel to the mandibular edge
  rim=line+V(.046,s*.029,.046)
  sinew(g,rim,[.006,.066,.081,.091,.073,.057,.046,.047,.051,.051,.029,.005],tone(base,.81),q=41,facet=.722)
  # overlapping malar fins cross the back edge of the jaw
  for j in range(4):
   a=V(.272-.169*j,.693+.016*j,-.304-.012*j)*S
   d=V(-.636-.064*j,.179,.061-.063*j)*S
   facet(g,[a-.249*d,a+.281*d+V(.0,.098*s,-.103),a+.7*d+V(.0,.148*s,-.106),a+d],.216,.141,V(.0,s,-.163),tn(mid if j==0 else sc),bend=.413,face=.414)
   if j<3:
    a=a+V(-.101,-.018*s,-.198)
    keratin(g,[a,a+V(-.131,.046*s,-.041),a+V(-.425,.13*s,-.13),a+V(-.826,.194*s,-.16-j*.162)],[.067,.148-.021*j,.112-.017*j,.002],shellcol,order=1,q=17,n=12)
  # short barbels under the dentary
  for j in range(5):
   a=V(.364+.174*j,.427-j*.037,-.42)*S
   if j==0:a[2]-=.128
   keratin(g,[a+Z*.098,a,a+V(-.061,s*.058,-.139),a+V(-.305,s*.105,-.317+.029*j)],[.044,.083,.072,.001],shellcol,q=14,n=9)
 if bull:
  # Broken, tapered hair locks with a forked downward silhouette
  beardcol=('392d28','796345','ae9d7f','dfcfa5') if not ghost else ('15101d','251e29','4a4250','898191')
  for k in range(135):
   f=rng.uniform(-1,1);deep=rng.random()
   a=V(1.852-.52*deep-.211*abs(f),f*(.307+.085*deep),-.384-.092*deep)
   length=(1.706-.61*deep-.522*abs(f))*(.75+.336*rng.random())
   shear=rng.uniform(.0,.341)+deep*.477
   sway=.034+f*.114
   sz=.012+.022*rng.random() if k>23 else .058+.033*rng.random()
   path=V([a,a+V(.048,sway*.34,-length*.16),a+V(-shear*.236,sway*.76,-length*.471),a+V(-shear*.846+.066*sin(f*6),sway*.62,-length*.814),a+V(-shear+.146*sin(4*f),sway*1.132,-length)])
   keratin(g,path,[sz*.621,sz*1.27,sz*.961,sz*.434,.001],[tn(c,.291) for c in beardcol],k=18,q=14,n=6,seed=k*.017,section=.822)
  for s in (-1,1):
   for j in range(26):
    a=V(.226+.802*rng.random(),(.664-.228*j/26.)*s,-.491+.113*rng.random())
    d=V(-.557-rng.random()*.296,s*.152,-.47-.483*rng.random())
    keratin(g,[a,a+.313*d-V(0,0,.091),a+.611*d+V(-.048,.07*s,-.07),a+d],[.051,.063,.04,.001],beardcol,18,n=6,q=11)
 else:
  for s in (-1,1):
   for j in range(3):
    a=V(1.838-.182*j,.118*s,-.431)
    keratin(g,[a+V(.041,.0,.065),a,a+V(-.087,.04*s,-.183),a+V(-.241,.049*s,-.279-.047*j)],[.024,.094,.052,.0001],shellcol,q=16)
 g.bone('skull')
 # angular front of the maxilla, raised nostril rim and the plate pattern
 for s in (-1,1):
  S=V(1,s,1)
  W=.927 if hen or red else 1.
  Q=V([(.488,.697,.056),(.657,.656,.042),(.873,.575,.061),(1.077,.521,.074),(1.403,.431,.084),(1.751,.413,.086),(2.021,.328,.036),(2.171,.188,-.042)])
  Q[2:,1]*=W
  facet(g,Q*S,[.014,.093,.11,.113,.103,.1,.065,.004],[.009,.049,.066,.064,.092,.069,.04,.001],V(.276,s,.581),tn(sc),rows=29,bend=.212)
  for i in range(9):
   x=.873+.143*i;w,top,z=H(x)
   q=V(x,s*w*.787,top-.058)
   if i in (6,7):continue
   cheek_scale(g,q,V(-.234,s*.051,.012),V(.055,-s*.484,.873),V(.143,s,.592),.097,.052,tn(sc,.258),.14*i)
   if i<6:cheek_scale(g,q+V(.044,-s*.089,.072),V(-.233,s*.044,.021),V(.052,-s*.852,.438),V(.212,s*.381,.94),.094,.049,tn(mid,.291))
  R=rz(s*.804)@ry(-.438)@rx(.398*s)
  A=V(1.927,.36*W,.039)*S
  t=np.arange(34)[None,:]*2*pi/34;f=np.linspace(0,1,11)[:,None]
  y=(.238-.134*f)*np.cos(t)*(1.-.236*np.sin(t))
  z=(.145-.095*f)*np.sin(t)
  x=.008+.055*np.sin(pi*f)+.016*np.sin(t)-.054*f**6
  x+=.021*np.sin(t*2.0-.331)*np.sin(f*pi)
  g.grid(np.stack([x,y,z],2)@R.T+A,mixc(tn(mid,.25),dark,hump((f-.392)/.54)+0.*x),1)
  g.orb(A+R@V(.009,0,0),(.026,.138,.069),'130f10',0,R,n=26,m=13)
  for j in range(4):
   ctr=V(1.325+j*.142,.155,.24-j*.017)*S
   facet(g,[ctr+X*.143,ctr+Z*.017,ctr+V(-.165,s*.068,.069)],.117,.041,V(0,s*.277,1),tn(mid),rows=7)
  # orbit is set back under the brow and the upper cheek cuts into the eye socket
  E,R=eyes(s);su='L' if s==1 else 'R'
  g.orb(E-R[:,0]*.067,[.122,.28,.142],tone(dark,.594),1,R,31,18)
  # A bevel of skin follows the rim of the socket, broken by soft concentric folds.
  u=np.linspace(0,2*pi,58,endpoint=False)[None,:];f=np.linspace(0,1,11)[:,None]
  x=.055-.012*f+.018*np.sin(pi*f)+.022*np.sin(3*u+f)*f
  y=(.112+.148*f)*np.cos(u)
  z=(.081+.076*f)*np.sin(u)*(.84+.167*abs(np.sin(u)))
  x+=.016*np.sin(4.3*pi*f+.451*np.sin(3*u))*(1.-f)
  g.grid(np.stack([x,y,z],axis=-1)@R.T+E,mixc(tone(dark,.72),tone(base,.733),np.broadcast_to(f,x.shape)),1)
  for j in range(8):
   u0=(j-3.5)*.285
   center=E+R@V(.043,.203*sin(u0),-.143*cos(u0))
   cheek_scale(g,center,R@V(.001,.074,.016+.043*sin(u0)),R[:,2],R[:,0],.047,.033,tn(base,.261))
  for r in range(3):
   q=V([(.682,.611,.163),(.548,.736,.128),(.391,.791,.111),(.17,.857,.191),(-.176,.875,.229),(-.415,.853,.303)])*S
   q+=V(-r*.046,s*(.007+.021*r),-.064*r)
   q[-1]+=V(-.174*r,s*.099*r,-.153*r)
   facet(g,q,[.008,.041,.053,.078,.062,.003],[.001,.046,.073,.077,.04,.001],V(.221,s,.224),tn(mid if r==0 else base),rows=17,bend=.239,face=.524)
  g.bone('eye'+su)
  g.orb(E,[.112]*3,gem,7,R,48,35,aux=True)
  for sign in (1,-1):
   g.bone(('up' if sign==1 else 'dn')+su)
   u,v=np.meshgrid(np.linspace(-pi/2,pi/2,42),np.linspace(.0,.61*pi,13))
   phi=v+.028*np.sin(u)**2+.015*np.sin(5*u)*v
   shape=np.stack([np.cos(phi)*np.cos(u),np.sin(u),sign*np.sin(phi)*np.cos(u)],2)
   lid=E+(.1182*shape)@R.T
   g.grid(lid,tone(base,.381+.078*sign),1,False,flip=sign<0)
   g.tube(lid[0],.0072+.0022*np.cos(u[0]),tone(dark,.466),0,n=7)
   g.tube(lid[2],.009,tn(sc,.481),1,n=8)
   for r in range(3):g.tube(lid[3+r*2],.0036,tn(dark,.471),0,n=6)
  g.bone('brow'+su)
  # gabled brow and raised outer orbital rim
  brow=V([[1.082,.361,.116],[.8,.539,.242],[.587,.685,.286],[.442,.771,.338],[.175,.839,.454],[-.157,.821,.584],[-.508,.751,.723],[-.924,.819,.978]])*S
  sinew(g,brow,[[.006,.011],[.106,.081],[.092,.058],[.079,.054],[.124,.122],[.147,.133],[.093,.092],[.002,.002]],sc,n=19,q=44,facet=.553)
  facet(g,brow+V(.02,-s*.048,.026),[.007,.117,.134,.125,.176,.212,.203,.004],[.015,.078,.096,.112,.132,.144,.124,.003],V(.332,s,.696),mid,rows=26,bend=.202,face=.414)
  for j in range(3):
   A=brow[2+j]+V(.002,-s*.041,.037)
   q=V([A,A+V(-.132,.019*s,.08),A+V(-.348-.029*j,-s*.021,.191),A+V(-.632-.047*j,s*.04,.354+.046*j)])
   facet(g,q,.103+.03*j,.109,V(.096,s*.72,.689),tn(sc if j==0 else base),rows=13,face=.266)
  g.bone('skull')
  for j in range(4):
   q=V([[.214,.748,.09],[-.113,.882,.139],[-.487,.931,.156],[-.866,1.003,.153],[-1.402,1.136,.312]])*S
   q+=V(-j*.135,.022*s*j,-.088*j)
   q[-1]+=V(-.172*j,.056*s*j,-.217*j)
   facet(g,q,[.012,.124,.186,.158,.004],[.003,.151,.157,.103,.012],V(-.002,s,.149),tn(sc if j in (0,2) else tone(base,.837)),rows=13,bend=.341,face=.231)
  # lifting rows of angular cheek scales
  for j in range(4):
   for k in range(4):
    x=.06-.17*k-.025*j
    a=V(x,.911+.046*k-.031*j,.221-.099*j+.036*k)*S
    cheek_scale(g,a,V(-.27,.088*s,.04-.017*j),Z,V(.13,s,.021),.112,.07,tn(mid if j==0 else sc,.29),j+.423*k)
  # upper and rear temporal horn cores
  a=V(-.202,s*.578,.426)
  if bull:  O=V([(0,0,0),(-.351,.211,.21),(-.873,.504,.559),(-1.434,.792,.946),(-2.02,.955,1.447),(-2.576,.883,2.145),(-2.814,.722,2.642)])
  elif hen: O=V([(0,0,0),(-.372,.238,.185),(-.811,.503,.443),(-1.37,.88,.708),(-1.973,1.183,1.104),(-2.453,1.132,1.519),(-2.769,.974,1.919)])
  elif red: O=V([(0,0,0),(-.256,.322,.162),(-.649,.695,.644),(-1.321,.962,1.273),(-2.085,1.078,1.863),(-2.963,.861,2.046),(-3.387,.514,2.327)])
  else: O=V([(0,0,0),(-.31,.186,.258),(-.711,.469,.552),(-1.171,.762,.872),(-1.617,.947,1.256),(-1.918,.971,1.723),(-2.171,.836,2.232)])
  P=a+O*S
  w=(1. if bull or red else .794)*V([.287,.382,.319,.24,.16,.086,.002])
  broken=worn and s==1
  if broken:
   P[4:]=P[3]+(P[4:]-P[3])*.064;w[4:]=[.178,.154,.162]
  keratin(g,P,w,horncol,order=2,twist=s*.913,tip=broken,section=1.16,seed=s*.31)
  # root scales turn into a ridge on the inside edge of the large horn
  for j in range(4):
   root=V(.643-.197*j,.553-.026*j,.29+.1*j)*S
   q=V([root,root+V(-.322,.022*s,.141),root+V(-.585,s*.083,.244),root+V(-.757,s*.128,.384)])
   facet(g,q,.216,.163,V(.379,s*.618,1.),tn(sc if j else mid),rows=14,bend=.393,face=.486)
  if bull or hen or red:
   h=CubicSpline(np.arange(7),P);wr=PchipInterpolator(np.arange(7),w)
   for number,i in enumerate(([.991,1.37,1.585] if bull else [1.267,1.446] if hen else [1.51,2.374,2.569,3.664])):
    normal=unit(h(i,1));ax=triad(normal)@ry(pi/2)
    th=.048 if number!=1 else .056
    rad=wr(i)
    # flattened elliptical setting, broken up by raised bead edges
    g.ring(h(i),(rad*1.142,rad*1.012),th,tone(gilt,.86),3,ax,n=47,m=8)
    for offs in (-1.,1.):
     g.ring(h(i)+normal*th*.75,(rad*1.15,rad*1.032),th*.236,light,3,ax,n=47,m=5)
  # long slimmer hornlets along the crown, contrasting fan in the red lineage
  for j in range(1 if not red else 2):
   a=V(.015-j*.246,s*(.294-j*.069),.569)
   f=(1.116 if red else .731 if bull else .537)*(1.-.249*j)
   p=V([a,a+V(-.147,s*.056,.238)*f,a+V(-.578,.137*s,.727)*f,a+V(-1.181,.141*s,1.16)*f,a+V(-1.779,.237*s,1.46)*f])
   keratin(g,p,V([.123,.159,.113,.069,.002])*(1.-.061*j),shellcol if not red else horncol,order=1,q=36,twist=.493)
  if red:
   points=V([[-1.352,1.306,1.056],[-1.842,1.486,.778],[-2.23,1.537,.32],[-2.067,1.501,-.134],[-1.683,1.302,-.524],[-1.239,1.16,-.677]])*S
   center=V(-.402,.765,.154)*S
   for j,tip in enumerate(points):
    pull=V(-.036,.042*s,.188-.062*j)
    keratin(g,[center,lerp(center,tip,.59)+pull,tip,tip+V(-.29,s*.082,.179-.074*j)],[.102,.08,.037,.001],horncol,q=26,n=10)
    if not j:continue
    arr=[];c=[]
    for f in np.linspace(0,1,13):
     edge=lerp(points[j-1],tip,f)
     u=np.linspace(0,1,18)[:,None]
     arr.append(center+(edge-center)*u*(1.-.215*sin(pi*f))+4.*(pull+V(0.,s*.063*sin(pi*f),.062*(1.-f)))*u*(1-u))
     c.append(mixc('842226','d09358',u[:,0])*(.563+.401*sin(pi*f)))
    g.grid(V(arr),V(c),5,False)
  else:
   # swept external ear with inner folded plane
   a=V(-.429,.756,.186)*S
   q=V([[0,0,0],[-.334,.228,.016],[-.729,.387,.083],[-1.22,.574,.344],[-1.559,.71,.641]])*S
   if hen:q*=1.13
   facet(g,a+q,[.027,.198,.213,.114,.002],[.015,.121,.092,.04,.003],V(.052,s,.034),sc,rows=22,face=.14)
   facet(g,a+q*.893+V(-.146,s*.112,.021),.133,.029,V(.024,s,.163),tone(dark,1.238),1,rows=19,bend=.137)
   if hen:
    anchor=a+q[2]+V(0,.071*s,-.156)
    g.ring(anchor,.168,.028,gilt,3,rz(-.34*s)@rx(pi/2),n=38,m=8)
    keratin(g,[anchor-Z*.131,anchor-Z*.243,anchor-Z*.477],[.012,.079,.002],['795120','598780','203f35'],3,n=7,q=8)
  if worn:
   for j in range(3):
    a=V(-.026-.156*j,.981+.018*j,.292-.074*j)*S
    g.tube([a+V(.078,.036*s,-.285),a+V(.026,.072*s,-.184),a+V(.007,.051*s,-.061),a+V(-.084,-.013*s,.119)],[.008,.021,.022,.003],'412419',0,n=7,q=12)
  if bull:
   for j in range(2):
    a=V(-.394-.114*j,s*.778,.161-.087*j)
    keratin(g,[a,a+V(-.446,.259*s,.03-.149*j),a+V(-.987,.496*s,.184-.442*j),a+V(-1.653,.697*s,.713-.934*j)],[.161,.196,.129,.001],horncol,order=1,section=.821)
 # Articulated shield scales along the nasal midline. A weathered horn rises from the end.
 for j in range(8):
  x=1.471-.242*j;w,top,bot=H(x)
  q=V([x+.156,0,top-.04])
  f=.082+.038*sin(.411*j)
  facet(g,[q,q+V(-.225,0,f),q+V(-.379,0,f*1.32),q+V(-.576,0,f*1.593)],[.025,.283+.011*j,.28,.001],.131+f*.346,Z,tn(mid if j in (2,5) else sc),rows=11,bend=.491,face=.379)
 a=V(1.671,0,.084)
 if red:
  keratin(g,[a,a+V(.0,0,.175),a+V(-.081,0,.333),a+V(-.399,0,.656)],[.097,.19,.118,.001],horncol,order=1)
 else:
  L=1.064 if bull else .717 if hen else .862
  d=V([[0,0,0],[.107,0,.218],[.208,0,.414],[.332,0,.68],[.384,0,.917],[.355,0,1.077]])
  keratin(g,a+d*V(.888*L,1.,L),[.144,.208,.189,.136,.067,.002],horncol,order=1,section=1.03,n=25,q=56,twist=-.083)
  for s in (-1,1):
   p=V([1.916,s*.164,.062])
   facet(g,[p,p+V(-.101,s*.068,.061),p+V(-.287,s*.091,.154),p+V(-.495,s*.069,.238)],.121,.083,V(.173,.688*s,.916),sc,rows=14)
 for j in range(3):
  a=V(-.133-.288*j,0,.578-.056*j*j)
  keratin(g,[a,a+V(-.112,.0,.212),a+V(-.484,.0,.543-.094*j),a+V(-.986,.0,.824-.14*j)],[.136,.173,.08,.002],shellcol,q=17,n=13)
