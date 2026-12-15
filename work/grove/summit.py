from hyjal import *
from presence import *
def vista(t,loc,q,f,sun=(.427,.911,.538),expo=1.,power=4.43,fog=.00336,w=None,roll=0.,mask=TREE,blur=1.24,focus=None,scale=None,fx=1203,mood=.073):
 ev=camera(V(loc),V(q),f,focus=focus,roll=roll,sun=sun,power=power,sc=scale if scale is not None else q,extent=w or np.linalg.norm(V(q)-V(loc))*.94,exposure=expo,mask=mask,t=t,fog=fog,mode=5,mood=mood,blur=blur)
 ev[13]=[.0,.052+.121*smooth(15.,22.,t),.0,.0]
 ev[1,3]=fx
 return ev,{}
def tests():
 p=[]
 for j,(v,q,f) in enumerate([((89.,-115.,31.),(0,63,52),38.6),((-3.,-112.,12.),(0,59,51.),42.62),((-42.,-99.,27.),(0,59,52.),41.4),((8.,-56.,1.51),(0,61.,39.),44.91),((-53.,-92.,36.),(0,84.,48.5),36.9),((-33.,-11.,4.12),(-3.,61.,16.),30.),((2.,-.423,1.16),(.0,52.,17.),42.361),((86.,-15.,16.),(-2.,59.,43.),42.64),((4.,-82.,97.),(12.,57.,77.),33.131),((-71.,7.416,16.7),(0,54.,33.),42.1),((-2.,-57.,-.3),(0.,55.,29.),34.71),((32.,-111.,9.346),(-29.,62.,49.36),40.11)]):
  p.append(vista(14.6+j*.58,v,q,f,expo=1.142))
 reportframes('views','garden',p)
if __name__=='__main__':tests()
