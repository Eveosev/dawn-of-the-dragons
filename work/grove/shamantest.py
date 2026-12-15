from express import *
from portfolio import shot,hero
def frames(k):
 a=A[k]
 for j,angle in enumerate([.0,.638,1.351,-.309,0.,-.426,-1.185,.256]):
  b=basePose(k,t=j+.24,nod=.127 if j==3 else -.013 if j!=7 else .02,turn=-.201 if j==5 else 0.,twist=.0,blink=1. if j==3 else 0.,op=.898,brow=.04 if j!=4 else .248,frown=.091 if j!=6 else .177,smile=.0 if j!=5 else .53,jaw=[0,.073,.0,0.,.592,.314,0.,.12][j])
  aim=headPos(a,b,[0,-49,-35 if j<5 else -103 if j<7 else -288])
  cam=aim+rz(angle)@V(0,-(1.045 if j<5 else 1.643 if j<7 else 2.582),(-.043 if j<3 else .051))
  u=camera(cam,aim,25.7 if j<5 else 29.7,mask=16,focus=headPos(a,b,[0,-99,-16]),sun=rz(angle)@V([-.785,-.63,.861]),sc=aim,extent=.66 if j<5 else 1.66,power=1.632,exposure=.962,t=1.9,mode=10,blur=8.122)
  u[11]=[*(aim+rz(angle)@V(.41,.356,.33)),1.083]
  u[12]=[*(aim+rz(angle)@V(.353,-.49,.09)),-.216]
  u[20]=[31.,.676,2.,1]
  yield u,b
 yield hero(k)
 for j in (1.24,3.09,5.21):yield shot(k,j)
def both():
 for u,b in frames('S'):
  u[0,3]=16
  yield u,b
 for u,b in frames('S'):
  u[0,3]=16+(1<<23)
  yield u,b
if __name__=='__main__':
 target=sys.argv[1];ani=sys.argv[2] if len(sys.argv)>2 else target+'cam'
 bs=json.load(open(target+'.json'))['bones'];save_anim(ani,bs,list(both()))
