from flight import *
seq='NAYKS'
def character(k,j=0,t=.0):
 if k=='Y':return flutter(5.36+t,True)
 a=A[k]
 pm=[.0,-.19,.151,.074][j%4]
 so,phi,tw,turn,nod,roll,look,op,brow,frown,smile,jaw,sh,x,z,d,amp,ec={
 'N':(-1,-.129,-.458,.861,-.083,-.042,(.051,.089),.832,.181,.129,-.171,.054,-.145,-.011,-.121,1.229,3.164,.929),
 'A':(1,-.181,.245,.044,-.224,-.028,(.124,.042),.818,.132,.123,.047,.058,-.214,-.027,-.152,1.248,3.077,.902),
 'K':(-1,.131,.316,-.417,-.117,-.067,(-.17,.13),.861,.155,.141,.0,.232,-.156,-.053,-.147,1.206,3.41,.976),
 'S':(1,-.321,-.282,.644,-.083,.008,(.133,.027),.861,.063,.146,-.016,.027,-.277,-.019,-.139,1.175,3.51,1.089)
 }[k]
 if j==1:roll+=.049;tw+=.106;turn-=.091
 if j==2:turn+=.117;sh+=.04
 if j==3:turn-=.041;tw-=.149;nod+=.014;op-=.07
 angle=phi+pm
 s=a.scale;v=sin(t*1.23+ord(k)*.19)
 b=basePose(k,t=t+.82,gesture={} if k=='S' else {sd:fold(a,sgn) for sgn,sd in sidePairs()},tilt=.015*v,twist=tw,turn=turn,nod=nod,roll=roll,bend=.006,look=look,op=op,brow=brow,frown=frown,smile=smile,jaw=jaw,asym=.232)
 focus=headPos(a,b,[.0,-91,-3])
 aim=headPos(a,b,[0,-27,-23])+rz(angle)@V(x,-.05,z)*s
 loc=aim+rz(angle)@V([0,-d,sh])*s
 sun=rz(angle)@V([-.843*so,.71,.82])
 u=camera(loc,aim,28.,focus=focus,mode=10,sun=sun,power=amp,sc=aim,extent=.527*s,exposure=ec,mask=maskOf[k],t=t,blur=10.4)
 u[11]=[*(focus+rz(angle)@V([-.361*so,-.531,.311])*s),.857*s]
 u[12]=[*(focus+rz(angle)@V([.26*so,-.284,.098])*s),-.149*s]
 u[20]=[ord(k)*1.524,.821,ord(k)*.169,-so]
 u[1,3]=85
 return u,b
def tests(name,target,who,ways):
 bs=json.load(open(name+'.json'))['bones']
 save_anim(target,bs,[character(k,j) for k in who for j in ways])
if __name__=='__main__':tests(sys.argv[1],sys.argv[2],sys.argv[3],list(map(int,sys.argv[4:])))
