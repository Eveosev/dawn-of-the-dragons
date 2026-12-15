from people import *
from costume import brooch
def fronds(g,a,ctr,s):
 # layered pressed leaves curve from the collar over the shoulder
 for j in range(3):
  for i in range(10):
   theta=(i/9-.5)*4.83+.108*j
   d=V(s*cos(theta),sin(theta),0)
   side=V(-s*sin(theta),cos(theta),0)
   r=V([.006,.028,.059,.081,.102,.118])+j*.006
   z=V([.065,.076,.073,.058,.022,-.044])+j*.005
   pos=ctr+r[:,None]*d+z[:,None]*Z+(np.arange(6)*.00146)[:,None]*side
   if j==1:pos=ctr+.91*(pos-ctr)+.026*Z
   if j==2:pos=ctr+.824*(pos-ctr)+.036*Z
   u=np.array([-.998,-.753,0,.753,.998])[None,:,None]
   w=V([.01,.013,.023,.024,.019,.0015])[:,None,None]
   H=V([.0,.007,.008,.009,.007,.0])[:,None,None]
   Q=pos[:,None,:]+side*u*w+(Z+d)*(.34+.62*(1.-abs(u)))*H
   col=['28574d','31685e','50846d'][j];g.grid(Q,col,29,loop=False,flip=(s>0))
   g.tube(Q[:,2],V([.001,.0016,.0017,.0015,.0014,.00045]),a.gold if j%2==0 else a.stone,3,n=5)
   g.tube(Q[:,-1],.0011,a.gold if i%2 else 'acc798',3,n=5)
def couture(g,a):
 from drape import lathe,weave,lineTrim
 g.bone('chest')
 k=a.k;T=a.shoulder[2];w=a.sw;D=a.depth;h=a.H;u=a.scale
 if k=='Y':
  # braided, botanical crossing strands over an open neck
  for s,sd in sidePairs():
   P=V([[s*.043,.06,.018],[s*.073,-.058,.035],[s*.069,-.083,.019],[s*.037,-.104,-.014],[0,-.135,-.054]])*u+Z*T
   Q=samples(P,40)
   for j in [-1,1]:
    Q1=Q+np.sin(np.linspace(0,pi*5.,40))[:,None]*.0034*j*Z+np.cos(np.linspace(0,pi*5.,40))[:,None]*.003*j*Y
    g.tube(Q1,.002126,a.gold,3,n=6)
   curve=V([[s*.16,-.066,.031],[s*.158,-.104,-.023],[s*.127,-.129,-.075],[s*.093,-.151,-.13],[s*.055,-.174,-.169],[0,-.176,-.193]])*u+Z*T
   Q=samples(curve,26)
   g.tube(Q,.00348,'5a8c6a',24,n=8)
   for j in range(1,24,2):
    d=unit(Q[j+1]-Q[j-1]);n=unit(V([s*.32,-1,.146]))
    rad=cross=np.cross(n,d)
    for b in [-1,1]:
     end=Q[j]+.031*d+rad*.026*b+.004*n
     g.plate(Q[j],end-Q[j],n,.011,.006,'a1be82' if j%4==1 else '668752',29)
     g.tube([Q[j]+.004*n,end],[.00188,.00041],a.gold,3,n=5)
  brooch(g,[0,-.139*u,T-.057*u],-Y,Z,.019,.032,a.gold,'399e89')
  brooch(g,[0,-.179*u,T-.195*u],-Y,Z,.0136,.026,a.gold,'5ad38e')
  for j in range(5):g.orb([.0,-.171*u,T-(.23+j*.01)*u],V(.0035,.0035,.0042),a.gold,3,n=8,m=5)
 if k=='N':
  # weighted diagonal mantle, an old timekeeper's pectoral
  Q=V([[.138,.097,.014],[.148,.039,.047],[.161,-.061,.056],[.141,-.127,-.031],[.093,-.161,-.129],[-.039,-.174,-.227],[-.12,-.123,-.314],[-.159,-.043,-.382],[-.126,.081,-.422]])*u+Z*T
  rad=V([.036,.058,.066,.071,.070,.064,.054,.047,.021])
  band=weave(g,Q,np.stack([rad,rad*.446],1),'5d3628',25,n=38,q=40,folds=.0034,spin=.15,up=Y)
  for j in [4,6,13,16,25,28,31]:lineTrim(g,band[:,j],a.gold,.00215)
  O=V([.051,-.217,-.169])*u+Z*T
  for j in range(4):
   g.ring(O,.046-.0067*j,.00182 if j%2 else .0032,a.gold,3,R=rx(pi/2+j*.126)@ry(.17*j),n=38,m=7)
  brooch(g,O-Y*.005,-Y,Z,.017,.023,a.gold,'3badd7')
  for j in range(12):
   d=V([sin(j*pi/6),0,cos(j*pi/6)])
   g.tube([O+.039*d-Y*.004,O+.052*d],V([.0029,.00063]),a.cream,3,n=5)
  for j in range(3):
   C=V([[-.172,-.086,-.019],[-.139,-.131,-.098],[-.06,-.161,-.142],[.039,-.19,-.165]])*u+Z*(T-j*.014)
   Q=samples(C,22)
   g.tube(Q,.00128,a.gold,3,n=6)
   if j==2:
    for x in Q:g.orb(x,.0037*V(1,1,1),a.gold,3,n=7,m=5)
 if k=='K':
  # broken high collar and the embroidered stellar arcs
  for s,sd in sidePairs():
   Q=V([[s*.11,.133,.011],[s*.163,.042,.088],[s*.151,-.04,.064],[s*.119,-.12,-.024],[s*.094,-.16,-.102],[s*.073,-.176,-.186],[s*.042,-.158,-.295],[s*.023,-.133,-.399]])*u+Z*T
   P=samples(Q,37)
   X0=np.linspace(.0,1.,37)[:,None]
   D0=V([s,0.,0.])
   outer=P+D0*(.049-.019*X0)+Z*(.041-.062*X0)
   inner=P-D0*(.046-.019*X0)-Z*(.021-.031*X0)
   V0=np.linspace(0,1,9)[None,:,None]
   Q1=inner[:,None,:]+V0*(outer[:,None,:]-inner[:,None,:])-Y*(.018*np.sin(V0*pi))
   g.grid(Q1,'243858' if s==1 else '33496b',24,False,flip=(s>0))
   for j in (0,2,8):lineTrim(g,Q1[:,j,:],a.gold,.00367 if j==8 else .00181)
   for j in range(8):
    idx=6+3*j;c=Q1[idx,5];d=unit(Q1[idx+1,5]-Q1[idx-1,5]);r=unit(Q1[idx,8]-c)
    g.tube([c+.012*d,c-.008*d+.016*r,c-.013*d],.00142,'6cbee3',3,n=5)
  O=V([0,-.18*u,T-.14*u])
  for i in (-1,1):
   p=V([[-.04,0,0],[0,0,.056],[.04,0,0],[0,0,-.056],[-.04,0,0]])@ry(i*.352).T+O
   lineTrim(g,p,a.gold,.00284)
  brooch(g,O,-Y,Z,.015,.033,a.gold,'4cbbf3')
 if k=='A':
  # a high layered gorget above the ruby drop
  for i in range(3):
   q=V([[-.129,.049,.028],[-.125,-.065,.022],[-.081,-.123,-.02],[0,-.155,-.066],[.081,-.123,-.02],[.125,-.065,.022],[.129,.049,.028]])*u
   q[2:5,1]-=.0076*i
   P=samples(q+Z*(T-.021*i),35)
   g.tube(P,.0039,a.gold,3,n=7)
   for j,m in enumerate(P[6:29:2]):
    g.plate(m,V([np.sign(m[0])*m[2]*.005,-.013,-.039]),-Y,.013,.007,'d49342' if (i+j)%2==0 else '753531',3)
 if k=='S':
  # rolled hood
  for i in range(4):
   q=V([[-.154,-.128,-.031],[-.189,-.034,.037],[-.184,.079,.071],[0,.181,.063],[.184,.079,.071],[.193,-.034,.037],[.16,-.128,-.041]])
   q[:,2]-=.038*i;q[:,1]+=.022*i
   g.tube(q+Z*T,.049,tone(a.coat,.864+i*.058),23,n=23,q=25)
