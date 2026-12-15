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
def wind():
 # Several moving bands with long, independent fluctuations act as a high-altitude wind bed.
 for j,a in enumerate(np.arange(-5,301,8.5)):
  t=tt(17.)
  for s in (-1,1):
   w=noise(rng,t,39,119)*.781+noise(rng,t,111,471)*.488+.174*noise(rng,t,263,923)+.071*noise(rng,t,1567,5891)
   w*=np.sin(np.pi*t/17.)**1.37*(.893+.18*vibrato(rng,t,1.48)+.058*vibrato(rng,t,6.1))
   place(air,a,w,.01266,.87*s)
 keys=np.array([(0,0.),(.88,.41),(7.,.57),(9.63,.0),(19.41,.0),(21.68,1.45),(30,1.38),(34.5,1.47),(40.,.69),(44.,.71),(48.,1.316),(51.58,1.34),(52.58,.71),(67.,.721),(76.,.54),(81.,.749),(91.,1.043),(94.,.467),(112.,.736),(122.,.413),(132.,.762),(136.74,1.31),(137.28,.011),(142.,.383),(150,.776),(153.,.071),(163.,.111),(164.,.468),(171.,.238),(175.,1.271),(184.,1.171),(190.72,.63),(191.46,.033),(195.,.437),(210.,.637),(220.,.621),(229.52,.072),(232.,.039),(240.,.272),(241.13,.841),(249.51,.607),(264.,.487),(269.,.171),(271.,.24),(278.,.27),(282.,.04),(285.266,.05),(288.89,0.),(300,0.)])
 air[:]*=np.interp(np.arange(len(air))/fs,keys[:,0],keys[:,1])[:,None]
def run():
 wind()
 shimmer(.0,8.5,.022,.186)
 for j,a in enumerate((.217,1.375,2.667,4.062,5.579,7.31,8.792)):
  heart(a,.070-j*.004)
 hiss(1.19,2.273,.041,.191,'Z',True);hiss(4.71,2.936,.031,.171,'Z')
 bend(6.711,2.742,239,57,.023)
 # The twelve positions on the astrolabe
 ring(9.53,50,6.17,.078);gust(10.892,3.616,.038,[-.432,.11,.41])
 for j in range(12):
  a=10.481+.683*j;tick(a,j%2,.073,-.4*cos(j*.596))
  if j<11:ring(a,74+(j%3)*5,.476,.013,.56*cos(j*.741))
 bend(17.668,3.226,96.,318.,.016,.147,True)
 gust(20.64,2.711,.038,[-.789,-.331,.68])
 # Accents follow the downstroke and the braking wing motion
 for j in range(8,18):
  a=(pi+2*pi*j)/2.394
  if 20.5<a<47.4:
   strength=.051 if a<27.25 else .089 if a<34.5 else .076 if a<40 else .038 if a<45.25 else .078
   ride(a,1.822,strength,.202*sin(a*.33))
   gust(a+.49,1.633,strength*.41,[-.45,.14,.534])
 gust(27.37,3.55,.035,[.42,.081,-.44])
 gust(32.41,4.911,.034,[-.82,-.12,.41])
 hiss(38.93,2.33,.032,-.239)
 bend(35.681,4.75,253,62,.024)
 bend(37.89,5.849,53.,71.,.033)
 snap(39.78,.062,-.433);ring(39.79,70,3.111,.05,.38)
 hiss(44.268,1.351,.035,-.218)
 ride(48.134,1.775,.083,.113);ride(50.86,1.18,.106,-.128);gust(50.59,2.119,.071,[.58,-.333,-.833])
 boom(50.974,2.914,.241,-.279);boom(51.152,1.642,.088,.134,67.)
 grind(51.016,.728,.079,-.143);snap(51.087,.127,-.24);snap(51.231,.138,.07,.324)
 ride(51.91,1.91,.058,-.453);ride(53.333,1.481,.042,-.517)
 hiss(52.027,1.014,.052,.258,'T',True);hiss(55.684,1.191,.05,.263,'T')
 shimmer(55.95,24.91,.0097,.467)
 for t,d,g,pan,id,up in [(56.281,2.051,.039,.03,'Z',1),(57.38,1.63,.026,.1,'Z',0),(58.354,1.054,.056,-.22,'N',1),(61.1,1.538,.037,-.47,'N',0),(65.634,1.98,.034,.319,'T',1),(69.7,.94,.029,.216,'T',1),(71.77,.95,.039,.281,'T',0),(72.229,1.27,.039,-.23,'N',1),(76.03,2.291,.057,-.242,'N',0),(77.77,1.113,.063,-.318,'N',1)]:
  hiss(t,d,g,pan,id,bool(up))
 grind(62.148,.634,.021,-.4)
 hiss(78.663,1.665,.064,-.236,'N');ride(79.09,2.425,.069,-.52)
 boom(79.122,1.986,.072,-.307)
 gust(80.919,2.314,.077,[-.776,.096,.71])
 for j in range(12):
  a=rng.uniform(81.3,83.611);ride(a,rng.uniform(.811,1.54),.027,rng.uniform(-.77,.77))
  ride(rng.uniform(90.,94.129),rng.uniform(.911,1.642),.024,rng.uniform(-.77,.77))
 hiss(85.77,1.228,.021,.12,'Z')
 shimmer(92.939,2.897,.026,-.253,True);snap(94.391,.126,.451);tick(94.38,True,.071)
 shimmer(94.54,16.647,.019,.298)
 hiss(94.549,1.664,.038,.359,'Z',True)
 hiss(95.614,1.4,.032,-.342,'N',True)
 grind(97.276,.647,.036,-.439)
 hiss(100.348,2.618,.048,.041,'Z',False,True)
 hiss(102.263,1.157,.029,.263,'T',True)
 hiss(106.38,1.748,.049,-.278,'N',False)
 # Restoration and its inverted reflection
 shimmer(111.236,9.432,.034,.158);shimmer(116.381,7.897,.017,-.273,True)
 for j in range(9):tick(112.331+j*.936,j%2,.035,.381*sin(j*1.82))
 bend(113.89,6.348,84,246,.016,0,True)
 bend(118.86,5.821,38.5,74,.053)
 gust(120.246,2.857,.061,[.741,-.04,-.731])
 shimmer(120.227,16.37,.0194,-.12)
 ring(120.36,57,6.07,.084,.156)
 for i,a in enumerate([121.41,124.9,128.971,129.47,132.233,134.77]):
  ring(a,69+i%2*5,3.718,.048,.271*sin(i));gust(a+.17,1.66,.035,[.48,-.037,-.58])
 hiss(126.103,1.903,.037,-.336,'N',True)
 bend(128.936,3.768,236.,73.3,.039)
 bend(129.47,6.91,67.,334.,.039,-.139,True)
 bend(132.33,4.169,37.,146.9,.046,.24,True)
 hiss(133.712,1.58,.044,-.361,'N')
 gust(136.26,1.435,.124,[-.724,.0,.761],2113,True)
 boom(136.499,3.682,.288,.0,44.2)
 for i in range(32):
  a=136.52+rng.random()**1.4*1.352
  ring(a,rng.choice([65,69,74,77,81,86,89,93])+rng.uniform(-.4,.4),1.18+rng.random()*2.611,.041*rng.uniform(.18,.97),rng.uniform(-.867,.867))
 ring(136.66,89,4.681,.015,-.137)
 hiss(137.454,1.289,.041,-.32,'N',1)
 shimmer(141.001,9.291,.009,.35)
 hiss(144.626,1.261,.042,.331,'T',True)
 # Corridor in time
 for j in range(9):
  p=151.093+j*1.464
  gust(p,1.89,.058,[-.861*(-1)**j,0,.77*(-1)**j],1583,True)
  ring(p-.651,69+j%3*5,1.024,.036,.39*(-1)**j,True)
  ride(p+.366,1.326,.032,.441*sin(j))
 bend(150.111,8.141,58.719,117.46,.027)
 bend(155.38,8.066,197.,73.41,.025)
 bend(160.416,3.044,98,587.,.019,.14,True)
 shimmer(151.,12.34,.017,-.069,True)
 snap(163.505,.038,-.298);hiss(163.579,.743,.051,-.227,'N',True)
 heart(165.998,.083);hiss(166.926,1.922,.041,.187,'T',True)
 heart(167.389,.098);heart(168.752,.129);heart(170.391,.139)
 # The End Time
 gust(171.504,1.651,.076,[-.463,-.064,.741]);boom(171.69,6.6,.193,.156)
 t=tt(20.14)
 for pan in (-.681,.687):
  x=.032*noise(rng,t,27,62)+.021*noise(rng,t,62,181)+.008*noise(rng,t,680,1568)
  x*=envelope(t,.43,1.38)*(.854+.164*vibrato(rng,t,1.67))
  place(fx,171.446,x,1.,pan)
 for j in range(360):
  snap(171.85+18.5*rng.random(),rng.uniform(.005,.038),rng.uniform(-.841,.841),.621*rng.random(),j%3==0)
 for j,(time,pan) in enumerate([(172.07,-.73),(174.42,.49),(177.39,-.19),(180.89,.523),(184.17,-.33),(186.107,.12),(189.473,-.378)]):
  grind(time,1.283,.035,pan)
  boom(time,2.81,.097,pan,38.+5*j)
 gust(178.266,2.743,.052,[-.481,.0,.627])
 hiss(183.974,4.031,.076,.042,'D');ride(186.984,3.331,.092,.149)
 hiss(188.435,2.412,.064,-.038,'D')
 # Returning to the sundial
 hiss(191.98,1.51,.048,-.213,'N',True)
 shimmer(194.865,32.824,.0088,.43)
 for a,g in [(196.556,.06),(198.1,.059),(201.713,.067),(204.211,.061),(207.789,.063),(209.124,.068),(213.679,.057),(218.967,.072),(220.254,.084),(221.837,.093),(223.529,.097),(226.219,.105),(227.796,.117),(229.227,.143)]:heart(a,g)
 for t,d,g,pan,id,up in [(197.517,1.203,.023,.44,'T',1),(201.813,1.833,.026,.258,'T',1),(206.,.797,.026,.29,'T',1),(208.33,1.429,.057,-.21,'N',0),(213.31,1.336,.039,-.441,'N',1),(219.967,2.242,.034,.296,'T',1),(222.111,.763,.035,.311,'T',0)]:
  hiss(t,d,g,pan,id,bool(up))
 bend(226.457,3.553,77.,543.688,.017,.0,True)
 ring(227.8,74,2.17,.047,-.049,True)
 gust(229.97,1.83,.064,[.86,-.221,-.878]);boom(230.,4.981,.148,.0)
 bend(230.,5.45,211.,61.,.023,.273)
 hiss(230.347,3.881,.046,.139,'D')
 tick(235.391,True,.076,.256)
 hiss(235.536,4.6,.068,-.19,'D');ride(237.198,2.827,.064,-.131)
 # a distant repeat of the king's order
 x,sr=sf.read('cut/19.wav',dtype='float32');y=sig.resample_poly(x,10,27)
 for j,p in enumerate([.29,-.452,.67]):
  place(fx,235.315+.241*j,band(y,71,2421),.172*(.56**j),p)
 gust(240.726,1.549,.072,[.697,.011,-.783])
 hiss(241.128,1.792,.043,-.138,'N',True)
 shimmer(242.37,26.87,.009,.13)
 grind(250.458,.646,.032,-.274);snap(251.084,.052,-.279)
 hiss(250.136,1.273,.031,-.238,'N',True)
 hiss(254.907,1.968,.028,.226,'Z')
 hiss(256.171,1.027,.027,-.183,'N',True)
 heart(259.641,.079);heart(261.482,.073)
 hiss(260.81,1.786,.026,.018,'Z',True)
 hiss(262.918,1.206,.027,-.154,'N',True)
 heart(263.687,.073);heart(265.621,.068);heart(267.337,.084);heart(269.129,.089)
 shimmer(266.596,4.744,.0088,.027)
 hiss(266.789,1.666,.036,.144,'Z',True)
 hiss(268.673,2.486,.072,.131,'Z',False,True)
 grind(269.919,.783,.055,.186);snap(270.241,.071,.273,.488)
 grind(270.929,1.731,.068,.306);ride(271.646,1.514,.037,.208)
 hiss(271.226,1.871,.054,.214,'Z',False,True)
 snap(272.873,.063,.337,.311);boom(272.898,1.851,.055,.287,61)
 hiss(273.068,1.959,.031,.294,'Z')
 shimmer(272.214,4.734,.0098,.283)
 tick(275.371,False,.044,.22);tick(277.726,True,.031,.192)
 heart(280.748,.089)
 hiss(280.317,1.061,.021,-.32,'N',True)
 ring(285.622,86,2.667,.039,.038)
 tick(288.9,False,.068,0.)
 ring(289.43,57,5.434,.041,-.483)
 tick(295.132,True,.044,.116)
 save(air,'air');save(breath,'breath')
 save(fx,'foley')
 total=hall(fx,3.461,.267,9931,5682)+hall(breath,2.146,.251,6676,3147)+air
 total[:4800]*=np.linspace(0,1,4800)[:,None]
 total[-2*fs:]*=np.linspace(1,0,2*fs)[:,None]
 save(total,'effects')
if __name__=='__main__':run()
