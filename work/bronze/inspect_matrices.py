import numpy as np,json
m=json.load(open('sun.json'));names=m['bones']
a=np.memmap('all.anim','f','r',offset=16,shape=(7200,-1) if False else (7200,88+16*len(names)))
R=a[:,88:].reshape(7200,-1,4,4).transpose(0,1,3,2)[:,:,:3,:3]
for idx in range(0,len(names),40):
 jj=np.array([i for i in range(idx,min(idx+40,len(names))) if 'web' not in names[i]],dtype=int)
 if not len(jj):continue
 sv=np.linalg.norm(R[:,jj],axis=2);mx=sv.max(axis=2);mn=sv.min(axis=2)
 if (mx-mn>.0001).any() or (mn<1e-6).any() or (np.linalg.det(R[:,jj])<0).any():print([names[i] for i in jj],mn.min(),(mx-mn).max())
print(m['groups'])
