from pathlib import Path
import numpy as np,struct,json
m=json.load(open('stage.json'))
with open('master.mesh','rb') as p:n,t,b,g=struct.unpack('4I',p.read(16))
v=np.memmap('master.mesh','f','r',offset=16*(1+g),shape=(n,24))
f=np.memmap('master.mesh','i','r',offset=16*(1+g)+v.nbytes,shape=(t,3))
with open('master.anim','rb') as p:fn,b1,u,zero=struct.unpack('4I',p.read(16))
assert b1==b and fn==7200 and n==m['n'] and t==m['tri']
p=np.memmap('master.anim','f','r',offset=16,shape=(fn,88+16*b))
M=p[:,88:].reshape(fn,b,4,4).transpose(0,1,3,2)
tags=p[:,3].astype('i')
def group(k):
 i=next(i for i,r in enumerate(m['groups']) if r[0]=='S · 萨尔 / '+k)
 st,ft=m['groups'][i][2:];end,ft1=m['groups'][i+1][2:]
 return v[st:end],f[ft:ft1]-st,m['groups'][i][1]
def bone(k):return m['bones'].index('S.'+k)
face,_,mask=group('面部')
hood,cloth,hmask=group('仪式兜帽')
active=np.flatnonzero(tags&mask);hactive=np.flatnonzero(tags&hmask)
print('active',len(active),'hood',len(hactive),flush=True)
assert set(hactive)==set(active)
g=np.flatnonzero(face[:,7]==27)
teeth=[face[f] for f in np.split(g,np.flatnonzero(np.diff(g)>1)+1) if len(f)>2000]
assert len(teeth)==4
for q in teeth:
 assert np.all(q[:,16]==bone('jaw')) and np.all(q[:,20]==1.)
pts=np.array([np.r_[q[q[:,2].argmax(),:3],1.] for q in teeth])
relative=np.linalg.inv(M[active,bone('head')])@M[active,bone('jaw')]
projected=(relative@pts.T)[:,:3,:]
distance=np.linalg.norm(projected[:,:,0]-projected[:,:,2],axis=1)
res=abs(distance-np.linalg.norm(pts[0,:3]-pts[2,:3])).max()
assert res<.000005
movement=np.linalg.norm(projected[:,:,0]-pts[0,:3],axis=1)
print('tusks',list(map(len,teeth)), 'max spread error (mm)',res*1000.,'max excursion (mm)',movement.max()*1000.,'frame',active[int(movement.argmax())]+1,flush=True)
# Largest angles at the upper and lower seams of the hood guide shot checks.
bneck,bhead,bchest=map(bone,['neck','head','chest'])
q=np.linalg.inv(M[active,bchest])@M[active,bhead]
angles=np.rad2deg(np.arccos(np.clip((np.trace(q[:,:3,:3],axis1=1,axis2=2)-1.)*.5,-1.,1.)))
s=json.load(open('review.json'))['shots']
grouped=[]
for shot in s:
 a,b=shot['frame'],shot['last']
 j=np.flatnonzero((active+1>=a)&(active+1<=b))
 if len(j)==0:continue
 j1=j[movement[j].argmax()];j2=j[angles[j].argmax()]
 grouped.append([shot['id'],int(active[j1]+1),round(float(movement[j1]*1000),2),int(active[j2]+1),round(float(angles[j2]),2)])
print('jaw extremes',sorted(grouped,key=lambda x:-x[2])[:6],flush=True)
print('cowl extremes',sorted(grouped,key=lambda x:-x[4])[:6],flush=True)
Path('S_extremes.json').write_text(json.dumps(grouped))
# Check bound fabric in the rest space of the torso, ignoring any degenerate duplicate seams.
e=np.unique(np.sort(cloth[:,[0,1,1,2,2,0]].reshape(-1,2),axis=1),axis=0)
o=np.linalg.norm(hood[e[:,1],:3]-hood[e[:,0],:3],axis=-1)
e=e[o>.0008];o=o[o>.0008]
F=hood[:,:3];P=np.ones((len(F),4));P[:,:3]=F
fh=[x for x in set(hood[:,16:20][hood[:,20:24]>0].astype('i'))]
weight=np.stack([((hood[:,16:20]==i)*hood[:,20:24]).sum(1) for i in fh],1)
assert abs(weight.sum(1)-1.).max()<.00001
test=set([int(i) for x in grouped for i in (x[1]-1,x[3]-1)])
test.update(active[::17].tolist())
counts=[]
for t in sorted(test):
 pts=sum((P@M[t,i,:3,:].T)*w[:,None] for i,w in zip(fh,weight.T))
 d2=np.linalg.norm(pts[e[:,1]]-pts[e[:,0]],axis=-1)/o
 assert np.isfinite(d2).all()
 s0,s1=np.percentile(d2,[.01,99.99])
 counts.append([int(t+1),round(s0,3),round(s1,3)])
print('max stretch & compression',min(counts,key=lambda x:x[1]),max(counts,key=lambda x:x[2]),'in',len(counts),'poses',flush=True)

