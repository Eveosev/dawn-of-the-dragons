from shamantest import *
from unit import HOOD
def look(t,hood):
 a=A['S'];s=a.scale
 angle=[.281,.463,.226,.542,-.127,-.341,-.21,-.27][t]
 b=basePose('S',t=1.944,turn= -.133 if t <4 else .209,twist=.079 if t<4 else -.104,nod=.006-(t%3)*.023,roll=.017 if t<4 else -.023,brow=.119,frown=.09,blink=0.,look=(.041 if t<4 else -.048,.016),op=.867,smile=-.004,jaw=.097,asym=.207)
 aim=headPos(a,b,[0,-52,-82 if t%2==0 else -109])
 cam=aim+rz(angle)@V(0,-1.36*s if t%2 else -1.142*s,-[.024,.077,.163,.22,.0,.079,.16,.13][t]*s)
 sign=1 if t<4 else -1;focus=headPos(a,b,[0,-91,-9])
 sun=rz(angle)@V([sign*.81,.784,.724])
 u=camera(cam,aim,26.76,mask=16+(HOOD if hood else 0),focus=focus,sun=sun,sc=focus,extent=.621*s,power=3.87,exposure=1.016,t=.41,mode=10,blur=12.92)
 u[11]=[*(focus+rz(angle)@V(-sign*.396,-.495,.314)*s),1.196*s]
 u[12]=[*(focus+rz(angle)@V(sign*.239,-.396,.086)*s),-.221*s]
 u[20]=[29.,.834,2.,sign];u[1,3]=63
 return u,b
if __name__=='__main__':
 bs=json.load(open('wardrobe.json'))['bones'];save_anim('vow',bs,[look(t,hood) for hood in [0,1] for t in range(8)])
