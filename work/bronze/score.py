from audio_base import *
rng=np.random.default_rng(960010)
score=new();glints=new();batter=new()
@lru_cache(128)
def wavetable(kind,n,grade):
 f=freq(n)
 h=np.arange(1,int(min(9700/f,65))+1)
 hz=f*h
 k=grade
 if kind=='cello':
  form=.219+.67*np.exp(-((hz-211)/103)**2)+.446*np.exp(-((hz-437)/139)**2)+.317*np.exp(-((hz-729)/281)**2)+.112*np.exp(-((hz-1809)/637)**2)
  gain=h**(-1.036)*form*(.66+.34*np.cos(h*2.1)**2)*np.exp(-(hz/(1383.+585.*k))**1.7)
  gain[0]+= .25
 elif kind=='strings':
  gain=h**(-1.17)*(.55+.36*np.cos(h*1.611)**2)*np.exp(-(hz/(1924.+887*k))**1.28)
  gain*=1.+.267*np.exp(-((hz-748)/176)**2)+.71*np.exp(-((hz-2480)/428)**2)
 elif kind=='horn':
  gain=h**(-.786)*np.exp(-((hz-236)/(451+173*k))**2)
  gain[0]*=.692
 elif kind in ('ah','oh'):
  f1, f2, f3=(686,1035,2341) if kind=='ah' else (406,829,2401)
  a=.019+np.exp(-((hz-f1)/117)**2)+.481*np.exp(-((hz-f2)/147)**2)+.072*np.exp(-((hz-f3)/233)**2)
  gain=h**(-1.18)*a;gain[0]+=.17
 elif kind=='reed':
  gain=h**(-1.4)*(.486+.498*(h%2))*np.exp(-(hz/2117)**2)
 else:gain=h**-1.464*np.exp(-(hz/325.)**2)
 a=rng.uniform(0,2*pi,len(h))
 x=np.fft.irfft(np.r_[0.,gain*np.exp(1j*a)],n=4096)
 return norm(x).astype('f')
def section(t0,d,n,level,kind='strings',pan=.0,attack=.64,tail=.83,players=3):
 t=tt(d);f=freq(n)
 al=level/sqrt(players);attack=min(attack,d*.38);tail=min(tail,d*.515)
 for j in range(players):
  deltat=rng.uniform(-.048,.048)*min(1.,attack*3.)
  vib=sin(1.2)*rng.uniform(.67,1.43)
  b=rng.uniform(0,2*pi);rate=rng.uniform(3.91,5.87)
  v=.00189*vib*np.sin(t*(2*pi*rate)+.193*np.sin(4.37*t)+b)*smooth(.15,.51,t)
  glide= -(.005 if kind not in ('ah','oh') else .017)*np.exp(-t*.0-t*12.18)
  detune=(j-(players-1)/2)*.001633+rng.uniform(-.00061,.00061)
  pitch=(1.+detune+glide+v+.000872*vibrato(rng,t,3.84))
  phi=np.cumsum(f/fs*pitch)+rng.random()
  tab=wavetable(kind,float(n),j%2)
  src=tab[(phi*4096).astype(np.int32)&4095]
  env=envelope(t,attack*rng.uniform(.87,1.21),tail*rng.uniform(.871,1.24))
  body=.88+.13*np.sin(2.61*t+b)+.08*np.cos(4.66*t+2*b)+.086*vibrato(rng,t,2.24)
  if kind=='strings':body*=.843+.316*smooth(0.,d*.82,t)
  if kind=='horn':body*=1.-.256*np.exp(-t*.78)
  if kind in ('strings','cello','reed'):
   noiseA=.018*noise(rng,t,644,3262)*(.41+np.exp(-t*2.7))
   src=src+noiseA
  place(score,t0+deltat,src*body*env,al,float(np.clip(pan+.238*(j-(players-1)/2),-.86,.86)))
def hit(t0,n,level,kind='bell',pan=.0,d=4.31,reverse=False):
 t=tt(d);f=freq(n);a=2*pi*f*t
 x=np.zeros_like(t)
 if kind=='bell':
  parts=[(1,1,.733),(2.008,.251,.917),(2.692,.121,1.313),(4.113,.043,1.873),(5.67,.056,2.37),(7.413,.051,4.11),(9.89,.019,3.5)]
  attack=.0045
 elif kind=='harp':
  parts=[(j*(1.+.000034*j**2),(.54+.31*cos(1.9*j)**2)/j**1.291,.713+.283*j) for j in range(1,16)]
  attack=.0088
 elif kind=='bowl':
  parts=[(.499,.466,.799),(1.,1.,.651),(1.001,.465,.76),(1.992,.287,.98),(2.791,.432,.992),(3.79,.167,1.63),(4.179,.122,2.116),(6.82,.058,2.66)]
  attack=.068
 else:raise ValueError(kind)
 for h,b,m in parts:
  if h*f>10018:break
  x+=np.sin(h*a+rng.uniform(0,pi))*(np.exp(-t*m*4.87/d)*b)
 x*=.88+.12*np.sin(3.7*t)
 x+=noise(rng,t,774,4336)*np.exp(-t*55.)*.073
 x*=envelope(t,attack,.56)
 if reverse:x=x[::-1].copy()
 place(glints,t0,norm(x)*.594,level,pan)
def drum(start,n,level,pan=0.,d=3.4):
 t=tt(d);f=freq(n)
 ph=2*pi*f*(t+.076*(1.-np.exp(-11.*t)))
 body=(np.sin(ph)+.546*np.sin(ph*1.507)+.271*np.sin(ph*2.333))
 x=body*np.exp(-t*3.9)*envelope(t,.006,.34)
 x+=(.38*noise(rng,t,66,281)+.191*noise(rng,t,303,1075))*np.exp(-t*11.8)*envelope(t,.007,.46)
 x+=.054*noise(rng,t,1633,3782)*np.exp(-t*47.)
 x+=.37*noise(rng,t,34,65)*np.exp(-1.43*t)*envelope(t,.087,.389)
 place(batter,start,x*envelope(t,.002,.327),level,pan)
def chord(a,b,n,lv=1.,light='normal'):
 # Gently overlapping low voices, with space left around the dialogue.
 d=b-a;mix=lv
 low,res,ten,alt,high=n
 duck=light in ('memory','intimate')
 section(a-.163,d+1.13,low,.0198*mix,'bass',0.,.582,1.283,2)
 section(a+.035,d+.776,res,.0133*mix,'cello',.313,.714,1.184)
 section(a+.153,d+.701,ten,.0117*mix,'strings',-.41,.917,1.167,3)
 section(a+.42,d+.606,alt,.0094*mix,'strings',.136,1.17,1.354)
 if light!='dark':
  section(a+.02,d+1.01,high,.00794*mix,'strings',-.172,1.415,1.47,4)
 if light in ('open','abyss','chorus','rise'):
  section(a+.08,d+.316,res+12 if light!='abyss' else ten,.013*mix,'horn',-.319,.54,1.222,3)
  section(a+.543,d+.731,ten+12 if light=='open' else alt,.0094*mix,'oh' if light!='abyss' else 'ah',.178,1.264,1.376,4)
 if light=='memory':
  hit(a+.408,ten,.022*mix,'harp',-.531,4.1)
  hit(a+.738,alt,.024*mix,'harp',-.151,3.801)
  hit(a+1.319,high,.015*mix,'harp',.336,3.832)
 if light=='abyss':
  section(a-.11,d+.498,low+12,.0164*mix,'horn',.134,.759,1.036,4)
  section(a+.517,d+.78,ten+1,.0049*mix,'strings',-.266,2.3,1.563,4)
def motif(a,v,k=1.,tune=(74,69,70,65,64,62),pace=(0.,1.22,2.06,3.732,4.567,5.181),style='harp'):
 for i,(p,n) in enumerate(zip(pace,tune)):
  hit(a+p*k,n,v*(1.-.068*i),style,.416*sin(i*1.932+.34),4.842*k)
def pulse(t0,period,ns,dyn=.031):
 for i,n in enumerate(ns):
  if not n:continue
  t=t0+i*period;accent=1.34 if i%8==0 else 1.159 if i%4==0 else .69
  section(t,.114+period*.91,n,dyn*accent,'cello',.157,.054,.279,2)
  if i%2==0:hit(t+.021,n+12,dyn*.462,'harp',-.377,.988)
def arrange():
 D=(26,45,50,53,64);Dm=(38,45,53,57,65);Bb=(34,41,50,57,62);G=(31,43,50,55,58);Cs=(36,43,50,52,60)
 F=(29,41,48,57,65);A=(33,45,49,52,64);Am=(33,40,48,57,60)
 Es=(27,46,51,55,62);Bm=(35,42,50,54,61);Csh=(25,44,49,52,58)
 # One bell is missing
 hit(.13,50,.029,'bowl',.274,8.69)
 section(-.81,9.18,38,.017,'cello',.13,1.58,1.73,3)
 section(.25,8.99,57,.009,'strings',-.199,2.267,1.512)
 hit(5.62,74,.017,'bell',-.418,3.804,True)
 for v in [(9.58,14.13,D,1.49,'rise'),(14.13,17.178,Bb,1.34,'chorus'),(17.178,20.62,A,1.38,'open'),(20.62,27.25,Dm,1.123,'open'),(27.25,30.66,F,.95,'normal'),(30.66,34.5,Cs,.817,'normal'),(34.5,39.938,Bb,1.14,'open'),(39.938,45.25,Es,.881,'dark'),(45.25,50.85,A,1.196,'rise')]:chord(*v)
 motif(10.37,.028,1.165,style='bell')
 drum(9.65,31,.186);drum(13.992,33,.119,-.3);drum(17.14,28,.174,.23)
 section(11.19,5.63,57,.020,'horn',-.284,.916,1.22)
 for i,(n,dt) in enumerate([(62,2.04),(64,1.52),(65,2.74),(67,1.9),(69,2.9)]):
  a=[16.66,18.491,20.02,22.54,24.23][i];section(a,dt,n,.01592,'strings',-.19,.392,.596,4)
 pulse(20.64,.433,[38,45,50,57,38,50,45,57,38,45,50,57,38,45,50,57,41,48,53,57,41,48,53,57,36,43,50,52,36,43,50,52],.0149)
 hit(34.55,74,.025,'bowl',.183,7.834)
 drum(34.56,26,.131)
 pulse(45.36,.317,[33,45,40,49,33,40,45,49,33,45,40,49,33,45,40,49],.018)
 drum(45.471,33,.161);drum(48.038,33,.107);drum(49.259,30,.159,.274);drum(50.931,26,.19)
 # The summit
 for v in [(51.3,58.567,(26,38,45,52,57),.714,'dark'),(58.567,66.963,D,.868,'normal'),(66.963,72.125,Bb,.733,'normal'),(72.125,77.19,Csh,.961,'dark'),(77.19,80.998,A,.987,'rise')]:chord(*v)
 hit(56.128,69,.021,'bell',.273,5.823)
 motif(61.597,.0172,1.17,tune=(74,69,70),style='harp')
 drum(72.02,30,.103);drum(78.89,28,.148);drum(80.924,33,.211)
 section(79.77,1.4,61,.0183,'strings',.411,1.221,.112)
 for v in [(81.15,84.246,F,1.03,'memory'),(84.246,88.59,Cs,.647,'memory'),(88.59,91.783,Bb,.758,'memory'),(91.783,94.459,F,.684,'memory')]: chord(*v)
 motif(81.428,.02,1.74,(77,72,74,69,67,65),style='bell')
 section(84.1,4.79,69,.0098,'reed',-.181,.824,1.193)
 section(88.53,5.64,70,.0098,'reed',-.181,.824,1.193)
 hit(94.37,50,.026,'bowl',-.338,5.3)
 # A life in grains of sand
 section(96.873,13.614,38,.01217,'bass',.0,1.934,2.78,2)
 section(99.07,8.337,45,.00818,'cello',.523,1.976,1.631)
 hit(101.746,65,.0115,'harp',.571,4.782)
 hit(108.34,62,.0097,'harp',-.318,5.177)
 for v in [(111.79,116.351,G,.677,'normal'),(116.351,120.25,D,.857,'normal'),(120.25,125.75,Bb,.966,'chorus'),(125.75,129.38,Cs,1.018,'rise'),(129.38,132.33,Es,1.037,'normal'),(132.33,136.51,A,1.239,'rise')]:chord(*v)
 motif(114.182,.0157,1.247,(62,64,65,70,69,74),style='bell')
 for j in range(6):hit(120.78+j*.661,[62,64,65,70,69,74][j],.0173,'bell',sin(j*3)*.717,2.2+.1*j,True)
 pulse(120.23,.416,[34,41,50,53,34,41,50,53,34,41,48,53,36,43,48,55,36,43,48,55,27,39,46,51,39,46,51,55,33,40,45,49,52,57,61,64],.0167)
 for j,t in enumerate([120.273,125.26,128.669,129.432,132.409,134.44,135.23,135.986,136.546]):
  drum(t,[34,34,36,27,33,33,33,33,26][j],.098+.0051*j if j!=8 else .202,.147*sin(j*1.04))
 for j,n in enumerate([62,64,65,70,69,74]):
  hit(133.211+j*.213,n,.0205,'bell',.37*cos(1.621*j),2.932-.21*j,True)
 section(134.66,1.83,64,.028,'strings',-.097,1.624,.053,5)
 hit(136.42,38,.034,'bowl',-.23,6.811)
 for v in [(139.07,145.57,(26,38,45,50,56),.717,'dark'),(145.57,150.973,Csh,.896,'normal'),(151.,155.24,D,1.236,'open'),(155.24,159.75,Es,1.083,'open'),(159.75,163.53,A,1.34,'chorus')]:chord(*v)
 pulse(150.988,.267,[38,50,45,50,38,50,45,50,38,50,45,50,38,50,45,50,39,51,46,51,39,51,46,51,39,51,46,51,39,51,46,51,33,45,49,52,33,45,49,52,33,45,49,52,33,45,49,52],.019)
 for j in range(3):
  motif(151.02+4.215*j,.016,.673,(74,69,70,65,64,62),style='harp');drum(151.022+4.215*j,26+j,.135,.183*(-1)**j)
 hit(161.361,76,.023,'bowl',.147,2.1,True)
 # The only tomorrow
 section(164.39,7.159,33,.016,'bass',0.,2.168,1.,2)
 hit(167.018,62,.011,'bell',-.37,3.788,True)
 for v in [(171.662,178.12,(26,38,45,50,57),1.653,'abyss'),(178.12,183.92,(27,39,46,51,58),1.251,'abyss'),(183.92,188.5,(25,37,44,49,55),1.369,'abyss'),(188.5,191.46,(26,38,44,50,56),1.32,'dark')]:chord(*v)
 for j,t in enumerate([171.67,173.451,176.65,178.13,181.323,183.952,185.587,188.66,190.496]):
  drum(t,26 if j%2==0 else 33,.164 if j%2 else .207,.37*sin(.788*j))
  if j in (0,3,5):hit(t,38 if not j else 39,.019,'bowl',-.133,5.775)
 section(173.66,6.03,50,.019,'horn',.271,1.006,1.297,4)
 section(183.85,6.678,44,.021,'horn',-.331,1.762,1.792,4)
 # The question
 for v in [(192.64,201.96,D,.517,'dark'),(201.96,208.75,Csh,.68,'dark'),(208.75,213.51,G,.677,'normal'),(213.51,219.25,Bb,.665,'normal'),(219.25,227.45,Am,.615,'dark')]:chord(*v)
 hit(197.,57,.016,'bowl',.31,6.61)
 hit(204.469,62,.012,'harp',-.43,3.956)
 hit(209.44,61,.011,'bell',.41,4.77)
 hit(218.596,57,.017,'harp',-.21,4.191)
 hit(223.,49,.0139,'bowl',.322,4.599,True)
 section(225.579,4.719,61,.0145,'strings',.134,3.7,.22,4)
 for j,n in enumerate([62,64,65,70,69,74]):hit(226.41+.223*j,n,.013,'bell',-.71+j*.198,3.57-.221*j,True)
 # Recognition
 drum(229.97,29,.162,.0,4.8)
 for v in [(229.98,235.23,Es,1.071,'chorus'),(235.23,240.981,Csh,1.376,'abyss'),(241.,248.78,(26,38,45,53,64),.921,'normal'),(248.78,255.17,Bb,.773,'intimate'),(255.17,260.73,G,.63,'intimate')]:chord(*v)
 hit(235.198,37,.028,'bowl',.339,5.872)
 section(241.418,7.821,57,.0158,'cello',-.183,1.183,2.49,3)
 section(248.326,6.521,53,.0123,'cello',-.183,1.166,2.438,3)
 hit(249.113,74,.0118,'harp',.164,5.97)
 hit(255.192,69,.0093,'harp',-.341,6.91)
 hit(259.54,70,.0079,'harp',.22,4.118)
 # No answer
 section(272.36,9.511,38,.016,'cello',-.14,2.83,2.51,3)
 section(273.44,8.8,53,.00795,'strings',.361,1.85,2.5,3)
 hit(274.883,65,.0152,'harp',-.373,5.476)
 hit(278.81,64,.0137,'harp',.21,4.867)
 hit(285.693,62,.019,'bell',-.096,6.623)
 for v in [(288.87,292.386,Bb,1.235,'rise'),(292.386,295.04,A,1.072,'normal'),(295.04,299.07,Dm,1.261,'chorus')]:chord(*v)
 motif(289.237,.025,1.475,style='bell')
 hit(295.115,50,.0236,'bowl',0.,4.83)
 section(295.22,4.517,62,.021,'horn',-.14,.756,1.88,3)
if __name__=='__main__':
 arrange()
 save(score,'strings');save(glints,'bells');save(batter,'drums')
 result=hall(score,4.612,.438)+hall(glints,5.5,.579,418,6570)+hall(batter,4.03,.372,154,1512)
 result[-fs*2:]*=np.linspace(1.,0.,fs*2)[:,None]
 save(result,'music')
