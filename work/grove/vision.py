from depths import *
from ritual import stateMagic,levitate
from presence import *
veil_start=[
 (277.75,'同行','一线金光沿着巨根穿过黑暗，分支渐次亮起。'),
 (282.375,'回声','卡雷的声音传来。试验中的奥术轮在虚空里转动。'),
 (284.958,'旧日的声音','蓝色的光辉散开。五重拱门下的金色圆环悬在半空。'),
 (286.833,'睁眼','伊瑟拉猛然睁开眼睛，试图看清眼前陌生的亮光。'),
 (288.583,'龙王之厅','她俯视下方古老的大厅。镜头掠过她肩侧，石刻与厅堂逐渐显出全貌。'),
 (295.,'大地的声音','灯光照亮石台，在圆环上聚拢。下集预告。')]
def veil(j,t,x):
 w=x*.711+.289*smooth(.0,1.,x)
 r=lambda p,q:lerp(p,q,w)
 b={}
 def shot(eye,q,fov=34,focus=None,tilt=.0,mask=BOWER,span0=None,power=2.,expo=.767,blur=4.,fog=.054,part=1592):
  d=np.linalg.norm(V(eye)-q)
  u=camera(V(eye),V(q),fov,focus,tilt,sun=(.316,.834,.838),power=power,sc=q,extent=span0 or d*.961,exposure=expo,blur=blur,mask=mask,t=t,fog=fog,mode=9)
  u[1,3]=part;u[13]=[.0,.49,.0,.0];u[14]=[*q,.0];u[20]=[.0,.41,1.,1.]
  return u
 if j==0:
  y=r(-1.18,16.14)+.429*sin(x*2.*pi)
  eye=path(y)+V([.182*sin(y*.81+.21),.0,r(1.076,1.408)+.058*sin(x*2.*pi)])
  lead=y+1.36+.491*sin(x*3.)
  glow=root(lead)+Z*.341
  q=path(y+2.273)+Z*.298
  q=mix(q,glow,.298)
  u=shot(eye,q,r(47.,53.),glow,.126*sin(.661*y)+.114*x,ROOTS,span0=4.,power=.939,expo=r(.749,1.004),blur=10.287,fog=.194,part=3261)
  u[13]=[.0,.69,.0,1.]
  u[14]=[*glow,.0]
  u[11]=[*(glow+Z*.481),1.264]
  u[12]=[*(path(y+4.394)+Z*.754),-5.78]
  u[19]=[.726+.274*smooth(277.72,278.531,t),.448*smooth(282.083,282.44,t),.0,.0]
  return u,b
 if j==1:
  time=116.811+3.511*w;stateMagic(b,time,True)
  c=levitate(time)
  eye=c+rz(r(-.647,.415))@V([0.,r(-1.744,-.558),r(.743,.106)])
  u=shot(eye,c,37.241,c,tilt=r(-.206,.273),mask=SPELL,span0=1.78,power=2.014,expo=.916-.267*w,blur=11.483,fog=.141,part=1237)
  u[13]=[.816+.142*sin(w*4.4),.68,.42,.513]
  u[14]=[*c,1.]
  u[11]=[*(c+Z*.172),.531]
  u[12]=[*(c+X*.34+Y*.262),-1.128]
  u[19]=[1.,.371*(1.-smooth(.0,.173,x))+.724*smooth(.894,1.,x),.0,.0]
  return u,b
 c=V([.0,.0,3.072+.145*cos(t*1.711)])
 phi=.211*sin(t*1.06)+.12
 b['crown.sun']=mx(c,rz(phi)@ry(t*.366)@rx(.203*cos(t*.618)))
 if j==2:
  eye=rz(r(-.23,.173))@V([0.,r(-2.56,-5.43),r(.07,1.219)])+c
  u=shot(eye,c,34.51,c,tilt=r(-.136,.026),span0=14.,power=.737,expo=.881,blur=8.704,fog=.047,part=5731)
  u[13,1]=.382+.516*sin(x*pi)
  u[11]=[*(c+V([.117,-.049,-.321])),10.373]
  u[12]=[4.,7.,7.,-81.]
  u[19,1]=.62*(1.-smooth(.0,.201,x))
  u[14]=[*c,1.]
  return u,b
 if j in [3,4]:
  moveDreamer(b,t)
  # The seated figure is weightless in the vision. Her forward axis now points towards the ring.
  loc=V([-.636,0.,0.])
  swivel=pi-1.846+.043*cos(t*.718)+.165*smooth(287.254,288.898,t)
  dest=V([-1.697,-5.713,6.716+.145*sin(1.316*t)])
  warp=mx(dest,rx(-.177-.176*smooth(287.212,288.742,t))@rz(swivel)@rx(.094+.036*sin(t*1.47)))@mx(-loc)
  for nm,m in b.items():
   if nm.startswith('Y.'):b[nm]=warp@m
  fc=headPos(A['Y'],b,[0,-84,0])
  if j==3:
   r0=r(-.119,.072);d=r(.281,.677)
   eye=fc+rz(r0)@V([.0,d,r(-.012,-.081)])
   u=shot(eye,fc+V([-.002,.0,r(-.006,-.021)]),r(23.93,28.414),fc,tilt=r(-.044,.003),mask=BOWER|1,span0=.64,power=.535,expo=.711,blur=11.441,fog=.091,part=749)
   u[13,3]=.621
   u[11]=[*(fc+V([-.197,.463,-.246])),.483+.113*cos(t*3.71)]
   u[12]=[*(fc+V([-.417,-.037,.319])),-.438]
   u[20]=[.0,.496,1.,-1.]
  else:
   eye=dest+rz(r(-.167,.092))@V([r(1.074,2.548),r(-1.638,-8.191),r(1.817,4.158)])
   q=mix(dest+Z*1.039+X*.478,c,r(.285,.816))
   u=shot(eye,q,r(46.731,48.52),mix(fc,c,smooth(.125,.67,x)),tilt=r(.053,-.039),mask=BOWER|1,span0=22.,power=1.776,expo=r(.907,1.28),blur=4.217,fog=.028,part=5793)
   u[11]=[*(c+Z*.189),126.41]
   u[12]=[*(dest+V([.319,-.86,1.83])),-.841]
   u[14]=[*(Z*4.81),.0]
  return u,b
 eye=rz(r(-.261,.122))@V([0.,r(-4.597,-2.256),r(2.071,.589)])+c
 u=shot(eye,c,40.71,c,tilt=r(.04,-.083),span0=14.,power=1.21,expo=.967,blur=8.561,fog=.053,part=4113)
 u[13,1]=.7-.513*smooth(.63,.99,x)
 u[11]=[*(c+V([.117,-.049,-.321])),23.373]
 u[12]=[4.,7.,7.,-109.]
 u[19,0]=(1.-smooth(298.038,299.928,t))
 return u,b
def tests():
 fr=[]
 for j,(a,title,note) in enumerate(veil_start):
  z=veil_start[j+1][0] if j+1<len(veil_start) else 300
  for x in [.041,.23,.47,.724,.943]:
   t=round(24*lerp(a,z,x))/24
   fr.append(veil(j,t,x))
 reportframes('veil','below',fr)
if __name__=='__main__':tests()
