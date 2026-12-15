from camp import *
def fabric(g,i,med,Q,dz,metal,coat,shade):
 rng=random_(3461+i)
 large=i%7 in [0,1,5]
 # Oversleeves, gold-edged overgown, laced seams and long contrasting panels.
 t,a=np.meshgrid(np.linspace(0,1,25),np.linspace(-pi,pi,41,endpoint=False),indexing='ij')
 h=(dz-.122);z=.014+t*h+.016*np.cos(i+4*a)
 rad=.188+.041*large+.124*(1.-t)**1.974-.019*bell(t,.661,.11)+.066*bell(t,.927,.08)
 if med:rad+=.172*(1.-step(.02,.428,t))
 flt=.942+.041*np.sin(5*a+1.642*t)+.058*np.sin(12*a+3.94*t)+.043*np.cos(23.*a-1.346*t)+.084*bell(t,.339,.247)
 r=rad*flt
 p=np.stack([r*np.sin(a),.023-.846*r*np.cos(a),z],-1)
 v=(.664+.523*t+.222*np.sin(12*a+3.94*t))
 cl=paint(rgb(coat),rgb(shade),np.clip(.084+.793*t+.066*np.sin(a*13.+3.4*t),.0,1.))
 g.grid(p,cl*v[...,None],23)
 for j in [0,2,16,17]:
  g.tube(np.vstack([p[j],p[j,0]]),.011 if j!=16 else .034,metal if j!=16 else '4c322e',3 if j!=16 else 24,n=6)
 # A long contrasting mantle, the backs of which are visible in the circle.
 depth=(.536 if med else .717)+.191*sin(i*7.63)
 t,u=np.meshgrid(np.linspace(0,1,18),np.linspace(-1.,1.,19),indexing='ij')
 for s in (-1,1):
  rad0=.241+.044*large+.121*t*t+.024*np.cos(u*8.632+t*1.73)
  L=depth*h if s==1 else h*.533
  z0=h-.012-t*L-.137*step(.67,1.,t)*(1.-abs(u))
  if med:z0+=.052
  a=u*(.907+.117*i%2*.057)+.037*np.cos(5.782*t+i)
  q=np.stack([rad0*np.sin(a),s*(rad0*np.cos(a)*.913+.014),z0],-1)
  c=paint(rgb(shade),rgb(coat),.53+.137*np.sin(13.*u+t*3.15)+.367*t)
  if i%4==1:c*=V([.68,.914,1.243])
  g.grid(q,c,25,False)
  for j in [0,1,-2,-1]:g.tube(q[:,j],.006 if j in (0,-1) else .0028,metal,3,n=4)
  for j in [-1,-2]:g.tube(q[j],.0053,metal,3,n=5)
  # raised reed motif
  for j in (-1,1):
   seq=V([q[m,9+j*n] for m,n in [(2,0),(4,5),(6,4),(9,0),(12,1),(14,0)]])+Y*.01*s
   g.tube(seq,[.011,.006,.008,.008,.006,.002],metal,3,n=5,q=16)
 faceTone=rng.choice(['9e8f70','62504b','49321e','482223','987757','5a3628','241e2c'])
 # falling hair, spread of feathers, stance of the collar
 if i%3==0 or i%5==1:
  for s in [-1,1]:
   for j in range(11):
    a=j/10.
    root=V([s*.16,.057-.14*a,h-.074])
    g.plate(root,V([.164*s,.207-.41*a,-.073-.17*sin(a*pi)]),Z,.075,.023,shade if j%3 else '355346',34)
 for j in range(10):
  a=j*pi/5
  o=V([.13*cos(a),.113*sin(a),dz-.101]);q=o+Z*.1
  if i%3==1 and j%2==0:g.tube([q,q+circle(a)*.037+Z*.091,q+circle(a)*.091+Z*.173],[.014,.014,.003],brass,3,n=4)
  if j<=5 and i%4!=3:
   end=o+V([.031*sin(a*1.926),.211+.059*sin(a)+rng.uniform(-.027,.032),-(.421+.153*sin(i*4.21+2.7*a))])
   head=o+Z*.181-Y*.013
   g.tube([head,o+Y*.031,mix(o,end,.376)+Y*.062,mix(o,end,.8),end],[.013,.047,.043,.028,.003],tone(faceTone,.794+rng.uniform(.0,.47)),22,n=6,q=13)
   orb(g,mix(o,end,.8),.032,metal,3,n=6,m=4)
 for s in (-1,1):
  q=V([.143*s,.021,dz])
  if i%3==2:g.tube([q,q+V([.043*s,.063,.018]),q+V([.196*s,.184,.123])],[.056,.038,.001],shade,20,n=7,q=7)
  if i%5==2:
   p=V([.273*s,-.037,h*.601])
   orb(g,p,[.08,.113,.126],'503526',24,10,7)
   orb(g,p+Z*.06,[.078,.118,.081],'69402c',24,10,7)
   orb(g,p+X*s*.076,.026,brass,3,7,4)
def bowl(g,p):
 disk(g,p,[.02,.611,.643,.576,.445,.373,.284,.196,.179,.328,.546,.698,.696,.655,.543,.147,.003],[.0,.01,.17,.194,.23,.244,.431,.474,.618,.652,.819,.917,.942,.949,.826,.782,.781],'776060',52,57)
 for z,r in [(.082,.627),(.181,.584),(.214,.47),(.469,.209),(.613,.214),(.873,.643),(.933,.704),(.974,.683)]:
  torus(g,z,r,.018,brass,3,39,p)
 for j in range(12):
  a=j*pi/6;d=circle(a)
  g.plate(p+Z*.773+d*.47,d*.28+Z*.188,unit(-d+Z),.097,.026,gilt,3)
  orb(g,p+Z*.917+d*.647,.043,'6185a3',28,8,5)
 disk(g,p,[.001,.638,.636,.294,.001],[.793,.837,.912,.934,.921],'5888b8',54,44)
 rosette(g,.923,.616,13,p0=p)
 for j in range(5):
  r=.412+j*.047
  g.ring(p+Z*.971,r,.0086,'8eced3',68,n=46,m=5)
  for s in (-1,1):
   path=np.linspace(0,1,24)
   a=j*2.4+s*.934+path*(pi*.851)
   d=np.stack([np.cos(a),np.sin(a),path*0.],1)
   R=.15+.22*np.sin(path*pi)**.35
   q=p+d*R[:,None]+Z*(.912+path*1.23)[:,None]
   g.tube(q,.0132*(1.-.493*path),'ffb76a',68,n=4)
 star=p+Z*1.541
 g.orb(star,[.136,.136,.216],'facb58',57,n=17,m=11)
 for i in range(7):
  a=i*pi*2./7
  g.plate(star,circle(a)*.277+Z*(.23 if i%2 else -.156),Z,.096,.017,'feaf42',68)
