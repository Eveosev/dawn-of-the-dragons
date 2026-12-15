from observatory import *
def reps(k,j):
 a=A[k];fr=.075*j
 jaw=[.681,.0,.413,.34][j]
 q=[.974,.876,1.,.886][j]
 twist=[.054,-.273,.25,.218][j]
 turn=[-.372,.466,.161,-.601][j]
 b=basePose(k,t=.26+j,tilt=.016,twist=twist,turn=turn,nod=[-.056,.177,.042,-.061][j],roll=.048 if j<2 else -.039,op=q,brow=[.217,.068,.364,.0][j],jaw=jaw,smile=.512 if j==0 else -.044,frown=.186 if j==3 else .04,blink=1. if j==1 else .0,pucker=.719 if j==2 else .0,gesture={'L':openHand(a,1)} if j==3 else None)
 angle=[.59,-.135,.05,-1.681][j]
 loc=headPos(a,b,[0,-73,-33])
 aim=loc+Z*[-.083,-.029,-.021,-.052][j]
 p=aim+rz(angle)@V(0,-(.831 if j!=3 else 1.717),.043)*a.scale
 u=camera(p,aim,31,focus=loc,sun=rz(angle)@V(.651,-.82,1.046),power=1.71,sc=aim,extent=.52*a.scale,mask=maskOf[k],mode=10,exposure=.797,t=.83,blur=9.71)
 u[11]=[*(loc+Y*.318+Z*.18-X*.368),.782]
 u[12]=[*(loc-Y*.34-X*.276),-.172]
 u[20]=[5.,.75,2.,-1.]
 return u,b
if __name__=='__main__':
 name=sys.argv[1];bs=json.load(open(name+'.json'))['bones']
 save_anim('derma',bs,[reps(k,j) for k in sys.argv[2] for j in range(4)])

