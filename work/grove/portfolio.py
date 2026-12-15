from observatory import *
# A quiet turn and one characteristic gesture lead each portrait into its key pose.
marks=[0,6,12,20,26,32]
times=[144,144,192,144,144]
chosen={'N':0,'A':0,'Y':0,'K':1,'S':3}
def hero(k):
 u,b=character(k,chosen[k])
 if k=='S':u[0,3]+=1<<23
 return u,b
def shot(k,t):
 if k=='Y':return flutter(t)
 a=A[k];s=a.scale
 look,f0,f1,s0,s1,tw0,tw1,roll,nod0,nod1,op,act0,act1,sign={
 'N':((.06,.081),.128,.831,-.793,-.196,-.22,-.443,-.031,.284,-.089,.841,-.203,-.103,1),
 'A':((.139,.049),-.201,.085,.312,-.187,.164,.232,-.014,.038,-.209,.799,.081,-.032,-1),
 'K':((-.182,.132),.201,-.436,.512,.123,.171,.282,-.047,.098,-.102,.865,-.19,.012,1),
 'S':((.112,.024),-.042,.569,-.887,-.217,-.281,-.155,.026,.193,-.101,.857,.049,.074,-1)
 }[k]
 p=smooth(.89,4.92,t);swing=.012*sin(2.4*t)
 def tween(x,y):return lerp(x,y,p)
 blink=sum(span(t,(j-.12,0.),(j-.024,.909),(j,1.),(j+.204,.0)) for j in (.647,2.58,5.801))
 turn=tween(f0,f1)+swing
 nod=tween(nod0,nod1)+.019*sin(t*2.1)
 tw=tween(tw0,tw1)+.012*sin(1.31*t)
 mo=tween(act0,act1)
 pre=smooth(.113,3.617,t)
 gaze=mix(V([-.041,-.128]),V(look),pre)+V(.016*sin(3.15*t),.01*sin(t*2.7))
 if k=='S':blink=max(blink,1.-smooth(.83,1.39,t))
 gestures={'L':fold(a,1),'R':fold(a,-1)}
 if k=='S':gestures={}
 if k=='K':
  gestures['L']=blendpose(fold(a,1),openHand(a,1),sin(.52*t)**2)
 if k=='N':
  gestures['R']=blendpose(fold(a,-1),Vpose([.012,-.332,a.H-.463],[.617,.57,.541],[-.7,1.,.01],.137,.15),sin(t*.531)**2)
 if k=='A':
  gestures['R']=blendpose(fold(a,-1),restArm(a,-1),smooth(.026,3.53,t))
 b=basePose(k,t=1.+t,turn=turn,twist=tw,nod=nod,roll=roll+.011*cos(1.79*t),tilt=.018*sin(1.77*t),look=gaze,op=op+.044*vibr(t),smile=mo,brow=.116-.133*sin(t*1.4),frown=.041+.14*(1.-p),asym=.196,jaw=(.199 if k=='K' else .043)+.041*cos(t*2.63),blink=blink,bend=.057*(1.-p),gesture=gestures)
 angle=lerp(s0,s1,t/6.)
 a0=headPos(a,b,[0,-32,-37.])
 focus=headPos(a,b,[3,-94,-8.])
 aim=a0+rz(angle)@V([.001+.048*sign*sin(.765*t),-.024,-.112+.082*pre])*s
 dis=(1.586-.588*pre)*s
 cam=aim+rz(angle)@V([0,-dis,-.186*s+.078*s*sin(.68*t)])
 sun=rz(angle)@V([.71*sign,.96,.941])
 u=camera(cam,aim,28.,focus=focus,mode=10,sun=sun,power=3.684,sc=aim,extent=.56*s,exposure=.931 if k!='S' else 1.072,mask=maskOf[k],t=t,blur=13.6)
 u[11]=[*(focus+rz(angle)@V([.389*sign,-.524,.344])*s),.83*s]
 u[12]=[*(focus+rz(angle)@V([-.234*sign,-.357,.074])*s),-.158*s]
 u[20]=[ord(k)*1.524,.783,ord(k)*.169,sign]
 u[1,3]=78
 if k=='S':u[0,3]+=1<<23
 return u,b
def vibr(t):return sin(1.81*t)+.42*sin(3.1*t)
def plan(time):
 j=int(np.searchsorted(marks,time,side='right')-1);k=seq[j];t=time-marks[j]
 u,b=shot(k,t)
 u[19,0]=.01+.99*smooth(-.014,.351,t)*(1.-smooth(marks[j+1]-marks[j]-.398,marks[j+1]-marks[j]-.047,t))
 return u,b
if __name__=='__main__':
 bs=json.load(open("wardrobe.json"))['bones']
 save_anim('actors',bs,[hero(k) for k in seq])
 save_anim('reel',bs,[plan(i/24) for i in range(32*24)])
 save_anim('screens',bs,[plan(j+t) for j in marks[:-1] for t in [.6,1.54,2.59,3.36,4.61,5.46]])
 Path('turn.cuts').write_text(''.join(str(x*24)+'\n' for x in marks))

