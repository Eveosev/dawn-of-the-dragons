from motion import *
def portrait(k,j=0,t=.0):
 a=A[k];w=sin(t*1.74)
 side,rel,tw,turn,nod,roll,x,y,op,frown,mouth,lit={'Y':(1,-.356,.126,.269,.157,-.113,.147,-.161,.793,-.312,.076,.833),'A':(-1,-.331,.05,.262,-.117,.071,.282,.049,.944,.226,-.081,.936),'N':(-1,-.446,-.201,.214,.094,.061,.036,.042,.946,.034,-.224,.837),'K':(1,.279,.263,-.199,-.023,.066,-.122,.139,.952,.216,.033,.286),'S':(1,.294,-.242,.081,.102,.028,-.176,-.09,.952,.135,.127,.917)}[k]
 if j==1:
  rel*=-.79
  x*=-.474;nod+=.077 if k!='Y' else -.117;frown-=.188
  side*=-1
 if j==2:
  rel*=1.316;tw=-tw;op+=.067;turn*=1.71
 if j==3:
  rel=-rel*2;side*=-1;tw*=.531
 angle=tw+turn+rel
 b=basePose(k,t=t+.433,gesture={sd:fold(a,s) for s,sd in sidePairs()},turn=turn,twist=tw,bend=.044,nod=nod,roll=roll,look=(x,y),op=op,brow=.17 if k!='N' else .447,frown=frown,smile=mouth,asym=.285,jaw=.139 if k in 'KY' else .033)
 aim=headPos(a,b,[0,-34,-62. if k=='Y' else -89 if k=='A' else -123 if k=='N' else -121 if k=='K' else -113])
 aim[0]*=.74;aim[1]*=.71
 if k in 'NA':aim-=.027*rz(angle)@X
 d=(1.028 if k=='Y' else .976 if k=='S' else 1.003)*a.scale*(.94 if j<2 else 1.072)
 cam=aim+rz(angle)@V([0,-d,.062*d if k in 'Y' else -.041*d if k=='K' else -.085*d])
 sun=rz(angle)@unit(V([-.69*side,-.451,.527 if k!='S' else .346]))
 u=camera(cam,aim,30 if k!='S' else 29.,sun=sun,power=1.962,focus=headPos(a,b,[0,-91,-6]),sc=aim,extent=.437*a.scale,exposure=.944,mask=maskOf[k],t=1.,mode=10,blur=14.1)
 u[11]=[*(aim+rz(angle)@V([.359*side,.315,.236])),.992 if k!='K' else -.603]
 u[12]=[*(aim+rz(angle)@V([side*.17,-.444,.153])),-.124 if k in 'YAN' else .145]
 u[20]=[ord(k)*.93,lit,ord(k)*.85,side]
 return u,b
seq='NAYKS'
if __name__=='__main__':
 bs=json.load(open('wardrobe.json'))['bones']
 save_anim('glimpse',bs,[portrait(k,j) for j in range(4) for k in seq])
