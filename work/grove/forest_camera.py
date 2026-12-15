from presence import *
from offering import clods,hand_matrix
# Forest coverage from the south, preserving the two-person axis.
def lightGlade(b,t,mask,eye,q,foc,fov,kind='',blur=13,expo=1.,sun=None,tilt=0.,fill=1.,range0=None,particles=1861):
 d=np.linalg.norm(eye-q);direction=unit(q-eye)
 right=unit(np.cross(direction,Z));L=V(sun if sun is not None else [.652,.764,.717])
 mask|=GLADE
 if mask&16:mask|=HOOD
 if 224.274<=t<=277.68 and mask&17:
  mask|=SOIL;clods(b,t)
 span=range0 or min(5.96,d*.74+.086)
 u=camera(eye,q,fov,focus=foc,roll=tilt,sc=q,extent=span,sun=L,power=4.724,exposure=expo*1.037,mask=mask,t=t,fog=.098,mode=7,blur=blur)
 u[20]=[.0,.824,1.,1]
 u[1,3]=particles
 if mask&SOIL:u[15]=[*(palm(b,'S')+Z*.012),smooth(229.69,230.266,t)]
 if 187.637<t<190.184 and 'Y.hand.R' in b:u[16]=[*(palm(b,'Y')-Y*.016+X*.027),hold(t,187.604,188.126,189.36,189.962)]
 if kind=='Y':u[6,3]*=.89
 if kind=='hands':u[20,3]=0.
 if kind in ['Y','S']:
  fac=1.02 if kind=='S' else .735
  sig=1. if kind=='Y' else -1.
  f=headPos(A[kind],b,[0,-82,-13])
  u[11]=[*(f+right*sig*.389-direction*.586+Z*.415),1.141*fac*fill]
  u[12]=[*(f-right*sig*.323-direction*.317+Z*.148),-.211*fac*fill]
 elif kind=='hands':
  u[11]=[*(q+right*.293-direction*.391+Z*.34),.812*fill]
  u[12]=[*(q-right*.349-direction*.424+Z*.079),-.286*fill]
 else:
  u[11]=[-.523,-.982,1.731,2.12*fill]
  u[12]=[1.114,-.739,1.39,-.524*fill]
 return u,b
def sea(k,a,d,x=0,z=0):return V([x,0,z])+rz(a)@V([0,-d,0])
def principal(b,t,k,ang,d,h=-.083,pan=.074,rise=.0,fov=29.3,both=False,tilt=.0,light=1.,expo=1.,blur=13.6,extra=None):
 a=A[k]
 right=rz(ang)@X
 ln=headPos(a,b,[0,-52,-49])
 eye=headPos(a,b,([-11,-91,-1] if k=='S' else [13,-91,-1]))
 aim=ln+Z*(h+.051)+right*pan
 if extra is not None:aim+=V(extra)
 loc=aim+rz(ang)@V(0,-d,rise)
 return lightGlade(b,t,17 if both else maskOf[k],loc,aim,eye,fov,k,blur,expo,tilt=tilt,fill=light,range0=max(.452,min(1.898,d*.57)))
def wide(b,t,ang,d,q,rise,fov=31.5,mask=17,expo=1.,light=1.,tilt=.0,blur=8.,foc=None,kind=''):
 q=V(q);loc=q+rz(ang)@V(0,-d,rise)
 return lightGlade(b,t,mask,loc,q,V(foc) if foc is not None else q,fov,kind,blur,expo,tilt=tilt,fill=light)
def detail(b,t,ang,d,q,rise,fov=29.,expo=.94,light=1.,tilt=.0,blur=7.,foc=None,mask=17):
 return wide(b,t,ang,d,q,rise,fov,mask,expo,light,tilt,blur,foc,'hands')
def single(t,k,ang,d,h,pan,rise):
 b=duet(t);return principal(b,t,k,ang,d,h,pan,rise)
def shooting():
 for i,t in enumerate([180.41,182.1,184.116,186.,187.648,188.432,189.392,190.104,191.57,194.58,198.23,201.62,205.464,217.446,222.08,226.468,228.646,229.815,231.41,234.79,242.376,249.111,254.716,259.82,266.136,270.116,274.113]):
  b=duet(t);q=[-.536 if t<184.2 else .22 if t<190.5 else .0,-.049,1.228 if t<190.5 else 1.586 if t<199.38 else 1.024]
  d=3.56 if t<184.6 else 2.75 if t<190.5 else 2.973 if t<200. else 2.83
  yield wide(b,t,[.0,-.331,.307,-.6,.621][i%5],d,q,.152)
 for t in [187.463,188.677,189.334,190.36]:
  b=duet(t);p=tr(b['S.arm.L'],A['S'].arms['L'][0])+V([-.045,-.14,-.053])
  yield detail(b,t,-.494,.689,p,.114,blur=8.5)
 for t in [228.47,229.16,229.615,229.936,230.115,230.294,230.64,231.48]:
  b=duet(t);p=palm(b,'S');q=palm(b,'Y')
  yield detail(b,t,-.049,.596,[0,-.217,.933],.139,29.5,.94,1.,-.042,4.166,foc=p+Z*.066)
 for t in [231.171,233.61,249.436,253.19,265.32,266.468,268.91]:
  b=duet(t);p=palm(b,'S')
  yield detail(b,t,-.19,.524,p,.298,29.,.959,1.,-.034,8.)
 for t in [184.43,188.314,189.16,189.68,190.91,191.87,193.343,194.653,197.242,201.474,217.971,235.891,253.91,255.176,260.973,268.34,273.15]:
  yield single(t,'S',-.863,1.341,-.134,-.116,-.052)
 for t in [182.443,188.586,192.089,197.93,199.138,207.142,221.69,225.788,229.04,231.728,239.872,246.05,249.951,257.93,265.638,272.58,277.22]:
  yield single(t,'Y',.876,1.171,-.092,.124,.014)
if __name__=='__main__':reportframes('blockingB','glade3',list(shooting()))
