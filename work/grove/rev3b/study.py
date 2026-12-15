from solo import *
def photo(b,t,c,angle=-.211,aperture=9.8,h=.012,z=-.103,d=1.381,x=.015,sun=(.78,.882,.93),br=.857):
 a=A['Y']
 aim=headPos(a,b,[0,-53,-34])+Z*z+V(x,-.029,.004)
 focus=headPos(a,b,[0,-91,-5])
 cam=aim+rz(angle)@V([.0,-d,h])
 u=camera(cam,aim,28.75,focus=focus,mode=10,sun=sun,power=4.71,sc=aim,extent=.507,exposure=br,mask=32769,t=t,blur=aperture)
 u[11]=[*(focus+V([.295,-.496,.416])),.653]
 u[12]=[*(focus+V([-.151,-.312,.079])),-.186]
 u[20]=[24.,.814,4.,1.]
 u[17]=[*c,1.13]
 return u
def play(i=0,t=0):
 k='Y';a=A[k];h=a.H
 pose=i//4; j=i%4
 turn=[.363,.335,.423,.375][j]
 op=[.821,.693,.721,.768][j]
 nod=[.135,.109,.091,.073][j]
 roll=[.187,.152,.133,.14][j]
 look=[(.211,-.10),(.167,-.121),(.182,-.158),(.193,-.171)][j]
 arm=Vpose([.157,-.298,h-.263],[.021,.031,.961],[-.921,.206,-.105],.109,.284)
 fingers=(.246,.31,.555,.686,.812)
 b=basePose(k,t=t,gesture={'L':arm},special={'L':fingers},tilt=.028,turn=turn,roll=roll,twist=.011,bend=.014,nod=nod,look=look,op=op,brow=.027,frown=-.03,smile=.191,asym=.194,jaw=.126)
 c=insect(b)+V([-.003,-.001,-.006]);b['glow.root']=mx(c,rz(-.811)@ry(.313))
 for s,sd in sidePairs():b['glow.'+sd]=b['glow.root']@mx(rot=rz(s*.43))
 u=photo(b,t,c,angle=[-.244,-.142,-.284][pose],h=[.045,.003,-.073][pose],d=[1.343,1.439,1.502][pose],x=.027,z=-.092)
 return u,b
if __name__=='__main__':
 save_anim('study',json.load(open('wisps.json'))['bones'],[play(j) for j in range(12)])
