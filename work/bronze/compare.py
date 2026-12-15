import numpy as np,json,sys
from pathlib import Path
orig,pre,base=sys.argv[1:4];meta=json.load(open(orig+'.json'));names=meta['bones'];n=len(names)
nf=int(np.fromfile(pre+'.anim','i',count=1)[0])
def chunks(a,typ):
 v=np.memmap(a+'.anim','f','r',offset=16,shape=(nf,88+16*n))
 U=v[:,:88].reshape(nf,22,4)
 M=v[:,88:].reshape(nf,n,4,4).transpose(0,1,3,2)
 if typ==0:return U,M
 z=np.memmap(a+'.mesh','f','r',offset=16*(len(meta['groups'])+1),shape=(meta['n'],16))
 return U,M,z
U,m,v=chunks(pre,0)+(np.memmap(orig+'.mesh','f','r',offset=16*(len(meta['groups'])+1),shape=(meta['n'],16)),)
B,h,z=chunks(base,1)
print('units',abs(U-B).max((0,2)))
dist=abs(U-B).max((1,2));print('worst FX',dist.argmax()/24, np.unravel_index(abs(U-B).argmax(),U.shape))
print('geometry delta',abs(v-z).max(0))
for i,(name,mask,o,t) in enumerate(meta['groups']):
 stop=meta['groups'][i+1][2] if i+1<len(meta['groups']) else len(v)
 ok=(U[:,0,3].astype(int)&mask)>0;times=np.flatnonzero(ok)
 idx=np.unique(v[o:stop,3]).astype('i')
 # direct comparison with location, scale and rotation
 d=abs(m[np.ix_(times,idx)]-h[np.ix_(times,idx)]).max((2,3))
 d0,k=np.unravel_index(d.argmax(),d.shape)
 print('%s max %.5f mean %.6f 99%% %.6f. %s @ %.2f'%(name,d.max(),d.mean(),np.percentile(d,99),names[idx[k]],times[d0]/24))
 if mask in (4,8,16,32):
  print(' jaws',[(names[x],round(float(abs(m[times,x]-h[times,x]).max()),5)) for x in idx if names[x].endswith(('skull','jaw','eyeR','eyeL'))])
