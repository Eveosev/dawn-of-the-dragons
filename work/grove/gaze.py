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
 turn=[.214,.23,.273,.185][j]
 op=[.59,.5,.631,.69][j]
 nod=[.101,.136,.136,.142][j]
 roll=[.174,.213,.192,.20][j]
 look=[(.187,-.048),(.173,-.034),(.19,-.09),(.17,-.089)][j]
 arm=Vpose([.163,-.238,h-.236],[-.034,.021,.961],[-.921,.113,-.126],.109,.284)
 fingers=(.246,.31,.555,.686,.812)
 b=basePose(k,t=t,gesture={'L':arm},special={'L':fingers},tilt=.081,turn=turn,roll=roll,twist=.173,bend=.014,nod=nod,look=look,op=op,brow=-.113,frown=-.03,smile=.306,asym=.194,jaw=.239)
 c=insect(b)+V([-.003,-.001,-.006]);b['glow.root']=mx(c,rz(-.811)@ry(.313))
 for s,sd in sidePairs():b['glow.'+sd]=b['glow.root']@mx(rot=rz(s*.43))
 u=photo(b,t,c,angle=[-.198,-.131,-.174][pose],h=[.007,.083,-.066][pose],d=[1.301,1.413,1.361][pose],x=.018,z=-.101)
 return u,b
if __name__=='__main__':
 save_anim('gaze',json.load(open('wisps.json'))['bones'],[play(j) for j in range(12)])
