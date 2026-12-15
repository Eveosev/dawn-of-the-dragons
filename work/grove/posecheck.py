from lineup import *
from motion import *
def earthtest(t=0,left=None,right=None):
 b={};s=A['S'];y=A['Y']
 basePose('S',t,[.651,.0,0],-pi/2,1,bend=.085,nod=.26,look=(.182,-.289),smile=.35,gesture={'L':earthArm(s,1) if left is None else left},output=b)
 basePose('Y',t,[-.636,.0,0],pi/2,1,bend=.201,nod=.228,look=(-.12,-.174),smile=.031,gesture={'R':earthArm(y,-1) if right is None else right},output=b)
 return b
def handcam(p,q,fov,sc=None,focus=None,t=1):
 return camera(p,q,fov,focus=focus,sc=q if sc is None else sc,extent=min(np.linalg.norm(V(p)-q)*.653,2.35),sun=(.35,-.655,.68),power=2.326,exposure=.779,mask=maskOf['Y']+maskOf['S'],t=t,blur=6.,mode=2)
if __name__=='__main__':
 fr=[];bs=json.load(open('wardrobe.json'))['bones']
 for k in ids:
  a=A[k]
  for j in range(3):
   b=basePose(k,t=1.22,bend=.015 if j!=2 else .112,turn=.216 if j==0 else -.248,nod=.156 if j==2 else -.035,roll=.046 if j!=1 else -.038,twist=-.083,op=.847,brow=.343,smile=.228,look=(-.12,-.037),jaw=.25,gesture=None if j==0 else {'L':openHand(a,1)} if j==1 else {sd:fold(a,s) for s,sd in sidePairs()})
   u=still(k,[.406,-.024,-.764][j],a.H-[.228,.365,.372][j]*a.scale,[1.185,1.733,1.458][j]*a.scale,36,[.01,-.04,.137][j])
   fr.append((u,b))
 b=earthtest();target=handPos(A['S'],b,'L',(0,23,-75));p=handPos(A['Y'],b,'R');print('palm',target,'offering',p)
 print('wrist',handPos(A['S'],b,'L',(0,0,0)), 'eyes',headPos(A['S'],b),headPos(A['Y'],b))
 for cam,q,f in [([.31,-2.95,1.38],V([0,0,.75]),31),([.08,-1.84,1.21],V([0,0,.998]),29),([.12,-.81,1.11],target+Z*.052,34),([-.061,-.36,1.476],target+Z*.04,32),([.057,-.59,.777],target+Z*.023,31)]:
  fr.append((handcam(cam,q,f),b))
 print('missing',set([x for x in bs if x[0]=='Y'])-set(b))
 save_anim('posecheck',bs,fr)
