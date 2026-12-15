from forest import *
def undergrowth(g):
 start(g,'林地 / 树座与林下花木',GLADE,'forest')
 rng=random_(254)
 # broad roots as perches under the two meditators
 for sign in [-1,1]:
  p=V(.697*sign,.04,.14)
  Q=p+V([[.986,.774,-.316],[.436,.496,-.074],[.176,.182,.008],[.003,.0,.023],[.042,-.182,-.012],[.283,-.382,-.155],[.556,-.372,-.236]])*V([sign,1,1])
  w=V([.17,.195,.255,.231,.191,.138,.069])
  twist(g,Q,w,'604232',50,17,22,rng=2.1*sign)
  twist(g,Q+Z*.128,w*.516,'778246',51,15,22,rng=1.6*sign)
 # A mossy bank next to the right hand, with a bare patch of ochre soil.
 p=V([-.521,-.689,.179]);R=rz(-.342)@ry(.021)
 mosaic(g,p,V([.351,.227,.282]),'826249',52,8.,R,24,12)
 mosaic(g,p+V([.014,-.021,.075]),V([.319,.23,.221]),'6a8447',51,8.,R,24,12)
 mosaic(g,p+V([-.007,.026,.199]),V([.165,.132,.104]),'674328',52,8.,R,27,15)
 # background leaf arcs
 for g0 in range(89):
  t=rng.uniform(0.,2*pi)
  d=rng.uniform(1.68,5.217)
  base=site(cos(t)*d,sin(t)*d,.0)
  if base[1]<-.583 and abs(base[0])<3.6:continue
  if abs(base[1])<1.372 and base[0]<-.81:base=site(base[0]-.073,abs(base[1])+1.316)
  u=rng.uniform(.614,1.704)
  cc=paint(rgb('385640'),rgb('acaf52'),rng.uniform(.0,.86))
  for j in range(4):
   phi=t+j*2.39
   D=circle(phi);W=circle(phi+pi/2)
   P=base+V([D*x+Z*z for x,z in [(0,0),(-.057,.281),(.013,.51),(.129,.71),(.341,.822),(.549,.833),(.702,.971)]])*u*rng.uniform(.45,1.088)
   g.tube(P,[.021,.018,.012,.011,.008,.005,.0011],'412f22',50,n=6,q=10)
   n=19
   for s in [-1,1]:
    v=np.linspace(.12,1.,n)
    loc=samples(P,28)[9:]
    F=loc+W*(.056*s*v)[:,None]
    dip=W*(s*.196)+D*.142+Z*.063+rng.normal(size=(n,3))*.079
    leaflets(g,F,dip*u*.814,rng.uniform(.048,.088,n)*u,cc*(.637+v[:,None]*.677))
    if j==2 and g0%3==0:
     for k in range(2,n,3):
      bulb=F[k]+dip[k]*u*.444
      orb(g,bulb,(.018,.018,.028),'b64e38' if g0%2 else 'daa363',3,n=6,m=4)
 # hanging curtains of foliage above the glade
 for g0 in range(42):
  t=rng.uniform(-.51,3.619);r=rng.uniform(2.732,6.58)
  q=circle(t)*r+h0(t)*Z
  L=rng.uniform(1.13,3.84)
  climbing(g,q,t,L,.212,22*g0,rng.uniform(.83,1.38))
  if g0%4:continue
  p=q-Z*L
  for i in range(3):
   p=p-Z*.067+X*.033*sin(t)
   orb(g,p,(.019,.019,.029),'e0b76a',68 if i%2 else 3,n=7,m=5)
   g.ring(p,.031,.003,'87653e',3,rx(pi*.5),n=9,m=4)
def h0(t):return 4.812+.685*cos(t*5.437)
if __name__=='__main__':
 g=Skin();terrain(g);tips=grove(g);carpets(g);undergrowth(g);skycrown(g,tips)
 finalize(g,'grass3',int(sys.argv[1]) if len(sys.argv)>1 else 0,scale=1.153,strength=.73)
 collect('woods',['wardrobe','grass3','loam'])
