import numpy as np,soundfile as sf
from testfilm import pairs
def excerpt():
 x,s=sf.read('master.wav',dtype='float32');assert s==48000
 parts=[]
 for j,(a,e) in enumerate(pairs):
  p=x[a*2000:e*2000].copy();q=round(.227*s)
  p[:q]*=np.sin(np.linspace(0.,np.pi*.5,q,dtype='f')[:,None])
  p[-q:]*=np.cos(np.linspace(0.,np.pi*.5,q,dtype='f')[:,None])
  parts.append(p)
 x=np.concatenate(parts)
 assert len(x)==s*32
 sf.write('sample.wav',x,s,subtype='PCM_24')
if __name__=='__main__':excerpt()
