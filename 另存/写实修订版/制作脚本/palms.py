from handtools import *
def offer(s):
 # Keep the fingers distinct. Leftward pronation turns the palm normal away from the camera.
 path=[(5468,-.259,-.242,.938,.07,.036,0.),(5482,-.153,-.216,.988,.049,.062,-.017),
       (5496,-.117,-.227,1.016,.035,.075,-.061),(5503,-.113,-.238,1.026,.034,.074,-.234),
       (5512,-.111,-.252,1.041,.027,.049,-.742),(5521,-.108,-.259,1.053,.037,.025,-1.114),
       (5529,-.106,-.254,1.055,.043,.018,-1.267),(5536,-.106,-.244,1.053,.054,.013,-1.252),
       (5545,-.12,-.233,1.053,.068,.029,-1.032),(5553,-.167,-.209,1.073,.125,.033,-.65),
       (5563,-.284,-.18,1.061,.191,-.01,-.313),(5574,-.365,-.164,.986,.258,-.18,-.143),
       (5586,-.377,-.16,.917,.246,-.275,.125),(5599,-.358,-.164,.866,.193,-.276,.373),
       (5612,-.325,-.208,.818,.174,-.272,.871),(5625,-.306,-.228,.79,.136,-.278,1.412)]
 curve=[(5468,.20,.705,.83,.88,.91,.12),(5494,.157,.57,.66,.628,.584,.165),(5501,.146,.541,.642,.547,.491,.197),
        (5509,.119,.484,.567,.401,.295,.34),(5516,.097,.327,.373,.214,.098,.46),(5526,.074,.276,.244,.174,.166,.352),
        (5535,.072,.214,.184,.166,.172,.32),(5551,.051,.164,.183,.209,.237,.302),
        (5573,.048,.204,.218,.271,.319,.28),(5598,.056,.218,.227,.294,.323,.29),(5626,.045,.164,.192,.211,.233,.382)]
 frames=np.arange(5468,5626)
 for f,(x,y,z,vy,vz,roll),ang in zip(frames,keys(path,frames),keys(curve,frames)):
  w=smooth(5468,5493,f)*(1.-smooth(5609,5625,f))
  h=s.hand(f,'Y');goal=h[:3,3]*(1-w)+np.array([x,y,z])*w
  basis=blendrr(h[:3,:3],orientation([1.,vy,vz],roll),w)
  adjust_arm(s,f,'Y',goal,basis);grips(s,f,'Y',ang[:5],ang[5],w)
def receive(s):
 # Hand support sinks after the first clods touch down; curl follows with a small delay.
 load=[(5452,0.,0.,0.),(5486,.002,.005,0.),(5512,.004,.021,.004),(5518,.003,.028,.008),(5523,-.002,.034,.025),
       (5531,-.012,.069,.063),(5537,-.014,.085,.075),(5544,-.009,.097,.088),(5552,-.01,.118,.095),
       (5564,-.002,.123,.061),(5584,.002,.105,.042),(5611,0.,.112,.027),(5632,0.,.104,0.)]
 frames=np.arange(5452,5633)
 for f,(drop,gather,heel) in zip(frames,keys(load,frames)):
  hand=s.hand(f,'S');goal=hand[:3,3]+Z*drop-X*(.007*smooth(5452,5500,f)*(1.-smooth(5555,5632,f)))
  basis=hand[:3,:3]@rot('x',.34*heel)
  adjust_arm(s,f,'S',goal,basis)
  grip=np.array([.015,.081,.093,.105,.119])+np.array([.368,.786,.947,1.086,1.227])*gather
  grips(s,f,'S',grip,.513-.2*gather,smooth(5452,5487,f)*(1.-smooth(5585,5632,f)))
def stagehands(s):
 offer(s);receive(s)
 for sd in ['L','R']:resize_hand(s,'S',sd,.911,range(4296,6667))
def camera(s):
 for f in range(5460,5494):
  u=s.U[f-1];p=np.array([-.037,-.193,1.01])
  turn_cam(u,p,-7.,-3.)
  # Longer working distance and a matched field of view reduce perspective distortion at the shoulders.
  u[3,:3]=p+(u[3,:3]-p)*1.139;u[3,3]*=.867
  u[4,3]+=np.linalg.norm(u[3,:3]-p)*.122
 for f in range(5494,5557):
  u=s.U[f-1];t=smooth(5494,5556,f);rack=smooth(5502,5538,f)
  loc=np.array([-.157+.207*t,.894-.04*t,1.495+.087*t])
  target=np.array([-.025+.004*t,-.221,.968-.022*t])
  near=pt(s.hand(f,'Y'),np.array([-.016,.024,-.075]))
  far=pt(s.hand(f,'S'),np.array([0.,.047,-.11]))
  aim(u,loc,target,(1.-rack)*near+rack*far,21.03-.32*t)
  u[5,3]=15.8;u[6,3]=.905
 # Side medium: retain the recipient, the complete palm silhouette and the soil. Pull focus to the speaker.
 for f in range(5557,5625):
  u=s.U[f-1];t=smooth(5557,5624,f);rack=smooth(5572,5604,f)
  u[0,3]=int(u[0,3])|16|8388608
  eye=s.world(f,'Y.eye.R')[:3,3]
  soil=pt(s.hand(f,'S'),np.array([0.,.054,-.105]))
  target=eye*.583+soil*.417+np.array([-.025,0.,.005])
  loc=np.array([.304-.076*t,-1.615+.054*t,1.246+.062*t])
  aim(u,loc,target,soil*(1.-rack)+eye*rack,25.53-1.29*t)
  u[5,3]=15.2+8.1*rack;u[6,3]=.988
 # Look over the left knuckles. Let the focus travel up to the eyes before he speaks.
 for f in range(5625,5709):
  u=s.U[f-1];p=pt(s.hand(f,'S'),np.array([0.,.055,-.11]));q=s.world(f,'S.eye.L')[:3,3]
  t=smooth(5625,5708,f)
  focus=.707-.616*smooth(5630,5668,f)
  loc=q+rot('z',np.deg2rad(13.+6*t))@np.array([-1.10,-.889,.48+.065*t])
  aim(u,loc,.553*q+.447*p+np.array([.002,-.017,-.015]),(1.-focus)*q+focus*p,27.76+1.41*t)
  u[5,3]=19.1;u[6,3]*=1.041
 # Favor the outward side of the left hand so the relaxed right hand no longer merges with it.
 for a,b,az,el in [(5709,5746,21.5,-10.4),(6366,6405,23.,1.4)]:
  for f in range(a,b+1):
   u=s.U[f-1];p=pt(s.hand(f,'S'),np.array([0.,.055,-.11]))
   t=smooth(a,b,f);last=a==6366
   turn_cam(u,p,az+1.97*t,el-(6.71 if last else .98)*t)
   reframe(u,p,(.534,.513),.964 if last else 1.034,.019 if last else .012)
   u[5,3]=25.5 if last else 29.2;u[6,3]*=1.097
def test():
 s=Stage(2,'tuned')
 s.src=openanim(s.d/'tuned.anim','r+');s.M=s.src[:,88:].reshape(len(s.src),-1,4,4).swapaxes(2,3);s.U=s.src[:,:88].reshape(-1,22,4)
 raw=Stage(2,'source')
 ids=[i for i,n in enumerate(s.names) if n.startswith('earth.') or n.startswith(('Y.arm','Y.fore','S.arm','S.fore'))]
 for c in 'YS':
  for sd in ['L','R']:ids+=id_tree(s,c+'.hand.'+sd)
 for a in range(4295,6666,180):s.M[a:min(a+180,6666),ids]=raw.M[a:min(a+180,6666),ids]
 s.U[5459:5624]=raw.U[5459:5624]
 stagehands(s);camera(s);s.src.flush()
if __name__=='__main__':test()
