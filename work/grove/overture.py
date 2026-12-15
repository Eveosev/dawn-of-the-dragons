from unfurl import *
from summit import vista
from council_play import stride
big_start=[
 (11.25,'世界之树下','风越过海加尔山。诺达希尔在群峰之间张开树冠。'),
 (20.625,'避难所','顺着枝叶俯冲，月形飞檐与营火渐渐清晰。'),
 (24.125,'庆典','旗帜随风摇晃，山下的人围在一起欢唱。'),
 (27.583,'余烬','低低掠过湖面，树根笼罩溪谷。'),
 (31.208,'新叶','烧焦的根上，一束嫩叶缓缓展开。')]
morning_start=[(164.,'次日','白日照亮营帐，冥想者坐在树下。伊瑟拉穿过营地。'),
 (168.,'停步','她抬头看见一团微光，放慢脚步。')]
def night(t):
 return .5+.5*sin(t*6.71)
def fest(j,t,x):
 w=x*.7+.3*smooth(0.,1.,x)
 r=lambda a,h:lerp(a,h,w)
 if j==0:
  eye=V([r(89.,27.),r(-207.,-162.),r(71.,28.)])
  q=V([r(-12.,.367),r(69.,57.61),r(63.,67.)])
  u,b=vista(t,eye,q,r(43.241,49.316),sun=(.412,.916,.391),power=4.547,expo=r(1.264,1.14),fog=.002314,roll=r(-.041,.016),blur=1.184,mood=.148)
  u[19,0]=.151+.849*smooth(11.23,12.93,t)
  return u,b
 if j==3:
  q=V([r(-12.,-3.),r(56.,53.),r(12.,36.)])
  u,b=vista(t,[r(18.,-9.),r(-89.,-59.),r(5.751,2.461)],q,r(39.,42.),sun=(.81,.379,.315),power=4.16,expo=1.103,fog=.002459,roll=r(-.013,.014),blur=1.73,mood=.176)
  return u,b
 if j==4:
  # Amber motes over the burned side of a root, a first focus pull to the growing shoot.
  q=tip+Z*r(-.134,.074)+X*r(-.109,.021)
  d=r(.964,.69)
  loc=q+rz(r(-.36,.271))@V([.0,-d,r(.173,.076)])
  focus=mix(tip+V([-.361,-.14,-.243]),tip+Z*.14+X*.069,smooth(31.713,34.074,t))
  u,b=vista(t,loc,q,31.67,sun=(.311,.624,.591),expo=1.106,power=3.71,mask=TREE|CAMP|NASCENT,blur=14.77,focus=focus,w=.69,mood=.041,roll=r(.04,-.044),fog=.0371)
  sprout(b,t)
  u[11]=[*(tip+V([.36,-.349,.391])),.891]
  u[12]=[*(tip+V([-.379,-.391,.291])),-.372]
  u[17]=[*(tip+V([-.267,.117,.089])),.0]
  u[20]=[.0,.692,1.,1.]
  u[14]=[*tip,1.];u[1,3]=784.
  return u,b
 if j==1:
  l=Origin+V([r(8.41,3.71),r(-15.91,-12.541),r(14.513,8.914)])
  p=Origin+V([r(-4.9,-3.216),r(8.31,4.141),r(3.763,2.347)])
  f=r(39.294,37.13)
 else:
  l=Origin+V([r(-2.812,-.374),r(-6.23,-4.87),r(4.33,3.053)])
  p=Origin+V([r(-.473,.018),r(2.652,2.27),r(2.343,1.686)])
  f=r(46.683,43.443)
 u,b=vista(t,l,p,f,sun=(.568,.841,.423),power=3.61,mask=CAMP|TREE|FIGURES,fog=.0172,expo=.879,roll=r(.01,-.026),blur=7.451,mood=.273,fx=1791)
 extras(b,t)
 u[11]=[*(Origin+V([.05,1.051,1.753])),10.843+1.368*night(t)]
 u[12]=[*(Origin+V([-.66,-2.34,2.914])),-4.716]
 u[17]=[*(Origin+V([0.,2.218,1.571])),1.358+.131*night(t)]
 u[13,2]=1.;u[20]=[.0,.84,.59,1.]
 return u,b
def dawn(j,t,x):
 w=x*.68+.32*smooth(0.,1.,x)
 r=lambda a,c:lerp(a,c,w)
 # Seven sets of footfalls, easing out as a spark catches her eye.
 walk=hold(t,163.318,164.316,167.462,168.971)
 ph=stride(t,[164.541,165.031,165.617,166.173,166.758,167.387,167.981,168.671])
 pos=point(-.072+.279*cos(.833*t+.194),3.512-.476*ph,.0)
 why=hold(t,166.861,168.874,170.236,171.431)
 turn=span(t,(164.,-.334),(165.526,-.221),(166.981,.311),(168.417,.147),(169.596,.26),(170.767,.231))
 gaze=span(t,(164.,.09),(165.217,.158),(166.776,-.234),(167.327,-.209),(168.19,.049),(168.933,-.043),(169.814,-.142),(170.796,-.08))
 b={}
 speak('Y',t,b,pos=pos,yaw=-.081,turn=turn,nod=gaze,twist=.052,look=(.333*turn,-.263*gaze+.022),walk=walk,stepangle=-pi*ph,brow=.081+.196*why,op=.727+.139*why,frown=.196-.102*why,smile=-.184+.11*why,bend=.047-.036*why,blink=blinkAt(t,165.548,167.237,168.492,170.12))
 extras(b,t,True)
 mask=TREE|CAMP|DREAM|1
 if j==0:
  q=Origin+V([.021,r(2.196,.96),r(1.692,1.391)])
  loc=Origin+V([r(1.362,-1.79),r(-7.76,-4.99),r(2.19,1.327)])
  u,_=vista(t,loc,q,r(38.715,34.256),sun=(.413,.632,.774),power=5.36,fog=.018,mask=mask,blur=7.369,expo=1.098,mood=.0,focus=pos+Z*1.216)
  u[11]=[*(pos+V([1.051,-1.675,2.713])),3.68]
  u[12]=[*(pos+V([-1.361,-1.13,1.873])),-1.671]
  u[19,0]=.379+.621*smooth(164.,164.687,t)
 else:
  eye=headPos(A['Y'],b,[0,-88,0])
  q=pos+V([r(.181,.137),-.073,r(1.552,1.616)])
  loc=q+rz(r(-.644,-.413))@V([.0,r(-2.462,-1.496),r(-.184,-.121)])
  u,_=vista(t,loc,q,31.621,sun=(.613,.634,.715),power=4.163,fog=.065,mask=mask,blur=13.86,expo=.97,mood=.0,focus=eye,w=1.43)
  u[11]=[*(eye+V([.123,-.633,.387])),.716]
  u[12]=[*(eye+V([-.597,.024,.241])),-.181]
  u[20]=[.0,.827,1.,1.]
  # The tiny floating light is about to settle over her hand.
  u[17]=[*(eye+V([r(.689,.369),-.21,r(.341,.183)+.047*cos(t*5.83)])),.68*smooth(169.276,169.751,t)]
 return u,b
def test():
 fr=[]
 for cuts,end,func in [(big_start,37.5,fest),(morning_start,170.792,dawn)]:
  for j,(a,nm,_) in enumerate(cuts):
   z=cuts[j+1][0] if j+1<len(cuts) else end
   for v in [.06,.348,.683,.944]:
    t=round(24*lerp(a,z,v))/24
    fr.append(func(j,t,v))
 reportframes('pine','port2',fr)
if __name__=='__main__':test()
