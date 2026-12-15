from lens import *
names=json.load(open('sun.json'))['bones']
def eyespot(name,i,side):
 a=np.memmap(name+'.anim','f','r',offset=16,shape=(7200,88+len(names)*16))
 U=a[:,:88].reshape(7200,22,4)
 M=a[:,88:].reshape(7200,-1,4,4).transpose(0,1,3,2)[:,names.index(i+'.skull')]
 x=M@np.r_[eyes(side)[0],1.]
 v=x[:,:3]-U[:,3,:3]
 pos=U[:,4:7,:3]@v[:,:,None]
 return pos[:,:2,0]/pos[:,2:,0]*1080./U[:,3,3:4]
for j,s in enumerate(S):
 who=s[2]
 if who not in ('ze','te','ne','de','N','Z','T','D'):continue
 who=who[0].upper();side=1 if who in 'TZD' else -1
 E=eyespot('all',who,side)[cuts[j]:cuts[j+1]]
 B=eyespot('master',who,side)[cuts[j]:cuts[j+1]]
 delta=abs(E-B)
 if who and j in (1,6,47,48,49,55):print(j,who,'max error',delta.max().round(4),'max jitter',abs(np.diff(delta,axis=0)).max().round(4))
