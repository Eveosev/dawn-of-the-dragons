from solo import *
def play(i=0,t=0):
 k='Y';a=A[k];h=a.H
 cfg=[(-.711,.646,.053,.131,.226,.919,.201,-.132),(-.996,-.026,-.081,.154,.239,.893,.214,-.112),(-.948,.043,-.031,.146,.226,.918,.213,-.105),(-.824,.826,.108,.131,.239,.906,.205,-.113)]
 nx,ny,x,u,z,o,b1,v=cfg[i%4]
 arm=Vpose([u,-.297,h-z-.032],[x,.041,.961],[nx,ny,-.105],.11,.286)
 pose=i//4
 fingers=[(.274,.382,.627,.739,.88),(.228,.316,.60,.76,.85),(.134,.296,.506,.644,.777)][pose]
 b=basePose(k,t=t,gesture={'L':arm},special={'L':fingers},tilt=.044,turn=.277,roll=.203,twist=.017,bend=.014,nod=[.159,.167,.137][pose],look=(b1,v),op=o,brow=.161,frown=-.065,smile=.114,asym=.141,jaw=.086)
 U,b=lightY(b,t,2)
 c=insect(b);b['glow.root']=mx(c,rz(-.977)@ry(.413))
 for s,sd in sidePairs():b['glow.'+sd]=b['glow.root']@mx(rot=rz(s*.353))
 aim=headPos(a,b,[0,-47,-45])-Z*.028
 angle=[-.187,-.126,-.197][pose];focus=headPos(a,b,[0,-91,-4])
 F=V(.012,-.026,.006);aim+=F
 cam=aim+rz(angle)@V([.0,-1.011,.011])
 sun=unit(V([.85,.86,1.03]))
 u=camera(cam,aim,29.7,focus=focus,mode=10,sun=sun,power=4.64,sc=aim,extent=.396,exposure=.862,mask=32769,t=t,blur=8.81)
 u[11]=[*(focus+V([.332,-.391,.317])),.511]
 u[12]=[*(focus+V([-.179,-.344,.112])),-.219]
 u[20]=[24.,.886,4.,1.]
 u[17]=[*c,1.16]
 return u,b
if __name__=='__main__':
 save_anim('optic',json.load(open(sys.argv[1]+'.json'))['bones'],[play(j) for j in range(12)])
