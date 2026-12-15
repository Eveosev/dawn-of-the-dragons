import numpy as np, json,sys
base=sys.argv[1]
names=json.load(open('design.json'))['bones']
arr=np.memmap(base+'.anim','f','r',offset=16,shape=(960,88+16*len(names)))
U=arr[:,:88].reshape(-1,22,4);M=arr[:,88:].reshape(960,-1,4,4).transpose(0,1,3,2)
g=json.load(open('design.json'));v=np.memmap(('design' if base=='turn' else base)+'.mesh','f','r',offset=16*(len(g['groups'])+1),shape=(g['n'],16))
for j,id in enumerate('NTZR'):
 _,mask,k,e=g['groups'][j];stop=g['groups'][j+1][2]
 pts=v[k:stop:7];bid=pts[:,3].astype('i')
 d=[]
 for frame in range(240*j,240*(j+1),2):
  m=M[frame];u=U[frame]
  p=np.einsum('mij,mj->mi',m[bid,:3,:3],pts[:,:3])+m[bid,:3,3]
  v1=(p-u[3,:3])@u[4:7,:3].T
  xy=v1[:,:2]/v1[:,2:3]/u[3,3]*[9/16.,1.]
  d.append([*xy.min(0),*xy.max(0)])
 d=np.array(d)
 print(id,d.min(0)[:2],d.max(0)[2:])
