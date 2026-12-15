from craft import *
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
