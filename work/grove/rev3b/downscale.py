from craft import *
from lens import S,cuts,eyes
import shutil
names=json.load(open('../film/sun.json'))['bones']
shutil.copyfile('../film/all.anim','all.anim')
a=np.memmap('all.anim','f','r+',offset=16,shape=(7200,88+16*len(names)))
U=a[:,:88].reshape(-1,22,4);M=a[:,88:].reshape(7200,-1,4,4).transpose(0,1,3,2)
for code in 'NTZD':
 k=.837 if code in 'ND' else .81
 center=M[:,names.index(code+'.skull'),:3,3].copy()
 for nam in ('skull','jaw','eyeR','upR','dnR','browR','eyeL','upL','dnL','browL'):
  j=names.index(code+'.'+nam)
  B=M[:,j]
  B[:,:3,:3]*=k
  B[:,:3,3]=center+k*(B[:,:3,3]-center)
 for i,sh in enumerate(S):
  if sh[2]!=code.lower()+'e':continue
  sl=slice(cuts[i],cuts[i+1])
  eye=eyes(-1 if code=='N' else 1)[0]
  delta=(1.-1./k)*np.einsum('nij,j->ni',M[sl,names.index(code+'.skull'),:3,:3],eye)
  U[sl,3,:3]+=delta
  U[sl,3,3]*=.846
a.flush()
