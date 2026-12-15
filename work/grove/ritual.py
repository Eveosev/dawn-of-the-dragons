from hall import *
from forest import mosaic
from presence import *
# Households of the arcane rings, all positions local to the centre of the projection.
anchor=V([.085,.031,1.458])
def glyph(g,p,w,m,c='769eff',seed=0):
 # Rune alphabet, built from strokes around a vertical stave
 strokes=[[(0,0),(.0,1.)]]
 n=seed%17
 if n%2:strokes+=[[(-.36,.079),(.0,.41),(.31,.31)]]
 if n%3:strokes+=[[(-.29,.697),(.0,.46),(.32,.81)]]
 if n%4==0:strokes+=[[(-.331,.631),(0,.956),(.327,.631),(0.,.426),(-.331,.631)]]
 if n%5>=3:strokes+=[[(-.253,.156),(.207,.277),(.32,.54)]]
 if n%4==1:strokes+=[[(-.263,.884),(.063,.716),(.163,.101)]]
 if n%2==0:strokes+=[[(-.22,.803),(-.1,.323),(.25,.169)]]
 def pt(x,y):return p+m@V([x*w,(y-.48)*w,0.])
 for v in strokes:g.tube([pt(x,y) for x,y in v],max(.00034,w*.036),c,61,n=4)
 if n%3==2:orb(g,pt(.274,.163),w*.068,'b5f2ff',61,n=6,m=4)
def runic(g,r,N,c,index):
 for k,r0 in enumerate([r*.814,r*.979,r]):
  g.ring(origin,r0,.0011 if k!=1 else .0019,c,61,n=144,m=5)
 for i in range(N):
  a=i*2*pi/N;d=circle(a)
  scale=r*(.114 if i%3 else .134)
  glyph(g,d*r*.901,scale,rz(a-pi/2),['a0e2ff','689aff','6ecbff'][i%3],i+index*11)
  if i%5==0:
   p=circle(a+pi/N)
   g.tube([p*r*.96,p*r*1.13],[.0016,.00069],'bbfcff',61,n=5)
   orb(g,p*r*1.15,.0035,'bfefff',61,n=7,m=4)
 if index==0:
  for i in range(8):
   a=i*2*pi/8
   d=circle(a);v=circle(a+pi/2)
   for s in [-1,1]:
    q=[r*(d*x+v*y*s) for x,y in [(.282,0),(.321,.096),(.515,.141),(.632,.116),(.802,.0),(.692,-.106),(.603,-.086),(.636,-.024)]]
    g.tube(q,.00141,'5e96ff',61,n=4,q=23)
def geometry():
 g=Skin()
 start(g,'奥术投影 / 两颗血滴',SPELL,'arc')
 rng=random_(404)
 for i in range(2):
  g.joint('drop%d'%i,origin,'root',.071)
  q=sphgrid(54,43).copy();x,y,z=np.moveaxis(q,-1,0)
  f=.96+.042*np.cos(7*x+2*y)+.041*np.sin(4.*x-2*z+6*y)+.038*np.sin(9*z+9*x)
  width=1.-.288*z-.276*z*z*z
  p=q*f[:,:,None]*V([.047,.046,.066]);p[:,:,:2]*=width[:,:,None]
  p[:,:,0]+=.007*z*z
  c=paint(rgb('43101e'),rgb('8b211e'),step(-.37,.9,z))
  g.grid(p,c,60)
  for j in range(18):
   a=j*2.4;d=circle(a);v=circle(a+.5*pi)
   k=j%4
   p=d*(.051 if k<2 else .041)+Z*rng.uniform(-.041,.034)
   orb(g,p,rng.uniform(.003,.008),'731018',60,n=9,m=7)
 for i in range(42):
  g.joint('shard%02d'%i,origin,'root',.016)
  R=rz(i*2.318)@ry(.173*i)
  mosaic(g,origin,rng.uniform(.007,.022)*V([.891,.718,1.238]),rng.choice(['8b1b09','612124','bd340f']),60,i,R,10,6)
 start(g,'奥术投影 / 注能轮与试验符文',SPELL,'arc',1)
 for i,r in enumerate([.518,.379,.306,.227]):
  g.joint('disc%d'%i,origin,'root',.13)
  runic(g,r,[36,22,18,15][i],'508dff' if i%2==0 else '61acfc',i)
 for j in range(8):
  g.joint('sigil%d'%j,origin,'root',.079)
  for r in [.085,.091]:g.ring(origin,r,.00168,'89e6ff',61,n=49,m=5)
  glyph(g,origin,.126,I,'b8ebff',8+j)
  for i in range(4):
   a=i*pi/2
   g.tube([circle(a)*.072,circle(a)*.109],[.0027,.00031],'97c3ff',61,n=4)
 for j in range(9):
  g.joint('lightning%d'%j,origin,'root',.068)
  p=V([[.056,0,0],[.094,.041,.037],[.144,-.016,-.013],[.14,.026,-.041],[.206,.019,-.063],[.226,.046,-.069],[.281,.031,-.036],[.304,.042,-.021],[.355,.011,0]])
  p*=V([1,.83+.62*cos(j*2.183),.166+.831*sin(j*.84)])
  g.tube(p,np.linspace(.0028,.00044,len(p)),'d8eaff',61,n=5)
  g.tube([p[3],p[3]+V([.02,-.04,.0]),p[3]+V([.04,-.04,.01]),p[3]+V([.06,-.087,.02])],[.001,.0015,.0013,.00031],'76acff',61,n=4)
 # Spiral of loose thoughts. Some sheets are bent while others begin to tumble.
 start(g,'伊瑟拉的幻觉 / 纷乱书页',LEAVES,'pages',1)
 for i in range(46):
  g.joint('leaf%02d'%i,origin,'root',.098)
  pageShape(g,origin,(rng.uniform(.172,.291),rng.uniform(.201,.386)),rng.uniform(-.041,.18),rng.choice(['ecdaba','d2d9b7','f8e8b7','94c9da','dbcfae']),62,13)
 finalize(g,'ritual')
def levitate(t):
 return anchor+V([.048*cos(2.251*t),.023*sin(.917*t),.028*sin(2.936*t)])
def burst(t):return hold(t,130.4,130.866,131.263,131.994)
def magic(t):
 return (hold(t,110.396,114.13,129.981,130.958)+.093*hold(t,109.377,110.443,111.042,111.64)+.24*hold(t,131.26,132.115,134.996,138.776))
def stateMagic(b,t,ghost=False):
 loc=levitate(t);u=t-108.
 def put(n,p,R=I,s=1.):b['arc.'+n]=mx(p,R,max(.00027,s))
 if not 106.42<=t<140.916 and not ghost:return
 rage=hold(t,114.274,123.875,130.74,132.348)
 energy=magic(t);peak=burst(t)
 engage=smooth(107.4,110.764,t)
 calm=1.-smooth(136.873,139.737,t)
 dist=.119-.056*energy+.038*rage*sin(7.09*u)+.026*rage
 for i in range(2):
  s=1-2*i
  k=smooth(107.838+.927*i,108.578+.961*i,t)*calm
  travel=smooth(107.941+.935*i,109.446+.842*i,t)
  pt=mix(V([.337,.641,1.117]),loc,travel)
  ph=u*(.473+.319*rage)-.697+pi*i
  pt+=V([cos(ph)*dist,sin(ph)*dist*.831,.036*sin(1.321*u+pi*i)+s*.043+rage*.069*sin(u*7.116+i*2.92)])
  s1=1.09+.112*sin(2.311*u+pi*i)+rage*.154*sin(17.47*u+i*1.125)
  put('drop%d'%i,pt,rz(u*3.213+i)@ry(.336*sin(1.78*u)+rage*1.372*sin(6.725*u)),s1*k*(1.-.999*peak))
 for i in range(42):
  t0=u+i*.271;a=i*2.399963+u*.31
  d=circle(a)*sin(i*3.16+.61)+Z*cos(i*3.16+.61)
  r=.062+.15*(.562+.574*sin(i*4.66))*rage+peak*(.412+.197*cos(i*.361))
  val=(.368*rage*(.51+.42*sin(u*7.46+i))+1.31*peak)*(.815+.211*sin(4.76*i))
  put('shard%02d'%i,loc+d*r,rz(t0*4.)@ry(t0*2.61),val)
 for i in range(4):
  k=hold(t,110.58+i*.642,112.316+i*.641,130.53,131.137)+.41*hold(t,131.754,132.619,134.482,138.483)
  if i==0:r=rx(.14*cos(.742*u)+.22)@rz(.417*u)
  else:r=rz(u*(.34+i*.061)+i*1.174)@rx(.621+i*.511+.031*u)@rz(u*(i*.312-1.116))
  p=loc-Z*(.285 if i==0 else .0)
  put('disc%d'%i,p,r,k*(1.+rage*.164))
 for i in range(8):
  a=u*.293+i*pi*.25
  h=smooth(110.27+.239*i,111.44+.244*i,t)*(1.-smooth(129.778,130.731,t))
  p=loc+circle(a)*(.51+.024*sin(4.41*u+i))+.148*sin(a*3.+u*.357)-.082*Z
  put('sigil%d'%i,p,rz(.469*sin(a))@rx(pi*.5+.203*sin(a+u*.17)),h*.733)
 for j in range(9):
  a=j*2.4+u*(2.23+.744*j)
  r=rz(a)@ry(1.28*cos(j+.811*u))
  sc=(.268+rage*.78)*energy*(.66+.39*sin(u*46.29+j*21.711))*(1.-peak)*smooth(112.338,116.26,t)
  put('lightning%d'%j,loc,r,sc)
def archive(b,t,pos,more=0.):
 u=t-84.
 for i in range(46):
  v=(.159*u+.453*i+.121*sin(i*2.37))%1.
  ph=i*2.399963+u*(1.37+.32*sin(i*1.673))+.281*sin(u*2.41+i)
  R=.562+.867*(.5+.5*sin(i*3.41))
  h=1.-abs(v*2.-1.)
  spread=hold(t,84.179,87.63,92.314,95.817)
  p=pos+V([R*cos(ph),.716*R*sin(ph),2.431*(v-.51)])+V([.39*sin(3.13*u+i),.28*cos(2.3*u-i),.286*cos(4.361*u+1.7*i)])*.284
  sc=(.454+.657*cos(i*2.951)**2)*smooth(.007,.297,h)*(.87+.21*sin(1.47*i))
  b['pages.leaf%02d'%i]=mx(p,rz(ph+.663)@ry(.764*cos(ph+u))@rx(1.21*u+.871*i),max(.00017,sc*spread*.932))
if __name__=='__main__':
 geometry()
 collect('assembly',['wardrobe','hall','ritual'])
