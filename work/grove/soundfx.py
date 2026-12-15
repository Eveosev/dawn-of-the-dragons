from audio_base import *
rng=np.random.default_rng(5412);air=new();fx=new();breath=new()
def gust(mid,d,level,pan=0,hi=1031,rushing=False):
 t=tt(d);u=t/d
 env=np.sin(np.pi*u)**(1.52 if not rushing else 3.94)
 who=noise(rng,t,63,min(321,hi))*.74+.451*noise(rng,t,192,hi)+.087*noise(rng,t,1596,4781)
 who*=.846+.123*vibrato(rng,t,5.8)
 move=pan if np.ndim(pan)==0 else np.interp(u,[0.,.52,1.],pan)
 place(fx,mid-d*.51,who*env,level,move)
def ride(mid,d,level,pan=.0):
 # wing beat with skin flex, air loading and pressure drop
 t=tt(d);u=t/d
 wind=noise(rng,t,39,117)*.877+.41*noise(rng,t,94,317)
 contact=.247*noise(rng,t,278,1216)+.091*noise(rng,t,1537,4988)
 phase=2*np.pi*(94*t+57*d*(np.exp(-t/d*2.3)-1))
 who=(wind+.39*np.sin(phase))*np.exp(-((u-.486)/.227)**2)
 who+=contact*np.exp(-((u-.474)/.112)**2)*(.79+.28*vibrato(rng,t,24))
 who+=.241*noise(rng,t,72,389)*np.exp(-((u-.712)/.135)**2)
 place(fx,mid-.478*d,who*envelope(t,.08,.126),level,pan+.151*np.sin(u*4.71))
def snap(start,level,pan=.0,firm=.0,high=False):
 d=.267 if not high else .083
 t=tt(d)
 n=(noise(rng,t,753,2974)+.62*noise(rng,t,1724,5987))*.347 if high else noise(rng,t,182,1233)
 x=n*np.exp(-t*(28.+58.*high))
 for f in (138,277,494,843):
  a=f*(.74+firm+.08*rng.random())*(5.85 if high else 1.)
  x+=.298*np.sin(t*2*pi*a)*np.exp(-t*(23+a*.027))
 place(fx,start,x*envelope(t,.0011,.019),level,pan)
def boom(t0,d,gain,pan=0.,h=44.7):
 t=tt(d)
 phase=2*pi*(h*t+h*.102*(1.-np.exp(-t*32)))
 x=np.sin(phase)*np.exp(-4.22*t)+.63*np.sin(1.597*phase)*np.exp(-6.19*t)
 x+=.739*noise(rng,t,31,78)*np.exp(-2.62*t)+.644*noise(rng,t,74,162)*np.exp(-7.71*t)+.343*noise(rng,t,139,538)*np.exp(-11.78*t)
 x+=.174*noise(rng,t,367,2954)*np.exp(-9.82*t)
 x+=.296*noise(rng,t,32,61)*envelope(t,.237,d*.66)
 place(fx,t0,x*envelope(t,.006,.382),gain,pan)
def grind(a,d,gain,pan=.0,hard=1.):
 t=tt(d)
 x=noise(rng,t,209,681)*.51+noise(rng,t,821,2189)*.224+noise(rng,t,2304,6178)*.11
 x+=noise(rng,t,59,222)*.667
 x*=np.clip(1.+vibrato(rng,t,24)*.32,.04,1.57)*np.sin(t*pi/d)**.713
 place(fx,a,x*envelope(t,.013,.084),gain,pan)
 for j in range(round(41*d)):
  snap(a+rng.random()*d,gain*hard*(.069+rng.random()**3*.33),np.clip(pan+rng.normal()*.165,-.91,.91),rng.random()*.839,j%3==1)
def ring(a,n,d,level,pan=.0,rev=False):
 t=tt(d);f=freq(n);x=np.zeros(len(t))
 for h,v in ((1,.76),(1.015,.43),(1.501,.34),(2.048,.22),(2.688,.187),(3.746,.206),(5.9,.219),(7.81,.08)):
  if h*f>9900:continue
  x+=v*np.sin(2*pi*t*f*h+rng.random())*np.exp(-t*(.077*h+.724)*6/d)
 x*=envelope(t,.0019,min(.198,d*.394))
 if rev:x=x[::-1]
 place(fx,a,x,level,pan)
def shimmer(t0,d,level,pan=0,rev=False):
 t=tt(d)
 x=band(rng.standard_normal(len(t)),1463,6854)*(.812+.171*vibrato(rng,t,8.7)+.082*vibrato(rng,t,29.72))
 x*=envelope(t,min(.461,d*.28),min(1.52,d*.29));place(fx,t0,x,.479*level,pan)
 for i in range(round(d*23)):
  tm=t0+rng.uniform(0,d);k=(tm-t0)/d
  a=level*(sin(k*pi)**.64)*rng.uniform(.093,.51)
  f=rng.choice([74,76,77,81,84,86,89,93,98])+rng.normal()*.129
  pos=np.clip(rng.normal()*.311+pan,-.844,.844)
  ring(tm,f,rng.uniform(.092,.712),a,pos,rev)
def hiss(t0,d,gain,pan=0.,voice='N',up=False,sob=False):
 # Breath and resonant chest rumble. A flutter in the upper formants sells the last whimper.
 t=tt(d);u=t/d
 f0={'N':41.,'Z':69.,'D':32.,'T':59.}[voice]
 pitch=f0*(.752+.264*u if up else 1.211-.38*u)
 pitch*=1.+.058*np.sin(2*pi*8.71*t)+.073*vibrato(rng,t,7.)
 if sob:pitch=pitch*1.073+28.*np.sin(pi*u)**.747+47.*np.exp(-((u-.47)/.176)**2)
 ph=2*pi*np.cumsum(pitch)/fs
 rasp=(.72+.198*np.sin(2*pi*(10.76*t+.116*np.sin(t*8)))+.167*vibrato(rng,t,24))
 texture=.472*noise(rng,t,94,326)+.417*noise(rng,t,201,797)+.179*noise(rng,t,719,2147)+.066*noise(rng,t,2683,6371)
 texture*=rasp
 throat=np.sin(ph)+.68*np.sin(ph*2.+.44)+.374*np.sin(ph*3.)+.21*np.sin(ph*5.)
 throat+=.151*np.sin(ph*6.)+.39*np.sin(ph*.496)+.17*np.sin(ph*4.132)*rasp
 throat*=.813+.179*vibrato(rng,t,9.)
 env=np.sin(pi*u)**1.534*(.85+.196*vibrato(rng,t,2.3))
 if sob:
  env*=.683+.391*np.sin(2*pi*(3.088*t-.71*u*u))**3
  throat=.72*throat+.428*band(throat,221,714)+.29*texture*np.sin(2*ph)
  texture+=.133*noise(rng,t,1078,3406)*np.sqrt(np.maximum(0,rasp))
 place(breath,t0,(texture+throat*(.86 if sob else .431 if voice in ('D','N') else .286))*env,gain,pan)
def bend(a,d,f0,f1,level,pan=.0,charge=False):
 t=tt(d);u=t/d
 f=f0+(f1-f0)*u**1.37
 phi=2*pi*np.cumsum(f)/fs
 x=.608*np.sin(phi)+.397*np.sin(1.497*phi+.034*np.cos(t*6.3))+.286*np.sin(2.016*phi)+.116*np.sin(4.137*phi)
 x+=noise(rng,t,137,1582)*.322
 x*=np.sqrt(smooth(0.,.61 if charge else .17,u))*(1-smooth(.967 if charge else .67,1.,u))
 place(fx,a,x,level,np.clip(pan+.378*np.sin(u*4.771),-.921,.921))
def tick(a,high,level=.048,pan=.0):
 snap(a,level,pan,.22 if high else .014,True)
 ring(a,86 if high else 81,.214,.21*level,pan)
 snap(a+.027,level*.21,-pan,.13)
def heart(a,level=.11):
 for d,g,k in [(0,1.,53.),(.252,.57,66.)]:
  t=tt(.581);x=(np.sin(2*pi*(k*t-.827*(np.exp(-t*44)-1.)))+.214*noise(rng,t,72,268))*np.exp(-t*14.)*envelope(t,.024,.11)
  place(fx,a+d,x,g*level)
def layer(a,b,gain,lo,hi,pan=0.,rate=.39,fade=.86,dest=air,pulse=.38):
 t=tt(b-a)
 bed=noise(rng,t,lo,hi)*np.maximum(.082,1.+pulse*vibrato(rng,t,rate)+.167*vibrato(rng,t,2.92*rate))
 place(dest,a,bed*envelope(t,min(fade,(b-a)*.44),min(fade,(b-a)*.473)),gain,pan)
def flit(a,d,f,bend,gain,pan):
 t=tt(d);u=t/d;phase=2*pi*np.cumsum(f+bend*(np.sin(3.52*u+.437)+.19*np.sin(u*15.919)))/fs
 x=np.sin(phase)+.096*np.sin(2*phase)+.049*noise(rng,t,2117,5402)
 x*=np.sin(pi*u)**1.22*(.84+.16*np.sin(t*95.83))
 place(fx,a,x,gain,pan)
def lark(t,gain=.01,pan=.46,root=2046.):
 for j,(st,d,f,dif,g) in enumerate([(.0,.176,1.,.214,.72),(.243,.229,1.081,-.316,1.),(.49,.121,1.211,.237,.931),(.66,.201,.937,.141,.68),(1.21,.126,.882,-.069,.486)]):
  flit(t+st,d,root*f,root*dif,gain*g,pan+.04*j)
def chime(t,lv=.019,pan=.16):
 for i,n in enumerate([66,69,74]):
  ring(t+i*.107,n+rng.normal()*.088,.642,lv*(1.-i*.1),pan-.037*i)
def leaves(t,d,g,pan=0.):
 q=tt(d);a=noise(rng,q,2118,6281)*.689+noise(rng,q,672,2244)*.54
 env=.751+.31*vibrato(rng,q,20)+.233*vibrato(rng,q,63)
 place(fx,t,env*a*envelope(q,.13*d,.49*d),g,pan)
def foot(t,g=.03,pan=.07,grass=False):
 d=.36;v=tt(d);seed=rng.random()
 x=(.583*noise(rng,v,86,214)+.31*noise(rng,v,248,523)+.14*noise(rng,v,914,1884)+np.sin(2*pi*(133.-.37*seed)*v)*.342)*envelope(v,.006,.084)*np.exp(-v*23)
 place(fx,t,x,g*1.476,pan)
 if grass:leaves(t-.044,.354,g*.54,pan)
 else:
  snap(t+.017,.551*g,pan,rng.random()*.26)
  snap(t+.146,.241*g,pan-.04,.164)
  ring(t+.093,54+rng.random()*2.4,.283,g*.37,pan)
def cloth(t,d,g,pan=0.):
 v=tt(d)
 x=noise(rng,v,173,861)*.76+noise(rng,v,893,1843)*.38+noise(rng,v,3240,5416)*.125
 env=.73+.21*vibrato(rng,v,21.)+.162*np.cos(22.71*v)
 place(fx,t,x*envelope(v,d*.338,d*.493)*env,g,pan)
def page(t,d,g,pan):
 shift=np.linspace(pan-.071,pan+.071,len(tt(d)));v=tt(d)
 x=noise(rng,v,1281,3708)*(.781+.171*np.cos(v*182.6))+.53*noise(rng,v,338,1086)
 env=(.31+.72*np.maximum(0,np.sin(v*19.726))**2+.313*vibrato(rng,v,43.))**2
 place(fx,t,x*envelope(v,.05,d*.41)*env,g,shift)
def scatter(t,d,n,g,pan=0.,dirt=False):
 v=tt(d);sprinkle=np.zeros_like(v)
 for j in range(n):
  s=rng.integers(0,len(v)-1377)
  dur=rng.uniform(.009,.054);w=tt(dur);f=rng.uniform(540,2500) if dirt else rng.uniform(2351,7788)
  pitch=w*f*2*pi;beat=rng.normal(size=len(w))*.611+np.sin(pitch+.957*np.sin(.466*pitch))
  beat*=np.exp(-w*(rng.uniform(101.,293.) if dirt else rng.uniform(318.,711.)))
  sprinkle[s:s+len(w)]+=beat*rng.uniform(.36,1.371)
 sprinkle=band(sprinkle,223 if dirt else 1834,4880 if dirt else 7972)
 x=norm(sprinkle)*.658+.492*noise(rng,v,481 if dirt else 2632,2933 if dirt else 6843)
 place(fx,t,x*envelope(v,min(.143,.211*d),d*.281),g,pan)
def bubble(t,d,f,g,pan):
 v=tt(d)
 pitch=f*(.731+.519*smooth(0,d*.739,v))
 x=np.sin(2*pi*np.cumsum(pitch)/fs)*np.exp(-v*5.221/d)+.111*noise(rng,v,176,783)
 place(fx,t,x*envelope(v,.016*d,d*.24),g,pan)
def beads(t,n,g,pan):
 for j in range(n):
  a=t+j*.043+rng.random()*.053
  snap(a,g*rng.uniform(.297,.743),pan,.64,True)
  ring(a,68+rng.integers(-7,9),rng.uniform(.078,.214),g*.49,pan-.05*j)
def breathe(t,d,g,pan=0.,rise=True):
 q=tt(d);u=q/d if rise else 1-q/d
 x=.29*noise(rng,q,311,836)+.681*noise(rng,q,641,1118)+.283*noise(rng,q,1240,1827)+.157*noise(rng,q,2164,5124)
 x=x*(.831+.104*np.cos(41*q)+.197*vibrato(rng,q,17))
 env=envelope(q,d*.332,d*.457)*(.419+.89*u)
 place(breath,t,x*env,g,pan)
def wing(a,b,rate):
 t=tt(b-a);w=.483+.317*np.sin(t*1.056)
 x=noise(rng,t,237,678)*.64+.43*noise(rng,t,1451,2744)+.52*np.sin(2*pi*np.cumsum(274.+.381*np.cos(42*t)+9.*np.sin(t*3.27))/fs)
 place(fx,a,x*w*envelope(t,.538,.67)*(.49+.53*np.cos(rate*2*pi*t)),.00691,.471*np.sin(t*1.16))
def earthsound():
 # canopy, close grasses, birds bouncing across the stereo field
 for pan in (-.757,.794):
  layer(162.47,207.479,.0039,318,1431,pan,.21,2.87)
  layer(162.47,207.469,.00294,1664,5378,pan,.494,2.42)
  layer(213.97,278.235,.00378,367,1291,pan,.226,2.97)
  layer(214.28,277.468,.00235,2399,5561,pan,.48,2.17)
  layer(163.811,206.931,.00398,67,191,pan,.334,2.194)
  layer(214.642,279.171,.00442,81,237,pan,.378,3.172)
 for j,t in enumerate((164.206,168.41,174.893,179.533,183.918,186.237,197.121,201.432,218.446,223.464,233.561,236.781,245.114,251.261,257.71,265.57,271.382)):
  lark(t,.00453+.0027*cos(1.27*j),.682*cos(.76*j),rng.uniform(1314,2482))
 for t in (164.23,166.1,168.51,170.641,173.28,177.21,184.198,189.836,191.27,200.583,215.89,220.13,236.98,244.556,250.88,257.411,264.134,269.916,273.949):
  leaves(t,rng.uniform(1.,3.981),rng.uniform(.0041,.0095),rng.uniform(-.742,.724))
 for t in [164.541,165.031,165.617,166.173,166.758,167.387,167.981,179.518,180.118,180.73,181.364,182.048,184.93,185.606,186.31,187.018,190.562,191.286]:
  foot(t,.021 if t<179 else .027,-.238,True)
 wing(170.846,174.477,9.277);wing(176.888,178.869,9.172);chime(174.327,.00791,.312)
 shimmer(176.829,1.316,.00461,-.24)
 breathe(183.674,1.706,.014,.411,False)
 cloth(186.547,.814,.019,-.41);cloth(187.579,.59,.0162,.062);snap(188.049,.0087,.282)
 breathe(189.231,1.064,.023,.266)
 for t,g in [(190.316,.026),(191.073,.011),(198.212,.017),(199.093,.026),(202.167,.012),(216.704,.011),(223.476,.017),(226.688,.014),(227.679,.013),(233.071,.016),(238.033,.013),(245.064,.01),(251.87,.009),(258.51,.009),(265.174,.012),(269.738,.014)]:
  cloth(t,.822,g,.133)
  beads(t+.116,4,.48*g,.417)
 foot(190.878,.033,.248,True);foot(199.713,.03,.234,True)
 # The stream of bubbles overtakes the falling figure. High frequencies return with the cut to his face.
 layer(205.762,215.552,.0181,44,223,.131,.641,1.71)
 layer(206.986,214.891,.0093,211,893,-.561,.863,.9)
 gust(207.119,2.03,.027,[-.581,.087,.515],711,True)
 for t in np.arange(207.13,214.93,.658):heart(t,.026)
 for j in range(82):
  t=rng.uniform(207.17,214.97)
  bubble(t,rng.uniform(.038,.317),rng.uniform(139.,961.)*(1.-(t-207.17)*.072),rng.uniform(.0041,.02),rng.uniform(-.832,.816))
 breathe(215.143,1.043,.016,.1,False)
 scatter(224.101,.607,138,.0159,-.141,True)
 scatter(229.602,1.313,431,.0246,.04,True)
 for j in range(17):
  t=rng.uniform(229.701,230.745);snap(t,.0067+rng.uniform(0.,.0061),rng.uniform(-.131,.217),rng.uniform(.03,.136))
 scatter(231.078,.362,39,.0063,.184,True);scatter(265.473,.871,217,.0151,.26,True)
 breathe(252.191,.789,.012,.34);breathe(263.819,.864,.0067,-.292)
 breathe(271.582,2.043,.019,.232);breathe(273.406,1.225,.011,-.177)
 heart(275.598,.041);heart(276.971,.054);heart(278.621,.067)
 layer(274.66,289.917,.0187,31,76,.0,.87,1.43)
 grind(276.933,1.962,.02,.08,.62)
 shimmer(277.523,3.224,.0089,-.167)
 bend(277.35,3.271,68.,142.,.017,-.1)
 ring(280.391,76,4.857,.011,-.14)
 gust(282.364,1.491,.023,[-.241,.087,.67],953,True)
 bend(283.678,1.571,186.,44.,.026,-.096)
 boom(285.116,3.922,.039,.0,h=37.3)
 ring(287.54,81,4.563,.027,-.072)
 gust(287.317,.734,.029,-.024,2752)
 tick(289.21,1,.022,.0);tick(295.102,0,.029,.013)

def council():
 layer(.0,10.84,.0147,48,227,.317,.661,.81)
 layer(.08,11.306,.0096,231,991,-.644,.663,1.632)
 hiss(.367,1.658,.034,.243,'Z',False,True)
 grind(2.027,1.434,.022,-.416)
 gust(3.917,.884,.023,-.414,1142)
 scatter(.17,10.653,941,.0081,.584)
 hiss(5.053,1.486,.052,.286,'Z',False,True)
 snap(6.637,.024,.48);grind(7.218,1.831,.031,.344,1.173)
 shimmer(8.127,3.511,.0158,.413)
 gust(10.768,2.149,.038,[-.641,-.123,.679],2524)
 ring(10.836,86,4.48,.023,.059)
 layer(10.881,39.681,.0097,61,357,.316,.671,3.84)
 layer(11.386,37.887,.0061,431,1984,-.692,.791,3.43)
 layer(17.442,35.698,.0063,713,5718,.646,.452,2.717)
 for j in range(9):
  t=17.867+1.926*j
  if j%2==0:lark(t,.00513,.668*cos(j*1.33),rng.uniform(1306,2385))
  leaves(t,2.718,.0059,.563*cos(.77*j))
 # Festival: distant unison singing and irregular hand claps beyond the tree.
 for j in range(43):
  s=rng.uniform(21.091,36.046);d=rng.uniform(.52,2.217)
  t=tt(d);f=rng.choice([164.81,196.,220.,261.6,293.66,329.63])
  pitch=f*(.981+.017*np.sin(t*7.841)+.039*vibrato(rng,t,5.67))
  p=2*pi*np.cumsum(pitch)/fs
  q=.43*np.sin(p)+.316*np.sin(2*p)+.21*np.sin(3.*p)+.093*np.sin(4.*p)
  q+=noise(rng,t,218,817)*.32
  place(fx,s,q*envelope(t,.271,.531),.0047,rng.uniform(-.917,.929))
 for j in range(38):
  s=22.519+j*.381
  if j%4==1 or j%4==3:
   for k in range(4):
    snap(s+rng.normal(0.,.035),rng.uniform(.0029,.0081),rng.uniform(-.68,.78),rng.uniform(.16,.61),True)
 ring(31.574,74,3.264,.0114,-.186)
 scatter(36.872,6.661,2469,.0117,-.083);scatter(43.443,5.723,1929,.0048,-.716)
 tick(37.619,0,.042,-.302);tick(38.946,1,.028,-.284);tick(40.343,0,.023,-.297);tick(41.83,1,.019,-.304);tick(43.466,0,.029,-.321)
 for k in [-.726,.798]:
  layer(38.1,164.627,.0046,52,272,k,.246,2.71)
  layer(38.973,163.441,.001694,530,1952,k,.435,2.341)
 for s in [43.19,48.397,55.994,59.939,62.117,66.944,68.19,72.286,77.241,81.237,91.213,94.43,98.894,103.41,106.257,109.643,111.181,113.85,122.379,125.332,127.187,131.871,132.173,135.721,141.496,145.071,148.527,153.781,157.382,161.883]:
  pan=rng.uniform(-.53,.52);cloth(s,rng.uniform(.317,1.23),rng.uniform(.009,.017),pan)
  if rng.random()<.59:beads(s+.19,rng.integers(1,4),.0073,pan)
 breathe(42.833,1.014,.0151,-.09);breathe(51.066,1.019,.0119,-.169,False)
 breathe(61.721,1.443,.014,-.24)
 for j,s in enumerate([75.393,76.247,77.083,77.848,78.564,79.179,79.783,80.389,81.027,81.692,82.331]):
  foot(s,.032*(1.-.0583*j),-.23+j*.02)
 breathe(80.796,.716,.012,.39);breathe(84.483,.94,.0113,.287,False)
 for j in range(23):
  s=rng.uniform(84.912,94.911);z=(s-84.834)/10
  page(s,rng.uniform(.193,.613),.0076+.009*sin(z*pi),rng.uniform(-.812,.764))
 gust(89.741,3.549,.017,[.73,-.193,-.662],1746);chime(95.046,.0088,-.14)
 # Two independent drops, an arcane charge, collapse, then reassembly.
 for s,p in [(108.086,.43),(109.289,.12)]:
  bubble(s,.194,425,.039,p);snap(s+.163,.023,p);ring(s+.22,71,1.363,.017,p)
 shimmer(110.641,2.512,.0098,.261,True)
 bend(111.641,4.221,104,306,.019,.213,True)
 for j in range(4):
  t,r=(112.632+j*1.074,1.679+j*.434)
  gust(t,r,.012+.00163*j,[.56,.0,-.58] if j%2 else [-.54,.07,.64],2117,True)
  ring(t,65+j*3,2.24,.014,-.13+j*.067)
 layer(113.318,130.649,.012,60,222,.013,.754,2.831)
 layer(114.16,130.81,.0063,636,3282,.593,2.311,1.918)
 for j in range(46):
  t=rng.uniform(115.871,130.617)
  snap(t,.015+smooth(115.486,130.538,t)*.024,rng.uniform(-.519,.544),rng.uniform(.127,.631),True)
 for j,x in enumerate([118.527,120.649,122.391,124.5,126.34,127.876,129.51]):
  bend(x-.781,.983,81,264+66*j,.0121+j*.0026,.077,True)
  boom(x,1.384,.024+j*.0031,0,48.9+j*1.6)
  ring(x,55+j*1.451,1.9,.0112,.04*cos(j))
  grind(x,.415,.0185,.294*sin(j),1.14)
 shimmer(128.626,2.336,.016,.0,True)
 bend(129.184,1.622,59,968,.024,.1,True)
 boom(130.583,2.149,.109,.0,38.62);grind(130.593,.718,.043,-.024,1.31)
 ring(131.719,89,2.117,.023,.058)
 gust(131.873,.558,.023,[-.686,.049,.537],1892,True)
 bubble(132.029,.227,142,.036,.04)
 ring(132.066,50,3.341,.026,.067)
 shimmer(134.231,3.961,.0064,.264)
 gust(138.729,1.641,.012,-.131,1634)
 bend(144.616,2.311,117.,66.,.014)
 breathe(153.197,.84,.013,.286);breathe(158.051,.75,.0092,.212,False)
 chime(163.851,.0081,.538)
def run():
 council();earthsound()
 save(air,'air');save(fx,'foley');save(breath,'breath')
 result=hall(fx,2.887,.228,5337,5296)+hall(breath,1.98,.213,429,3413)+air
 result[:4800]*=np.linspace(0,1,4800)[:,None]
 result[-2*fs:]*=np.linspace(1,0,2*fs)[:,None]
 save(result,'effects')
if __name__=='__main__':run()
