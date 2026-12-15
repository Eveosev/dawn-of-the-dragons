from motion import *
C=['N','A','Y','K','S']
def portrait(k,j=0):
 a=A[k]
 # angle, upper torso, head, tilt, pitch, eye gaze, mouth, expression
 ang,tw,turn,roll,nod,gl,ver,op,frown,smile={'Y':(.43,.061,.329,-.083,.024,.086,.039,.913,-.192,.314),'A':(.301,-.147,.336,.036,-.06,.134,-.103,.871,.13,.077),'N':(-.58,-.136,-.275,-.029,.115,-.163,-.063,.832,.21,-.175),'K':(.59,.117,.23,.04,.039,.146,.022,.892,.092,.121),'S':(-.562,.008,-.281,-.042,.071,-.249,.023,.911,.058,.181)}[k]
 if j==1:ang*=-.606;turn=-turn*.68;gl=ang-turn-tw;nod=-.074
 if j==2:ang=turn+tw+.95;gl=.014
 b=basePose(k,t=.81,gesture={sd:fold(a,s) for s,sd in sidePairs()},turn=turn,twist=tw,bend=.03,nod=nod,roll=roll,look=(gl,ver),op=op,brow=.144 if k!='N' else .325,frown=frown,smile=smile,asym=.152)
 aim=headPos(a,b,[0,-32,-94 if k!='S' else -101])
 d=.936*a.scale if k!='S' else 1.011*a.scale
 cam=aim+rz(ang)@V([0,-d,.034*d if k in 'YN' else -.037*d])
 sun=rz(ang)@unit(V([-.81 if k in 'KAY' else .79,-.525,.534]))
 u=camera(cam,aim,30.5 if k!='S' else 28.54,sun=sun,power=2.34,focus=headPos(a,b,[0,-88,-6]),sc=aim,extent=.423*a.scale,exposure=.925,mask=maskOf[k],t=1.,mode=2,blur=13.5)
 u[11]=[*tf(mx(aim,rz(ang)),[.385 if k in 'KAY' else -.364,.325,.236]),-.749 if k=='K' else -.492 if k in 'NY' else .59]
 u[12]=[*(cam+Z*.043),-.138 if k!='K' else .166]
 return u,b
if __name__=='__main__':
 bs=json.load(open('wardrobe.json'))['bones']
 save_anim('camerahead',bs,[portrait(k,j) for j in range(2) for k in C])
