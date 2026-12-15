import os,subprocess as sp,numpy as np
def raw(titles):
 cmd=['./render','master.mesh','master.anim','960','540','2','4096','6109','8']
 data=sp.check_output(cmd,env=dict(os.environ,FILM_CUTS='episode.cuts',FILM_TITLES=titles+'.bin',SHUTTER='.446'))
 return np.frombuffer(data,'uint8').reshape(8,540,960,4)
a=raw('clean');b=raw('titles')
for i in range(8):
 where=np.nonzero(np.any(a[i]!=b[i],axis=-1))
 print(i+6110,[(x.min(),x.max()) for x in where])
 assert where[0].min()>445 and where[0].max()<530
print('Identical outside subtitle bounds.')
