import numpy as np,soundfile as sf,scipy.signal as sig,scipy.ndimage as nd,os,json,sys
from math import sqrt,pi,log,cos,sin,exp
from functools import lru_cache
fs=24000;seconds=300
def tt(d):return np.arange(round(fs*d))/fs
def freq(n):return 440.*2**((n-69)/12)
def smooth(a,b,t):
 z=np.clip((t-a)/(b-a),0.,1.)
 return z*z*(3.-2.*z)
def envelope(t,attack,tail):
 return smooth(0.,max(.00001,attack),t)*(1.-smooth(t[-1]-max(.00001,tail),t[-1],t))
def norm(x):return x/(np.sqrt(np.mean(x.astype('float64')**2))+1e-9)
def filt(x,cut,kind='lowpass',n=2):
 return sig.sosfilt(sig.butter(n,cut,kind,fs=fs,output='sos'),x,axis=0).astype('f')
def band(x,l,h,order=2):return filt(x,[l,h],'bandpass',order)
def noise(rng,t,lo,hi):return norm(band(rng.standard_normal(len(t)),lo,hi))
def vibrato(rng,t,hz):
 n=int(t[-1]*hz)+12
 return np.interp(t,np.arange(n)/hz,rng.standard_normal(n))
def new():return np.zeros((round(fs*seconds),2),'f')
def place(dst,t,x,gain=1.,pan=0):
 a=round(t*fs);b=min(a+len(x),len(dst));start=max(-a,0)
 if b<=a+start:return
 v=x[start:b-a]*gain
 if x.ndim==1:
  if np.ndim(pan)>0:pan=pan[start:b-a]
  p=np.clip(pan,-.995,.995)
  dst[a+start:b,0]+=v*np.sqrt(1.-p);dst[a+start:b,1]+=v*np.sqrt(1.+p)
 else:dst[a+start:b]+=v
def hall(x,delay=3.73,send=.316,seed=457,hz=4700):
 rng=np.random.default_rng(seed);y=x.copy()
 for j in range(2):
  t=tt(delay*1.28);ir=band(rng.normal(size=len(t)),112,hz,1)*np.exp(-6.91*t/delay)*smooth(.022,.17,t)
  ir*=send/np.linalg.norm(ir)
  for k,amt in [(.031,.211),(.049,.291),(.086,.224),(.135,.156),(.237,.092)]:
   ir[round((k+j*.011)*fs)]+=amt*send
  y[:,j]+=sig.oaconvolve(x[:,j]*.72+x[:,1-j]*.28,ir.astype('f'))[:len(x)]
 return y
def save(track,name):
 sf.write(name+'.wav',track,fs,subtype='FLOAT')
 t=np.sqrt(np.mean(track.reshape(300,-1)**2,axis=1))
 print(name, np.percentile(t,[20,50,80,95,100]).round(4),'peak',round(float(np.max(abs(track))),3),flush=True)
