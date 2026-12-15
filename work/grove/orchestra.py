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
