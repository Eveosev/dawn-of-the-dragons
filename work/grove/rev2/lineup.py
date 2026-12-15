from drape import *
def still(k,ang,z,R,fov=31,roll=0,y=0,sc=None):
 a=A[k];q=V(0,y,z)
 u=camera(V(sin(ang),-cos(ang),roll)*R+q,q,fov,mask=maskOf[k],mode=2,sun=(-.56,-.73,.512),power=2.446,sc=q if sc is None else sc,extent=min(1.57,R*.655),blur=8.,exposure=.823)
 u[11]=[.55,.61,1.973,-.066]
 u[12]=[.58,-.875,1.816,.103]
 return u
if __name__=='__main__':
 fr=[]
 for k in ids:
  a=A[k];b={}
  facial(a,b,mx(),.897,0.,(.119,-.11),.163,.025,.12,.2,.011)
  for s,sd in sidePairs():moveHands(b,a,s,sd,mx(),grip=.19)
  for u in [still(k,0,a.H*.53,a.H*2.13,33),still(k,.315,a.H-.232*a.scale,1.262*a.scale,35,.01),still(k,-1.13,a.H-.269*a.scale,1.407*a.scale,38,.096),still(k,2.86,a.H-.375*a.scale,2.11*a.scale,36,.117)]:fr.append((u,b))
 save_anim('lineup',json.load(open('wardrobe.json'))['bones'],fr)
