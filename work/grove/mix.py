from audio_base import *
from pathlib import Path
out=Path('../stage02/制作资料/音轨');out.mkdir(parents=True,exist_ok=True)
def gain_from_keys(keys,length,samplerate):
 keys=np.array(keys)
 return np.interp(np.arange(length)/samplerate,keys[:,0],keys[:,1]).astype('f')[:,None]
def produce(overall=.945):
 cues=json.load(open('allcues.json'))
 d,sr=sf.read('dialog.wav',dtype='float32');assert sr==48000
 n=len(d);duck=np.zeros(n,'f')
 for i,(a,b,role,line,e) in enumerate(cues,1):
  start=round((a-.326)*sr);end=round((e+.568)*sr)
  u=np.arange(start,end)/sr
  duck[start:end]=np.maximum(duck[start:end],smooth(a-.326,a+.016,u)*(1.-smooth(e-.037,e+.568,u)))
 # panned dialogue EQ and gentle de-essing
 d+=sig.sosfilt(sig.butter(2,[1360,3760],btype='bandpass',fs=sr,output='sos'),d,axis=0).astype('f')*.045
 d*=.98
 def track(name):
  x,s=sf.read(name+'.wav',dtype='float32')
  v=filt(x,28,'highpass',3)
  return sig.resample_poly(v,2,1,axis=0).astype('f')
 m=track('music')
 f=track('effects')
 m*=.911*(1.-duck*.346)[:,None]
 f*=.967*(1.-duck*.319)[:,None]
 # The spell is briefly silent before the two droplets reform.
 k=[(0,1),(37.,1),(38.,.88),(43.,.78),(44.,.93),(85.,1.),(130.63,1.),(130.87,.37),(131.06,.093),(131.42,.123),(131.716,.91),(132.,1.),(154.,1.),(158.,.86),(162.,.9),(164.,1.),(214.,.966),(225.,1.),(229.,1.044),(231.,1.113),(236.,1.),(260.,1.),(275.,.89),(281.,.94),(287.,1.),(300.,1.)]
 g=gain_from_keys(k,n,sr);m*=g;f*=g
 d*=gain_from_keys([(0,1.),(84.1,1.),(86.,1.021),(93.2,1.017),(95.,1.),(216.,1.),(220.9,1.053),(223.6,1.05),(225.,1.),(273.,1.),(279.,1.034),(282.24,1.019),(282.4,1.481),(284.734,1.487),(285.035,1.061),(289.,1.08),(300.,1.)],n,sr)
 # Shared look-ahead gain transients are reflected identically in all stems, for additive reconstruction.
 y=d+m+f;peak=nd.maximum_filter1d(np.max(np.abs(y),axis=1),size=2400)
 gain=np.minimum(1.,.709/np.maximum(.02,peak*overall))
 gain=nd.uniform_filter1d(gain,960)
 gain=nd.uniform_filter1d(gain,812)
 amp=overall*gain[:,None];amp[-sr:]*=np.linspace(1,0,sr)[:,None]
 y*=amp
 print('RMS',np.sqrt((y**2).mean()),'peak',abs(y).max(),'limited',np.mean(gain<.998),flush=True)
 sf.write('master.wav',y,sr,subtype='PCM_24')
 if 'save' in sys.argv:
  for i,(x,name) in enumerate([(d,'对白'),(m,'配乐'),(f,'音效')]):
   sf.write(out/('0%d '%(i+1)+name+'.flac'),x*amp,sr,subtype='PCM_24')
  sf.write('soundcheck.wav',np.sum([sf.read(k,dtype='float32')[0] for k in sorted(out.glob('*.flac'))],axis=0),sr,subtype='PCM_24')
if __name__=='__main__':produce(float(sys.argv[1]) if len(sys.argv)>1 else .945)
