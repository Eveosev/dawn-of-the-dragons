from audio_base import *
def fire(seed=215):
 rng=np.random.default_rng(seed)
 t=tt(8.);dst=np.zeros((len(t),2),'f')
 # Above the forest three flageolets answer the first sound of the wings.
 for i in range(2):
  air=.019*noise(rng,t,149,380)+.008*noise(rng,t,771,4100)
  dst[:,i]+=air*(.71+.103*vibrato(rng,t,1.23)+.077*sin(2.81+i)*np.sin(2.41*t))
 for i,n in enumerate([38,50,57,65,69,72]):
  p=t*2*pi*freq(n)+.146*np.sin(19.413*t)+rng.random()*3
  for j in range(2):
   q=p*(1.+(.00016*i+rng.normal()*.00132))
   bed=.46*np.cos(q)+.214*np.sin(2*q)-.053*np.sin(3*q)+.013*np.cos(4*q)
   dst[:,j]+=bed*.061*envelope(t,.823+i*.261,1.857)*(1.+.079*vibrato(rng,t,4.78))
 for st,n,d,g,pan in [(.013,77,3.26,.029,-.246),(.46,81,3.8,.029,.156),(1.46,84,2.4,.028,.23),(2.04,86,3.8,.04,-.067),(3.3,79,3.3,.032,.186),(4.093,81,2.3,.039,.07),(5.327,76,2.76,.031,-.17),(6.142,74,2.56,.04,-.18),(6.219,93,1.74,.026,.514)]:
  r=tt(d);pulse=r*freq(n)*2*pi
  x=np.zeros_like(r)
  for mul,amp in [(1.,1.),(2.003,.426),(3.026,.137),(4.176,.083),(5.221,.061),(6.713,.027)]:
   x+=np.sin(pulse*mul+.32*np.cos(np.pi*3.*r))*amp*np.exp(-r*(1.+mul*.52)/d)
  x*=envelope(r,.051,.899)
  place(dst,st,x,g,pan)
 for st in [.339,1.183,2.397,3.423,4.38,6.164,6.844]:
  r=tt(.638);ang=2*pi*r*(51.-r*19.)
  y=noise(rng,r,749.,3226.)*.781+.341*noise(rng,r,146.,1003.)
  y*=.25+.675*np.sin(ang)**4
  place(dst,st,y*envelope(r,.225,.386),.012 if st>3 and st<6 else .023,.276)
 dst=hall(dst,3.1,.368,seed=973)
 dst*=envelope(t,.326,1.12)[:,None]
 return sig.resample_poly(dst,2,1,axis=0)
if __name__=='__main__':sf.write('sylvan.wav',fire()*1.629,48000,subtype='PCM_24')

