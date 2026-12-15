import numpy as np,soundfile as sf,scipy.ndimage as nd,sys
from pathlib import Path
for line in sys.argv[1:]:
 x,sr=sf.read(line)
 pk=np.max(abs(x));env=nd.maximum_filter1d(abs(x),int(sr*.04));v=env<pk*.020
 edges=np.flatnonzero(np.diff(np.r_[0,v,0])).reshape(-1,2)/sr
 print(line,round(len(x)/sr,2),'  '.join('%.2f-%.2f'%(a,b) for a,b in edges if b-a>.115))
