from dialogue import lines
import numpy as np, soundfile as sf, scipy.signal as sig,scipy.ndimage as nd,subprocess as sp, pathlib, json,os
out=pathlib.Path('../../outputs/巨龙的黎明·第一集')
fs=48000
def filters(x,freq,kind,sr=fs,n=2):
 return sig.sosfilt(sig.butter(n,freq,kind,fs=sr,output='sos'),x,axis=0).astype('f')
def pace(x,k):
 if abs(k-1)<.01:return x
 data=sp.run(['ffmpeg','-loglevel','error','-f','f32le','-ar',str(fs),'-ac','1','-i','pipe:0','-af',f'atempo={k}','-f','f32le','pipe:1'],input=x.astype('f').tobytes(),stdout=sp.PIPE,check=True)
 return np.frombuffer(data.stdout,'f').copy()
def stamp(t):
 a=round(t*1000);return f'00:{a//60000:02d}:{a//1000%60:02d},{a%1000:03d}'
def edit(j,r,a,b):
 x,sr=sf.read('vo/%02d.wav'%j,dtype='float32')
 # trim long breaths and pauses using cue-specific marks
 def splice(x,ranges):
  ys=[]
  for start,stop in ranges:
   y=x[int(start*sr):int(stop*sr)].copy();n=min(len(y)//3,600);y[:n]*=np.linspace(0,1,n);y[-n:]*=np.linspace(1,0,n)
   ys.append(y)
  return np.concatenate(ys)
 if j==16:x=splice(x,[(1.705,3.108),(4.21,5.6)])
 if j==3:x=splice(x,[(0,2.448),(2.934,4.31),(4.473,6.24)])
 if j==27:x=splice(x,[(0,1.948),(2.363,3.86),(4.62,6.77)])
 if j==42:x=splice(x,[(1.456,4.32)])
 if j==35:x=splice(x,[(0,4.34),(4.656,5.92)])
 if j==37:x=splice(x,[(0,2.723),(2.992,5.84)])
 if j==21:x=splice(x,[(0,2.31),(2.506,3.686),(3.818,5.6)])
 speed={6:.95,7:.91,23:.96,24:.96,25:.925,26:.91,30:.91,32:.9,36:.84,38:.95,40:.878}.get(j,(.95 if r=='提' else .925 if r=='王' else .951))
 x=sig.resample_poly(x,2000,round(1000*speed))
 duration=(b-a)-.07
 x=pace(x,max(1.,len(x)/(fs*duration)))
 x=filters(x,66 if r=='提' else 49,'highpass',n=3)
 x+=.075*filters(x,[1340,4230],'bandpass')
 if r!='提':x+=.185*filters(x,[76,213],'bandpass')
 # soft compression, keep breaths
 env=nd.uniform_filter1d(np.square(x),size=4800)
 med=np.sqrt(np.maximum(env,.00000002));ref=np.percentile(med,83)
 x=x*np.power((.28*ref+med)/(1.28*ref),-.495)
 x*=.119/np.sqrt(np.mean(x**2)+1e-10)
 x=np.tanh(x*1.056)*.92
 x[:480]*=np.linspace(0,1,480);x[-1200:]*=np.linspace(1,0,1200)
 return x
def main():
 pathlib.Path('cut').mkdir(exist_ok=True);n=fs*300
 audio=np.zeros((n,2),'f');sends=audio.copy()
 lips=np.zeros((7201,2),'f');srt=[];cues=[]
 for j,(a,b,r,t,d) in enumerate(lines,1):
  x=edit(j,r,a,b)
  pan=0 if r=='心' else -.137 if r=='王' else .163
  level={1:.91,11:1.29,20:1.26,38:.924,39:.884,40:.80,42:.91,6:1.124,26:.925}.get(j,1)
  x*=level
  y=np.stack([x*np.sqrt(1.-pan),x*np.sqrt(1.+pan)],1)
  left=round(a*fs);right=left+len(x);end=right/fs
  sf.write('cut/%02d.wav'%j,x,fs,subtype='PCM_16')
  print(j,r,round(a,3),round(end,3),t)
  assert end<b+.16
  audio[left:right]+=y
  sends[left:right]+=y*(.58 if r=='心' else .82 if j not in (11,20,6) else 1.15)
  if r!='心':
   energy=np.sqrt(np.clip(nd.uniform_filter1d(x*x,2377),.0,None))
   u=np.interp(np.arange(7201)/24.+.044,np.arange(len(energy))/fs+a,energy,left=0,right=0)
   u=nd.gaussian_filter1d(np.clip((u-.011)/.155,.0,1.23),.71)
   lips[:,int(r=='提')]+=u*(.334 if j in (6,10,11,20) else .241 if j not in (38,39,40) else .136)
  se=min(b+.076,max(end+.112,a+1.585));srt.append(f'{j}\n{stamp(a)} --> {stamp(se)}\n{t}\n')
  cues.append([a,se,r,t,end])
 # convolved early reflections and diffusion, delayed so articulation remains clear
 for i in range(2):
  rng=np.random.default_rng(876+i)
  tm=np.arange(fs*3)/fs
  ir=rng.standard_normal(len(tm))*np.exp(-tm*2.827)*np.minimum(1,np.maximum(0,(tm-.038)*8.))
  ir=filters(ir,[150,5342],'bandpass',n=2)
  ir*=.211/np.linalg.norm(ir)
  for k,level in [(.046,.068),(.072,.087),(.113,.063),(.222,.064),(.437,.055),(.628,.036)]:
   ir[round((k+i*.006)*fs)]+=level
  wet=sig.oaconvolve(sends[:,i],ir.astype('f'),mode='full')[:n]
  audio[:,i]+=wet
 sf.write('dialog.wav',audio,fs,subtype='FLOAT')
 np.save('mouth.npy',lips);json.dump(cues,open('cues.json','w'),ensure_ascii=False)
 (out/'01 独归者.srt').write_text('\n'.join(srt),encoding='utf-8-sig')
if __name__=='__main__':main()
