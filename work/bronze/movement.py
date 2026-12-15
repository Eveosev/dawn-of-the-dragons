from dragon_body import *
from act import face,camera,save_anim
def turn(a,b):
 a=unit(a);b=unit(b);v=np.cross(a,b);c=a@b
 if c<-.9999:return axis(triad(a)[:,1],pi)
 x,y,z=v;K=V([[0,-z,y],[z,0,-x],[-y,x,0]])
 return I+K+(K@K)/(1+c)
def fit(a,z,b,w):
 A=z-a;B=w-b;R=turn(A,B)*(np.linalg.norm(B)/np.linalg.norm(A))
 return mx(b-R@a,R)
def wings(b,label,s,body,t,fold,beat,tip,fallen=0,low=False):
 S=V(1,s,1);l=label+'.wing'+('L' if s==1 else 'R')
 sh=shoulder*S;el=elbow*S;wr=wrist*S
 wopen=rx(beat*s)
 E0=sh+wopen@(el-sh)
 W0=E0+rx((.866*beat+.198*tip)*s)@(wr-el)
 wt=rx((.624*beat+.533*tip)*s)@ry(.085*beat)
 T0=W0+(tips*S-wr)@wt.T
 E1=V(-1.07,s*1.267,3.155);W1=V(.363,s*1.309,5.492)
 T1=V([[-4.67,1.53,4.11],[-4.758,1.93,3.531],[-4.78,2.11,2.956],[-4.55,2.16,2.24],[-4.088,1.95,1.658],[-3.211,1.39,1.46],[-1.79,.936,2.201]])*S
 if fallen:
  es=V(-1.24,1.5,2.96)*S
  ws=V(-.175,3.024,3.32)*S
  ts=V([[-4.537,5.97,1.858],[-4.726,5.03,1.514],[-5.141,4.29,1.385],[-5.39,3.448,1.196],[-4.695,2.703,1.139],[-3.875,1.939,1.372],[-1.81,.836,2.243]])*S
  E1,W1,T1=[lerp(a,v,fallen) for a,v in [(E1,es),(W1,ws),(T1,ts)]]
 # arc during the braking stroke
 E=lerp(E0,E1,fold); W=lerp(W0,W1,fold)
 W[2]+=.92*sin(pi*fold)
 T=lerp(T0,T1,fold);T[:,2]+=1.23*sin(pi*fold)
 T[:,1]+=s*.79*sin(pi*fold)
 b[l+'0']=body@fit(sh,el,sh,E)
 b[l+'1']=body@fit(el,wr,E,W)
 rays=[]
 for j in range(7):
  R=fit(wr,tips[j]*S,W,T[j])
  b[l+str(2+j)]=body@R;rays.append(R)
 if low:return
 for j in range(6):
  for f in range(12):
   b[l+'web%d_%d'%(j,f)]=body@lerp(rays[j],rays[j+1],f/11.)
def pose(id,t,root=(0,0,0),scale=1,facing=0,headpos=(2.47,0,5.55),headR=(.03,0.,0.),jaw=.014,op=.72,glance=-.11,dip=0,feeling=0,air=0,fold=.982,beat=.06,tip=.0,wave=0,bank=0,pitch=0,fall=0,flinch=0,breath=1.,curl=0.,step=0,cycle=None,restsize=False):
 b={};prefix=id+'.'
 h=V(headpos);p,y,r=headR
 R=rz(facing)@ry(pitch)@rx(bank)
 A=mx(root,R,scale)
 b[prefix+'root']=A
 # rib motion
 B=mx([.0,0,-1.126*fall+.061*breath-.154*flinch],ry(-.024*breath+.044*flinch)@rx(.074*fall))
 b[prefix+'chest']=A@B
 rot=rz(y)@ry(p)@rx(r);H=mx(h,rot,.887 if id in "ND" else .855)
 face(b,id,A@H if restsize else A@H@mx(s=.837 if id in 'ND' else .81),jaw,op,glance,dip,feeling)
 # continuous cervical spine
 a=tf(B,[1.019,0,2.602]);d=tf(H,[-.587,0,.068])
 hc=d[2]-a[2]
 lift=min(1,max(0,hc/2.59))
 cc=a+V(1.462-.269*fall-.286*air, .22*h[1],.102+1.635*lift+.31*air)
 dd=d-rot@V(.876,0,.0)+V(-.053,-.167*h[1],-.978*lift+.457*fall)
 u=np.linspace(0,1,neckN)[:,None]
 P=a*(1-u)**3+3*cc*(1-u)**2*u+3*dd*u**2*(1-u)+d*u**3
 P[:,1]+=(np.sin(u[:,0]*pi))*.077*wave
 Q=unit(np.gradient(P,axis=0));Q[-1]=rot[:,0]
 def chain(P,Q,name,size,roll):
  # parallel-transport lateral tangent
  YY=unit(np.cross(np.broadcast_to(Z,Q.shape),Q))
  for j in range(len(P)):
   if name=='neck' and Q[j,0]<.58:YY[j]=unit(lerp(unit(Y-Q[j]*Q[j,1]),YY[j],smooth(.089,.58,Q[j,0])))
  A1=np.stack([Q,YY,np.cross(Q,YY)],2)
  for j in range(len(P)):
   x=j/(len(P)-1);r=A1[j]@rx(roll*x)
   b[prefix+name+str(j)]=A@mx(P[j]-r[:,0]*(size*x),r)
 chain(P,Q,'neck',3.56,r)
 # tail follows inertia
 P=[tf(B,[-1.98,0,2.421])]
 u=np.linspace(0,1,tailN)
 for i,x in enumerate(u[1:]):
  a=pi+(.51+1.62*curl)*x+(.12+.31*air)*sin((t*1.36 if cycle is None else cycle)-5.*x)*x+.096*wave
  drop=(.655*sin(pi*min(1,x*1.402))+.08-.253*x)*(1.-air)*(1-.62*fall)+air*(.23-.368*sin(4.4*x-(t*1.77 if cycle is None else cycle)))
  P.append(P[-1]+V(cos(a)*cos(drop),sin(a)*cos(drop),-sin(drop))*(7.72/(tailN-1)))
 P=V(P);P[:,2]=np.maximum(P[:,2],.23-.09*u)
 chain(P,unit(np.gradient(P,axis=0)),'tail',7.72,.065*wave)
 for s,side in [(-1,'R'),(1,'L')]:
  S=V(1,s,1)
  for key,start in legs.items():
   label=prefix+key+side
   p0=start*S;P=p0.copy();P[0]=tf(B,p0[0])
   P[1]=tf(B,P[1])*.65+P[1]*.35;P[1,1]+=s*.083*breath
   if key=='fore':
    fly=V([[0,0,0],[-.057,1.125,1.992],[.636,1.27,1.222],[.427,1.205,.98]])*S
    rest=V([[0,0,0],[1.374,1.65,.655],[2.618,1.436,.337],[2.935,1.476,.206]])*S
    P[1]+=[flow if (flow:=step*s) else 0,.0,-.22*flinch]
    P[2:]+=V(step*s,.0,0.)
   else:
    fly=V([[0,0,0],[-1.639,.962,1.163],[-2.727,1.03,1.297],[-3.143,.927,1.346]])*S
    rest=V([[0,0,0],[-1.202,1.558,.502],[-2.514,1.582,.354],[-2.144,1.721,.212]])*S
   P[1:]=lerp(lerp(P[1:],fly[1:],air),rest[1:],fall)
   for j in range(3):b[label+str(j)]=A@fit(p0[j],p0[j+1],P[j],P[j+1])
   RR=ry(air*(1.696 if key=='fore' else 2.982))@rz(s*(.088+fall*.166))
   b[label+'3']=A@mx(P[3]-RR@p0[3],RR)
  wings(b,id,s,A@B,t,fold,beat+wave*s*.035,tip,fall*(.98 if s>0 else .54))
 return b
if __name__=='__main__':
 bs=json.load(open('first.json'))['bones'];frames=[]
 for i,(eye,at,fov) in enumerate([((7,-15,5),(-.43,0,3.4),31),((10,-5,3.1),(1,0,3.25),43),((0,-7,5.4),(2.1,0,5.452),33),((9,-16,8),(-1,0,1.6),20),((9,-15,6),(-.81,0,3.21),45),((18,3,8),(-1.,0,3.4),39),((-6,-12,8),(-1,0,3),49)]):
  b=pose('N',i,headpos=(4.95,0,2.913) if i>=4 else (4.318,0,.741) if i==3 else (2.711,0,5.46),headR=(.083,-.167,-.074),air=1 if i>=4 else 0,fold=.0 if i>=4 else .962,beat=sin(i*1.43)*.806,fall=1. if i==3 else 0,breath=0)
  frames.append((camera(eye,at,fov,sun=(.36,.8,.64),power=4.8,sc=(0,0,2),extent=11.5,blur=1.,fog=.01),b))
 save_anim('pose',bs,frames)
