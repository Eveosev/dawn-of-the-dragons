from movement import *
from landscape import *
def wheel(g,p,R,r,tier=0,flare='ffb645',solid=True):
 # gilded celestial assembly
 args=(3,gild) if solid else (12,flare);k,c=args
 def v(a,d,z=0):return V(p)+R@V(d*cos(a)*r,d*sin(a)*r,z*r)
 g.ring(p,r,.011*r,c,k,R,n=128)
 g.ring(p,r*.882,.004*r,flare,12,R,n=121)
 for i in range(12):
  a=i*tau/12
  if not tier:
   g.ring(v(a,.963),.064*r,.0059*r,flare,12,R,n=23,m=6)
   rune(g,v(a,.963),R@rz(a-pi/2),r*.051,k,c,i)
   for s in (-1,1):
    path=[v(a,.847),v(a+s*.092,.985),v(a,1.068)]
    g.tube(path,r*.005,c,k,n=5)
   g.tube([v(a,.813),v(a+pi/3,.813)],.003*r,flare,12,n=5)
  for j in range(4 if tier else 10):
   u=a+pi/6*j/(4 if tier else 10)
   if not tier and (j<=1 or j>=9):continue
   g.box(v(u,.942),[r*.047 if j%5==0 else .021*r,r*.0048,r*.0048],c,k,R@rz(u))
 if tier==2:return
 for i in range(3):
  g.ring(p,r*(.605-.063*i),r*.0036,c,k,R,n=106,m=6,ab=(pi*i-.23,pi*i+4.28))
def clock(g):
 g.group('时沙 · 天球仪',128,'仪.')
 for i in range(5):
  g.bone('dial'+str(i));wheel(g,[0,0,0],I,3.2+i*.685,int(i>0),'e9a147' if i!=3 else '5aadc9',True)
 for i in range(12):
  g.bone('jewel'+str(i))
  g.tube([[0,0,-.66],[0,0,-.07],[0,0,.16],[0,0,.66]],[.001,.245,.17,.001],'ffbe62',14,n=6)
  g.ring([0,0,0],.409,.022,gild,3,rx(pi/2),n=40)
 g.group('逆流 · 复原术',1024,'法.')
 for i in range(3):
  g.bone('dial'+str(i));wheel(g,[0,0,0],I,1.,int(i>0),'ffc151' if i!=2 else '86cbff',False)
 g.group('乱流 · 回廊',512,'门.')
 for j in range(12):
  g.bone('gate'+str(j))
  wheel(g,[0,0,0],I,13.66+2.74*sin(j*2.68),2 if j%4 else 1,'eba552' if j<8 else 'ab78fb',j%2==0)
  g.ring([0,0,.61],13.759+2.74*sin(j*2.68),.061,'70bae2' if j<8 else 'e47aef',12,n=105)
  for i in range(21):
   a=i*tau/21;rad=18.+rand()*8.322
   g.box([cos(a)*rad,sin(a)*rad,rand()*11.],V(.29+.78*rand(),.26+1.95*rand(),.23+.74*rand()),'494559',0,rx(rand())@rz(a))
 for j in range(18):
  g.bone('arc'+str(j));a=j*tau/18
  u=np.linspace(-49,167,139)
  phase=u*(.017+.008*sin(j*.124))+a
  r=13+3*rand()+1.35*np.sin(u*.124+2*phase)
  points=np.stack([r*np.cos(phase),u,r*np.sin(phase)],1)
  g.tube(points,.023,'867afd' if j%3==1 else 'fead51',12,n=5)
def flock(g):
 g.group('十二名斥候',256,'群.')
 for i in range(12):
  name='scout%02d.'%i;g.bone(name+'root')
  c='a15a34' if i else 'd0a675'
  p=V([[-9.6,0,2.54],[-6.12,.5,2.351],[-2.1,0,2.399],[.57,0,2.42],[1.39,0,2.451],[2.411,0,2.16],[3.898,0,2.46],[4.838,0,2.737],[5.52,0,2.496]])
  g.tube(p,[.01,.229,.793,1.023,.831,.568,.431,.651,.416],c,1,n=10,q=22)
  g.orb([5.421,0,2.72],[1.135,.59,.491],c,2,n=12,m=8)
  for s in (-1,1):
   S=V(1,s,1)
   g.tube(V([[5,.389,2.847],[4.5,.611,3.384],[3.66,.78,3.718]])*S,[.266,.154,.006],gild,2,n=7)
   g.tube(V([[1,.71,2.617],[.589,.96,1.49],[-.464,1.2,1.015]])*S,[.439,.297,.091],c,2,n=7)
   g.tube(V([[-1.63,.7,2.485],[-1.43,.972,1.33],[-3.849,1.01,1.434]])*S,[.594,.296,.105],c,2,n=7)
   g.orb([5.617,s*.558,2.823],[.16,.065,.124],'ffbd6f',6,n=8,m=5)
  for j in range(14):
   x=4-j*.731;z=2.494+.747*exp(-x*x*.09)
   a=V(x,0,z)
   g.tube([a,a+V(-.62,0,.67-(.035*j))],[.215,.002],gild,2,n=5)
  for s in (-1,1):
   S=V(1,s,1)
   g.bone(name+('L' if s==1 else 'R'))
   g.tube(V([shoulder,elbow,wrist,tips[0]])*S,[.401,.262,.193,.011],c,2,n=7)
   q=[elbow,shoulder,[-1.76,.622,2.7],*tips[::-1]]
   for j in range(len(q)-1):
    a=V(q[j]);b=V(q[j+1]);arr=[]
    for u in np.linspace(0,1,5):
     F=lerp(a,b,u)
     arr.append([lerp(wrist,F,p*(1.-.112*sin(pi*u)))+Z*(p*(1-p)*.87) for p in np.linspace(0,1,6)])
    g.grid(V(arr)*S,'ac5623',5,False)
    g.tube([wrist*S,b*S],[.093,.008],c,2,n=5)
def vision(g):
 g.group('暮光审判 · 枯木与余烬',64,'末.')
 # obsidian valley
 for i in range(45):
  a=i*tau/45;dist=33.+47*rand()
  p=V(cos(a),sin(a),0)*dist
  h=8.+rand()**2.43*26
  if 1.13<a<1.85:h*=.28
  ridge(g,p-Z*7,12.+rand()*12,h,20,11,'34242e',15)
 for i in range(130):
  a=rand()*tau;dist=5.+rand()*37;sz=.224+rand()**3*3.
  p=V(dist*cos(a),dist*sin(a),-.348)
  rock(g,p,[sz*.83,sz*.74,sz],'241d26',15)
 g.box((0,0,-.236),(120,120,.177),'231c27',15)
 for j in range(27):
  a=tau*j/27
  u=np.linspace(.0,1.,41)
  y=V([.802*rand() for _ in u])+5.2*np.sin(11*u+1.47*j)*u
  q=np.stack([2+u*65,y,np.zeros_like(u)-.076],1)@rz(a).T
  g.tube(q,.115*V([.204+rand() for _ in u]),'ff4714',12,n=6)
 def trunk(start,d,w,level):
  n=9 if level>=3 else 6
  u=np.linspace(0,1,n)
  front=unit(d);lat=triad(d)[:,1]
  p=V([start+d*t+(sin(t*5.7)*.477+rand()-.22)*w*.409*lat+Z*t*t*w*.67 for t in u]);p[0]=start
  g.tube(p,w*(1.-u*.865),'211a23',15,n=11 if level>2 else 6)
  if level:
   for j in range(3 if level<=3 else 7):
    k=n-1 if j==0 else int(n*(.32+rand()*.607))
    a=rand()*tau
    D=unit(V(cos(a),sin(a),rand()*.88-.16)+front*.57)
    trunk(p[k],D*np.linalg.norm(d)*(.346+rand()*.29),w*(.285+rand()*.137),level-1)
 trunk(V(-5.,26.,-.838),V(1.3,0,15.4),2.7,4)
 for j in range(19):
  a=j*tau/19;rr=10.+rand()*31.373
  trunk(V(cos(a)*rr,sin(a)*rr,-.36),V(.321-rand(),.298-rand(),1.78+rand()**1.81*7.),.207+rand()*.61,2)
 for j in range(37):
  A=rx(pi/2)@rz(tau*j/37);h=rand()*2.4
  if j%4:
   O=V(2,20,1.638);w=12.812+rand()*1.86
   g.box(O+A@V(w,0,rand()),V(.717,.814,.42),'41332d',15,A@ry(h*.136))
 for j in range(82):
  g.bone('lev%02d'%j)
  rock(g,V(0,0,0),[.238+rand()**2,.236+rand()**2,.221+rand()**2],'342230',15)
def magicpose(t,b):
 for i in range(5):
  b['仪.dial'+str(i)]=mx([0,0,0],rx(pi/2)@rz(-t*.054+i*1.67)@rx(.453*sin(t*.446+i*1.87)+i*.177)@ry(i*.3-.56+sin(.299*t+i*.51)*.53)@rz(t*.244*(1 if i%2 else -1)))
 for i in range(12):
  a=t*.178+tau*i/12
  p=V(2.713*cos(a),.64*sin(a*2.),2.713*sin(a))
  s=1.-.964*smooth(12.+.484*i,14.28+.484*i,t)
  if i==11:s=1.
  b['仪.jewel'+str(i)]=mx(p,ry(-a+pi/2)@rz(t*.87),s)
 for i in range(12):
  a=i*2.51;x=3.*sin(i*1.67+t*.396)+cos(a)*(6.24+.67*sin(t*.486+i*.357))
  y=7.97*(t-154.)+12.6*sin(i*1.841+.45);z=sin(a)*6.46+1.896*cos(.69*t+i*2.67)
  P=V(x,y,z)-Z*1.331
  if 75<t<100:P=V(x,7.03*(t-82.)+5.4*sin(i*1.76),35.128+z)
  A=mx(P,rz(pi/2+.091*cos(i+t))@rx(.36*cos(a+t*.791))@ry(.072*cos(t*2.)),.414+i*.011)
  label='群.scout%02d.'%i
  b[label+'root']=A
  for s,side in [(1,'L'),(-1,'R')]:
   v=shoulder*V(1,s,1);R=rx(s*(.137+.729*sin(t*2.8+1.55*i)))
   b[label+side]=A@mx(v-R@v,R)
  b['门.gate'+str(i)]=mx([0,-31.+i*14,0],ry(.131*t+i)*1.@rx(pi/2+.21*sin(i+t*.24))@rz((.1+.024*i)*t*(-1)**i))
 for i in range(18):b['门.arc'+str(i)]=mx(rot=ry(.12*t+sin(i*.713+t*.393)*.311))
 for j in range(82):
  a=j*2.39991;d=11.812+12.14*sin(j*.277)**2
  b['末.lev%02d'%j]=mx([cos(a)*d,15.+d*sin(a),1.1+18.321*(j/82.)**1.37+sin(j*2.332+t*.619)],rx(t*.28+j)@ry(.41*t-j)@rz(a),.248+.741*sin(j)**4)
