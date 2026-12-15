from motion import *
def insect(b,k='Y'):
 a=A[k];P=fingerbase(a,1,'L')
 return tf(b[k+'.index2.L'],P[1,3])+V([-.003,-.001,.019])
def poseY(t=0.,i=0):
 a=A['Y'];scl=a.scale;u=V([0,0,a.H])
 T=sin(t*2.13);h=a.H
 arm=Vpose([.194,-.278,h-.321],[.009,-.16,.967],[-.777,.6,-.28],.09,.631)
 if i==1:arm=Vpose([.191,-.276,h-.252],[-.151,.155,.98],[-.69,.73,-.166],.08,.466)
 if i in (2,3):arm=Vpose([.19,-.244,h-.285],[-.086,-.055,.972],[-.943,.578,-.036],.11,.546)
 b=basePose('Y',t=t,gesture={'L':arm},special={'L':(.244,.317,.443,.577,.715)},tilt=.046,turn=.351+.017*T,roll=.183,twist=.04,bend=.031,nod=.184-.019*T,look=(.211,-.072),op=.936,brow=.138,frown=-.127,smile=.063,asym=.326,jaw=.09)
 return b
def flit(g):
 g.group('夜 · 星萤',1<<15,'glow.')
 g.joint('root')
 g.orb([0,0,0],[.00165,.00131,.00426],'ffba31',14,n=19,m=11)
 g.orb([0,0,.0041],[.0018,.00161,.00192],'a47026',3,n=13,m=9)
 for s,sd in sidePairs():
  g.joint(sd,[0,0,.003],'root',.009,X*s)
  for j in (0,1):
   A=ry((-.54+j*.632)*s)
   p=V([s*.0084,0,.0022])@A.T+Z*.00221
   g.orb(p,V([.009415,.000382,.00363])*(1.-.194*j),'eaae45',6,A,n=16,m=9)
   for l in range(4):
    angle=V([-.014,.16,.34,.52])[l]
    P=V([[.001,0,.0],[.004,-.00043,.0017],[.011,-.00043,.002163],[.016,-.00025,.0]])*V(s,1,1)@A.T+Z*.00321
    g.tube(P,.00013,'995621',3,n=4)
def lightY(b,t=0,i=0):
 a=A['Y'];q=headPos(a,b,[0,-42,-65]);c=insect(b)
 b['glow.root']=mx(c,rz(-1.008)@ry(.2))
 for s,sd in sidePairs():
  b['glow.'+sd]=b['glow.root']@mx(rot=rz(s*(.281+.229*sin(56*t))))
 eye=headPos(a,b,[0,-95,-4])
 angle=[-.033,-.179,-.128,-.08][i%4]
 focus=eye
 offset=V(.018 if i%2==0 else .012,-.031,.017)
 q=q+offset
 cam=q+rz(angle)@V([.0,-1.241 if i<4 else -1.069,.054])
 sun=unit(V([-.996,.62,.656]) if i%2==0 else V([.77,.47,.81]))
 U=camera(cam,q,26.6,focus=focus,sun=sun,power=3.32,sc=q,extent=.46,exposure=.801,blur=8.1,t=t,mode=10,mask=32769)
 U[11]=[*(eye+V([.348,-.394,.318])),.461]
 U[12]=[*(eye+V([-.242,-.278,.18])),-.283]
 U[20]=[22.,.919,3.114,1.]
 U[17]=[*c,1.]
 return U,b
if __name__=='__main__':
 name=sys.argv[1]
 bs=json.load(open(name+'.json'))['bones']
 frames=[]
 for i in range(8):
  b=poseY(0,i%4);frames.append(lightY(b,0,i));print(i,headPos(A['Y'],b),insect(b))
 save_anim(name,bs,frames)
