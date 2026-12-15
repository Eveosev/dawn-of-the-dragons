from beasts import *
def face(b,id,H,jaw=.044,openeye=.91,yaw=.0,dip=0,emotion=0):
 b[id+'.skull']=H
 b[id+'.jaw']=H@mx(jaw_origin,ry(jaw))@mx(-jaw_origin)
 for s,suf in [(-1,'R'),(1,'L')]:
  E,R=eyes(s);A=mx(E,R);inv=mx(-R.T@E,R.T)
  for name,r in [('eye',rz(s*yaw)@ry(dip)),('up',ry(.044-openeye*.687)),('dn',ry(.081+openeye*.457)),('brow',mx([0,0,.061*emotion-.065*(1-openeye)],rx(.1*emotion*s)))]:
   b[id+'.'+name+suf]=H@A@(mx(rot=r) if r.shape[0]==3 else r)@inv
def camera(eye,at,fov=36,focus=None,roll=0,sun=(.67,.74,.42),power=3.35,sc=(0,0,0),extent=12.,exposure=1.,blur=2.,mask=1,t=0,fog=.024,mode=0,mood=0):
 U=np.zeros((22,4),np.float32)
 fw=unit(V(at)-eye);rt=unit(np.cross(fw,Z));up=unit(np.cross(rt,fw))
 rt=axis(fw,roll)@rt;up=unit(np.cross(rt,fw))
 if focus is None:focus=np.linalg.norm(V(at)-eye)
 if np.ndim(focus)>0:focus=fw@(V(focus)-eye)
 U[0,3]=mask;U[1]=[t,mode,0,0];U[3]=[*eye,math.tan(radians(fov)*.5)];U[4]=[*rt,focus];U[5]=[*up,blur];U[6]=[*fw,exposure]
 sun=unit(sun);sr=unit(np.cross(sun,Z));su=unit(np.cross(sr,sun))
 U[7]=[*sun,power];U[8]=[*sc,extent];U[9]=[*sr,fog];U[10]=[*su,mood];U[19,0]=1
 return U
def save_anim(fname,bs,frames):
 with open(fname+'.anim','wb') as fo:
  fo.write(struct.pack('4I',len(frames),len(bs),88,0))
  for U,b in frames:
   U.astype(np.float32).tofile(fo)
   np.stack([b.get(bn,np.eye(4)) for bn in bs]).transpose(0,2,1).astype('f').tofile(fo)
if __name__=='__main__':
 bs=json.load(open('king.json'))['bones'];fr=[]
 for i,(p,q,f) in enumerate([((2.8,-5.,1.11),(-.21,0,.35),27),((4,-2.22,.11),(0,0,.33),34),((.68,-2.,.42),(.375,-.6,.255),23),((1.,-4.,-.42),(-.27,0,.385),37)]):
  b={};face(b,'N',mx(),.054 if i<3 else .316,.8 if i!=1 else .5,-.17)
  fr.append((camera(p,q,f,sun=(.44,.89,.48),power=4.75,exposure=.88,sc=(0,0,.31),extent=3.4,t=i,blur=1.88),b))
 save_anim('test',bs,fr)
