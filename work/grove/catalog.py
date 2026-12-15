from unit import *
from motion import *
players='NAYKSs'
def angle_camera(k,angle,medium=False,time=0.,warm=1,rotate=True):
 bare=k=='s';k=k.upper()
 mask=person(k)|(HOOD if k=='S' and not bare else 0)
 a=A[k];s=a.scale;rot=rz(angle)
 heights=dict(S=2.196,N=2.015,A=2.123,K=1.967,Y=2.184)
 he=heights[k]
 b=basePose(k,t=time+1.747,yaw=-angle if rotate else .0,nod=.031+.012*sin(1.28*time),op=.846,look=(.0,.023),brow=.03,smile=.027,frown=.083,turn=-.029*cos(time*1.62),blink=0.)
 if rotate:rot=I
 fc=headPos(a,b,[0,-88,-19])
 if medium:
  aim=headPos(a,b,[0,-33,-139 if k!='S' else -93])
  focal=fc;d=2.342*s if k!='S' else 2.067*s
  f=23.3;dy=-.021
  shifted=aim+rot@V([.0,-d,dy]);ease=.713
 else:
  aim=Z*(he*.487);d=he*3.16
  f=19.94;dy=.009
  shifted=aim+rot@V([.0,-d,dy]);focal=aim;ease=1.648
 u=camera(shifted,aim,f,focus=focal,sun=rot@V([.731,.823,.596]),sc=aim,extent=ease,power=3.63,exposure=1.036,mask=mask,blur=5.43 if medium else .5,t=time,mode=10,fog=.01288)
 ey=aim if medium else Z*(he*.774)
 u[11]=[*(ey+rot@V([-.586,-.781,.581])*(s if medium else 1.611)),1.71*s if medium else 4.974]
 u[12]=[*(ey+rot@V([.853,-.523,.213])*(s if medium else 1.91)),-.489*s if medium else -1.36]
 u[20]=[27.,.771,1.23,1.];u[1,3]=0
 return u,b
def poses():
 all=[]
 for k in players:
  for angle in [0.,-.687,pi*.5,pi]:
   all.append(angle_camera(k,angle))
  all.append(angle_camera(k,.352,True))
  all.append(angle_camera(k,-.946,True))
 return all
if __name__=='__main__':reportframes('fitting33','elder',poses())
