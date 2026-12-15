from forest import *
from posecheck import earthtest
from motion import *
from flight import flutter
def frame(k,ang,dist,q,focus,mask,b,j,t=190.24,add=.0,slope=.0,expo=1.,power=4.81,scale=1.,glint=True):
 eye=q+rz(ang)@V(0,-dist,slope)
 L=unit(V([.652,.764,.717]));s=.921 if k=='S' else .76
 e=s*scale
 u=camera(eye,q,30.7,focus=focus,sc=q,extent=min(5.,dist*.734+.147),sun=L,power=power,exposure=expo*1.082,mask=mask|GLADE,t=t,fog=.095,mode=7,blur=14.6/max(.91,dist*.64))
 u[20]=[.0,.846,1.,1]
 u[1,3]=1336
 if k is not None:
  r=rz(ang)
  a=1 if k=='Y' else -1
  u[11]=[*(focus+r@V([a*.416,-.498,.382])),1.044*e]
  u[12]=[*(focus+r@V([-a*.284,-.276,.099])),-.226*e]
 else:
  u[11]=[-.71,-.891,1.667,2.618]
  u[12]=[1.417,-.842,1.129,-.579]
 return u,b
def study():
 b=earthtest();m=HOOD|16|1
 for j,c in enumerate([(0,4.86,.62,1.54),(.261,3.36,.78,.116),(-.55,2.344,1.121,.24),(.345,2.224,1.14,-.073),(.24,1.331,.934,.037),(.039,.553,.899,.127),(-.11,.638,.923,.572),(0.,8.38,1.212,2.83)]):
  a,d,h,r=c;p=V(0,-.021,h)
  yield frame(None,a,d,p,p,m,b,j,slope=r)
 for k in 'SY':
  s=1 if k=='S' else -1
  a=A[k]
  f=headPos(a,b,[0,-97,-4]);q=headPos(a,b,[0,-49,-62])
  for j in range(5):
   ang=s*[-.688,-.97,-.432,-1.29,-.764][j]
   dist=[1.39,.974,1.74,1.131,1.17][j]
   yield frame(k,ang,dist,q-X*s*.044,f,maskOf[k]|(HOOD if k=='S' else 0),b,j,slope=[.03,.047,-.181,.092,-.064][j])
 for t0 in [1.1,4.1,6.78]:
  u,b=flutter(t0)
  u[0,3]+=GLADE;u[1,1]=7;u[9,3]=.067;u[1,0]=t0+171.;u[1,3]=1481
  yield u,b
 for j in range(4):
  a=A['S']
  b=basePose('S',t=190.+j,pos=[.651,0,0],yaw=-1.57,seat=1 if j<3 else 0,nod=[.154,-.179,.073,.017][j],blink=1 if j==0 else .0,look=(.12,.123),turn=.092,smile=.151,jaw=[.0,.234,.362,.09][j])
  q=headPos(a,b,[0,-32,-116])
  f=headPos(a,b,[0,-95,0])
  yield frame('S',-1.014+.104*j,1.475,q,f,16|HOOD,b,j,slope=-.083)
if __name__=='__main__':reportframes('forestB','glade2',list(study()))
