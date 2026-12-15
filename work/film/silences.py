import numpy as np, soundfile as sf
from pathlib import Path
for path in sorted(Path('duos').glob('*.wav')):
 w,sr=sf.read(path)
 v=(w[:len(w)//240*240].reshape(-1,240)**2).mean(1)**.5
 print(path,len(w)/sr)
 for thresh in [.0026,.009]:
  k=(v<thresh);stops=np.flatnonzero(np.diff(np.r_[0,k.astype(int),0])==-1); starts=np.flatnonzero(np.diff(np.r_[0,k.astype(int),0])==1)
  print([(a/100,b/100) for a,b in zip(starts,stops) if b-a>10])
