from pathlib import Path
from proof import wrap
import struct, numpy as np
from testfilm import pairs,filmFrames,smooth
src='master';s='sample34';ns=filmFrames()
assert len(ns)==768
wrap(src,s,ns)
with open(s+'.anim','rb') as f:n,b,*_=struct.unpack('4I',f.read(16))
out=np.memmap(s+'.anim','f','r+',offset=16,shape=(n,88+16*b))
pos=0
for a,e in pairs:
 for i in range(a,e):
  out[pos,76]=.027+.973*smooth(-1,6,i-a)*(1.-smooth(e-8,e,i))
  pos+=1
assert pos==n
out.flush()
with open('sample.anim','rb') as f:n1,b1,*_=struct.unpack('4I',f.read(16))
old=np.memmap('sample.anim','f','r',offset=16,shape=(n1,88+16*b1))
print('U change across upgrades:',np.max(abs(out[:,:88]-old[:,:88]),axis=0).reshape(22,4).max(1))
assert np.isfinite(out).all()
