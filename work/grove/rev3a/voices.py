from story import *
import numpy as np, soundfile as sf, scipy.signal as sig,scipy.ndimage as nd,subprocess as sp, pathlib, json,os
fs=48000
def filters(x,freq,kind,sr=fs,n=2):
 return sig.sosfilt(sig.butter(n,freq,kind,fs=sr,output='sos'),x,axis=0).astype('f')
def pace(x,k):
 if abs(k-1)<.012:return x
 data=sp.run(['ffmpeg','-loglevel','error','-f','f32le','-ar',str(fs),'-ac','1','-i','pipe:0','-af',f'atempo={k}','-f','f32le','pipe:1'],input=x.astype('f').tobytes(),stdout=sp.PIPE,check=True)
 return np.frombuffer(data.stdout,'f').copy()
def stamp(t):
 a=round(t*1000);return f'00:{a//60000:02d}:{a//1000%60:02d},{a%1000:03d}'
ratios={'I':.927,'Y':.918,'N':.925,'A':.861,'K':.995,'S':.818,'E':.766}
takes={j:'alt' for j in [3,11,17,18,19,23,25,27,33,35,36,38,40,41,43,48,54,55]}
cuts={2:[(0,.73),(1.504,4.)],3:[(0,1.043),(1.485,3.644),(3.893,5.6)],10:[(0,.96),(1.254,2.907),(3.099,5)],26:[(0,1.41),(2.099,4.)],32:[(0,1.),(1.734,3.215),(3.914,5.475),(5.93,7.4)],34:[(0,1.386),(2.191,3.98)],35:[(0,1.04)],36:[(0,1.047)],43:[(0,1.634)],48:[(0,4.05)],54:[(0,1.3),(1.933,4.11)],55:[(0,1.766),(2.208,4.51)]}
takes.update({21:'alt3',22:'alt2',45:'alt3',47:'alt3'})
cuts.update({21:[(0,1.004),(2.,4.239),(4.951,7.72)],56:[(0,.875),(1.374,2.4)]})
def edit(j,r,a,b):
 x,sr=sf.read('%s/%02d.wav'%(takes.get(j,'vo'),j),dtype='float32')
 def splice(x,ranges):
  ys=[]
  for start,stop in ranges:
   y=x[int(start*sr):int(stop*sr)].copy();n=min(len(y)//3,315);y[:n]*=np.linspace(0,1,n);y[-n:]*=np.linspace(1,0,n)
   ys.append(y)
  return np.concatenate(ys)
 if j in cuts:x=splice(x,cuts[j])
 speed={1:.926,7:.951,13:.921,30:.938,35:.917,36:.907}.get(j,ratios[r])
 x=sig.resample_poly(x,2000,round(1000*speed))
 duration=(b-a)-.079
 k=max(.98 if r=='K' else .972 if r=='S' else 1.,len(x)/(fs*duration));x=pace(x,k)
 x=filters(x,63 if r in 'IYA' else 45,'highpass',n=3)
 x+=.06*filters(x,[1340,4230],'bandpass')
 if r in 'NSE':x+=.187*filters(x,[76,218],'bandpass')
 if r in 'YI':x+=.078*filters(x,[145,389],'bandpass')
 env=nd.uniform_filter1d(np.square(x),size=4800)
 med=np.sqrt(np.maximum(env,.00000002));ref=np.percentile(med,83)
 x=x*np.power((.29*ref+med)/(1.29*ref),-.471)
 x*=.1195/np.sqrt(np.mean(x**2)+1e-10)
 x=np.tanh(x*1.038)*.92
 x[:480]*=np.linspace(0,1,480);x[-960:]*=np.linspace(1,0,960)
 return x,k
# 24 fps jaw displacement, narrow/round, lip stretch and accent, from local speech energy and vowel spectrum
def articulation(x,sr,a):
 ts=np.arange(7201)/24
 f,t,s= sig.stft(x,sr,nperseg=1728,nfft=2048,noverlap=1440)
 s=np.abs(s)**2;spec=lambda l,h:np.sqrt(s[(l<=f)&(f<=h)].sum(0))
 sub=spec(60,349);low=spec(350,959);mid=spec(960,2950);hi=spec(3100,7900)
 tot=low+mid+sub+hi+.00001
 uv=tot/.219;uv=np.clip((uv-.068)*1.15,0,1.3)
 jaw=uv**.74*(.59+.84*low/tot-.24*hi/tot)
 roundness=uv**.55*np.clip((low+sub-mid*1.46-hi*.88)/tot*1.32,-.3,1.)
 spread=uv**.55*np.clip((mid*1.76+hi*.65-low*.36-sub*.48)/tot,-.19,.99)
 accent=nd.gaussian_filter1d(uv,13)
 return np.stack([np.interp(ts+offset,a+t,nd.gaussian_filter1d(v,w),left=0,right=0) for v,w,offset in zip((jaw,roundness,spread,accent),(4.9,6.45,6.4,14.),(.04,.076,.054,.134))],-1)
def main():
 n=fs*300;audio=np.zeros((n,2),'f');sends=np.zeros((3,n,2),'f')
 lips=np.zeros((7201,5,4),'f');srt=[];cues=[]
 for j,(a,b,r,t,d) in enumerate(lines,1):
  x,tempo=edit(j,r,a,b)
  pan=0 if r in 'IE' else {'Y':-.1,'A':.068,'S':.114,'K':-.064,'N':.021}[r]
  level={2:.86,3:.976,6:.96,8:.94,12:.925,14:.918,15:.792,20:.964,29:.96,30:.911,35:.836,36:1.02,43:.89,54:.889,55:.911,56:.883,57:1.015}.get(j,1)
  x*=level
  y=np.stack([x*np.sqrt(1.-pan),x*np.sqrt(1.+pan)],1)
  left=round(a*fs);right=left+len(x);end=right/fs
  sf.write('cut/%02d.wav'%j,x,fs,subtype='PCM_16')
  print(j,r,round(a,3),round(end,3),round(tempo,2),t)
  assert end<b+.114
  audio[left:right]+=y
  stage=2 if r in 'IE' or j<3 else 0 if j<32 else 1
  sends[stage,left:right]+=y*(1.29 if r=='E' else .88 if r=='I' else .99)
  if r in 'YNAKS':lips[:,'YNAKS'.index(r)]+=articulation(x,fs,a)
  se=min(b+.046,max(end+.112,a+max(1.588,len(t)*.225)));srt.append(f'{j}\n{stamp(a)} --> {stamp(se)}\n{t}\n')
  cues.append([a,se,r,t,end])
 for j in range(3):
  for i in range(2):
   rng=np.random.default_rng(876+i+j*17)
   tm=np.arange(fs*(4 if j==2 else 3))/fs
   ir=rng.standard_normal(len(tm))*np.exp(-tm*[4.48,6.128,2.12][j])*np.minimum(1,np.maximum(0,(tm-.031)*11.))
   ir=filters(ir,[145,5390],'bandpass',n=2)
   ir*=[.196,.119,.232][j]/np.linalg.norm(ir)
   for k,level in [(.041,.057),(.069,.071),(.121,.055),(.223,.066),(.438,.062),(.61,.044)]:
    ir[round((k+i*.007)*fs)]+=level*[.86,.441,1.28][j]
   wet=sig.oaconvolve(sends[j,:,i],ir.astype('f'),mode='full')[:n]
   audio[:,i]+=wet
 # The last remembered words are Kalec's own take, no second speaker on screen.
 x=sf.read('cut/28.wav',dtype='float32')[0];x=filters(x,4100,'lowpass');x=pace(x,max(1.,len(x)/fs/2.4))
 for k,amp,pan in [(282.36,.375,-.48),(282.717,.178,.68),(283.311,.098,-.41)]:
  h=round(k*fs);audio[h:h+len(x)]+=x[:,None]*np.array([1-pan,1+pan])*amp
 if cues[55][4]>282.47:print('check echo spacing',cues[55][4])
 cues[55][1]=min(cues[55][1],282.33)
 srt[55]=f'56\n{stamp(cues[55][0])} --> {stamp(cues[55][1])}\n{cues[55][3]}\n'
 srt.insert(56,'57\n00:04:42,370 --> 00:04:44,913\n一件前所未有的武器。\n');srt[57]=srt[57].replace('57\n','58\n',1)
 sf.write('dialog.wav',audio,fs,subtype='FLOAT')
 np.save('mouth.npy',lips);json.dump(cues,open('cues.json','w'),ensure_ascii=False)
 json.dump(cues[:56]+[[282.37,284.913,'回','一件前所未有的武器。',282.36+len(x)/fs]]+cues[56:],open('allcues.json','w'),ensure_ascii=False)
 (OUT/'制作资料'/'02 世界之树下.srt').write_text('\n'.join(srt),encoding='utf-8-sig')
if __name__=='__main__':main()
