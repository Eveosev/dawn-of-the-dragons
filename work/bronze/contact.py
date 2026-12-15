import numpy as np, json,sys
def check(name,anim,frames):
 g=json.load(open(name+'.json'));keys=g['bones']
 vv=np.memmap(name+'.mesh','f','r',offset=16*(len(g['groups'])+1),shape=(g['n'],16))
 n=np.memmap(anim+'.anim','i4','r',shape=(4,))[0];a=np.memmap(anim+'.anim','f','r',offset=16,shape=(n,88+16*len(keys)))
 M=a[:,88:].reshape(-1,len(keys),4,4).transpose(0,1,3,2)
 lo={k:vv[vv[:,3]==keys.index('N.'+k),:3] for k in ('foreL3','foreR3','hindL3','hindR3')}
 for i in frames:
  print(name,i,[(k,round(float((P@M[i,keys.index('N.'+k),2,:3]+M[i,keys.index('N.'+k),2,3]).min()),4)) for k,P in lo.items()])
check('sun','all',[1225,1230,1236,1241,1250,1335,1500,1864]);check('design','turn',[0,90,180])
