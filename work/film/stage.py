from landscape import *
from movement import *
rootN=(-5.96,-.35,.0)
rootZ=(4.35,-1.04,.0)
rootT=(4.17,3.54,.0)
yawT=pi+.39
yawZ=pi-.153
scN=1.108;scT=.89;scZ=.742
def rest(t=0.):
 b=pose('N',t,rootN,scN,facing=.051,headpos=(2.714,0,5.116),headR=(.33,.047,-.0),breath=0,curl=.22)
 b.update(pose('Z',t,rootZ,scZ,facing=yawZ,headpos=(4.318,.0,.75),headR=(.044,.04,-.167),fall=1,breath=0,curl=.52,op=.31))
 b.update(pose('T',t,rootT,scT,facing=yawT,headpos=(2.838,.0,4.664),headR=(.08,-.158,.08),breath=0,curl=.25))
 return b
def mark(b,c,off=(0,0,0)):return tf(b[c+'.skull'],off)
if __name__=='__main__':
 g=Craft();peaks(g);summit(g)
 for id,mask in zip('NTZ',(4,8,16)):beast(g,id,mask)
 g.save('stage')
 b=rest();print([mark(b,id) for id in 'NTZ'])
 frames=[]
 for i,(eye,at,fov) in enumerate([((1,-21,7.),(0,0,3.173),26),((-1,-11,2.497),(-.878,1.21,2.936),36),((9,-12,7),(-4,0,4.),24),((-2,-2,1.72),(.93,-.5,.791),29),((-2.55,-2.,3.66),mark(b,'T'),25),((2,-3,3.976),mark(b,'N'),37),((-3,-42,15),(0,0,3.3),33),((-34,-14,16),(-15,20,8),44),((-30,-1.2,15),(0,0,4.21),26),((-3,-7,1.06),(.6,-.2,2.58),42)]):
  U=camera(eye,at,fov,sun=(.413,.89,.296),sc=(.0,0,3.),extent=15,power=4.56,exposure=.94,blur=3.6,fog=.016,mask=31,t=i)
  U[11]=[2.897,-1.96,1.56,5.855];frames.append((U,b))
 save_anim('show',g.bones,frames)
