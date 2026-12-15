from unit import *
from motion import A,basePose,headPos
from roundtrip import curves
def lens(q,angle,dz,near=.396,t=.0):
 a=A["S"]
 focus=headPos(a,q,[0,-124,-77])
 rot=rz(angle)
 eye=focus+rot@V(0,-near,dz)
 u=camera(eye,focus,26.99,focus,sun=rot@V([-.323,-1.,.624]),sc=focus,extent=.287,power=1.836,exposure=1.021,mask=16,blur=3.27,t=t,mode=10)
 u[11]=[*(focus+rot@V([.355,-.444,.393])),.617]
 u[12]=[*(focus+rot@V([-.413,-.186,-.037])),-.147]
 u[20]=[31.,.671,2.,1.]
 return u
def evaluate(ani='occtest'):
 poses=[]
 for j,(angle,dz) in enumerate([(0,.0),(.731,-.061),(-.659,.078)]):
  for i,h in enumerate([0.,.31,.59,.911,1.214]):
   b=basePose('S',t=.742,jaw=h,smile=.51 if j==1 else .07,pucker=.614 if j==2 else .041,spread=i*.075)
   u=lens(b,angle,dz)
   poses.append((u,b))
 w,M=curves('panels')
 for idx in [56,58,59,61,64,67,75,80,83,85]:
  bones=json.load(open('pilgrim.json'))['bones']
  poses.append((w[idx],dict(zip(bones,M[idx]))))
 reportframes(ani,'pilgrim',poses)
if __name__=='__main__':evaluate()
