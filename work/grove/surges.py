from presence import *
from ornament import *
from forest import mosaic
def bubble(g,p,d):
 g.orb(p,[d,d*.939,d*.89],'d9edfa',72,n=10,m=7,aux=True)
def sea():
 g=Skin();start(g,'海渊 / 远礁与沉沙',ABYSS,'sea')
 rng=random_(1829);u=rng.uniform
 for j in range(61):
  a=2*pi*j/61;d=u(6.55,17.379)
  R=rz(a)@ry(u(-.198,.179))
  loc=circle(a)*d+Z*u(-9.,-3.43)
  size=V([u(1.19,2.93),u(.47,2.95),u(3.,8.5)])
  mosaic(g,loc,size,'354b4f',52,j,R,n=21,m=12)
  for i in range(4):
   p=loc+R@(V([-.85+(rng.random()-.5)*.44,u(-.63,.62),u(.17,.84)])*size)
   a2=a+u(-.894,.713);h=u(1.26,3.2);t=np.linspace(0,1,14)
   path=p+Z*(h*t)[:,None]+circle(a2)*(.161*h*(np.sin(t*4.+a2)-sin(a2)))[:,None]
   g.tube(path,np.linspace(.068,.008,len(t)),'275645',55,n=6)
   for s in (-1,1):
    leaflets(g,path,circle(a2+.5*pi)*s*.317+rng.normal(size=(len(path),3))*.17+Z*.337,u(.047,.138,len(t)),'348564')
 start(g,'海渊 / 逆行的气泡',ABYSS,'bubbles',1)
 for j in range(22):
  p=V([u(-3.62,3.62),u(-3.661,4.21),u(-6.1,3.88)])
  if j<5:p=V([u(-.91,.831),u(-.682,.635),u(-1.,2.73)])
  g.joint('flow%02d'%j,p,'root',.089)
  for i in range(47):
   q=p+rng.normal(size=3)*V([.181,.228,.94])
   bubble(g,q,u(.002,.023))
 finalize(g,'deeps')
def underwater(j,t,w):
 h=t-207.125;v=h/7.958
 pos=V([-.051+.11*sin(1.116*h),.063*cos(h*.834),.92-h*.918])
 arm=Vpose([.316,-.416,2.055],[-.241,-.651,.858],[-.967,.216,-.086],.116,.719)
 op=Vpose([.451,-.349,1.769],[.139,-.031,.88],[-.931,-.266,-.027],.049,.855)
 lp=blendpose(arm,op,smooth(.116,5.13,h))
 lp=blendpose(lp,Vpose([.318,-.423,2.032],[-.242,-.716,.727],[-.767,-.719,-.124],.59,.045),smooth(4.5,7.83,h))
 rp=Vpose([-.516,-.246,1.434],[-.351,-.616,-.498],[.746,-.176,-.229],.169,.686)
 b=basePose('S',t=t,pos=pos,yaw=.433-.243*h,turn=.216+.041*sin(.874*h),nod=-.691+.086*sin(1.47*h),twist=.16*sin(.62*h),roll=.113,bend=-.171,breath=.517,look=(.131,.174),blink=blinkAt(t,207.617,212.038,scale=1.861),brow=.366,frown=.221,smile=-.067,jaw=.32,gesture={'L':lp,'R':rp})
 # Currents take the garment and the braid in the same direction.
 for nm,z,lift in [('tail',1.558,-.149),('lock',1.785,.123),('hem0',.94,-.046),('hem1',.686,-.111),('hem2',.341,-.173)]:
  b['S.'+nm]=b['S.'+nm]@about(Z*z,rx(lift+.067*sin(1.34*h+z*2.37))@ry(.041*cos(.821*h+z)),off=Z*.069)
 for l in range(22):
  b['bubbles.flow%02d'%l]=mx([.236*sin(h*.89+l),.263*cos(h*.68+l*1.46),h*(.254+.163*cos(l*.65))-2.165*(l<5)])
 if j==12:
  # As the surface recedes he becomes small and almost black against it.
  ang=lerp(.78,.158,w)
  R=rz(ang)
  q=pos+Z*(1.52-.224*w)-X*.112
  loc=q+R@V([-.372,-1.94-w*1.16,-1.54-4.46*w])
  roll=lerp(.057,-.287,w);fov=lerp(41.2,48.7,w)
  foc=headPos(A['S'],b)
 else:
  # Slide past the raised palm, looking toward the sun through the water.
  p=palm(b,'S');rh=unit(p-headPos(A['S'],b))
  q=p+V([-.016,-.022,.063])
  eye=headPos(A['S'],b,[0,-99,12.])
  loc=q+rz(lerp(-.243,-1.253,w))@V([-.142,-.431-.406*w,-.271-.559*w])
  roll=lerp(-.153,.151,w);fov=lerp(42.3,52.,w);foc=p
 u=camera(loc,q,fov,focus=foc,roll=roll,mode=11,mask=16|HOOD|ABYSS,t=t,sc=q,extent=2.42 if j==12 else .946,power=1.33,sun=(.093,.142,.976),fog=.091,exposure=1.026,blur=7.01)
 u[1,3]=3474;u[12]=[*(q+V([.736,.257,1.14])),-1.078];u[20]=[16.,.16,3.,-1.]
 u[13,1]=v
 return u,b
if __name__=='__main__':
 sea();collect('seaTest',['wardrobe','deeps'])
 fr=[]
 for j,a,z in [(12,207.125,211.458),(13,211.458,215.083)]:
  for w in np.linspace(0.,.999,8):fr.append(underwater(j,lerp(a,z,w),w))
 reportframes('submerge','seaTest',fr)
