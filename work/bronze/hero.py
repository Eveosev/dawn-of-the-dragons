from stage import *
from epochs import *
g=Craft();peaks(g);summit(g);beast(g,'N',4);beast(g,'T',8);beast(g,'Z',16);g.save('royal')
bs=rest(22.48);frames=[]
for i,(p,at,v) in enumerate([((1.2,-9.4,4.15),(-3.311,-.21,6.228),30.8),((.52,-6.726,4.822),(-2.936,-.127,5.63),27),((.186,-24.8,6.827),(-.57,0,3.971),24),((-.63,-3.691,3.942),mark(bs,'T')+V(.172,0,.207),27),((.48,-4.666,1.318),mark(bs,'Z')+V(.1,0,.264),26)]):
 U=camera(p,at,v,sun=(.155,.96,.329),sc=(-1.,0,3.),extent=12.,power=5.66,exposure=.956,blur=7.,fog=.0108,mask=31,t=68.)
 U[1,3]=6800;U[11]=[3.442,-2.32,1.32,4.66];U[12]=[-.87,-2.043,4.66,2.751];U[14]=[3.43,-2.11,.963,.511];U[17]=[*mark(bs,'Z'),0];U[18]=[*rootN,0];frames.append((U,bs))
save_anim('royal',g.bones,frames)
