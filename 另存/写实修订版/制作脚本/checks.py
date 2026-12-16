"""Measures in meters and degrees on the deformed meshes. Distances are estimates, not a collision certificate."""
from contact import *
from acting import shoulder_tree
import csv
def angle(a,b):return np.rad2deg(np.arccos(np.clip(norm(a)@norm(b),-1.,1.)))
def diagnose(s,fo=None):
 track=np.arange(5460,5625)
 soil=np.load(s.d/'soil.npz')
 counts=soil['contact'];leaves=soil['release']
 ids=soil['ids'];piv=soil['piv'];pts=apply(s.M[track[:,None]-1,ids],piv)
 names=['帧','伊瑟拉腕折角°','右掌帧间转角°','右前臂帧间转角°','萨尔腕折角°','上臂及前臂长度最大偏差mm','手部网格最近顶点距离mm','伊瑟拉手中','空中','萨尔手中']
 data=[]
 for f in track:
  h=s.hand(f,'Y');a=s.hand(f,'S')
  bends=[];dl=[]
  for c,m in [('Y',h),('S',a)]:
   root,elbow,wrist=[central(s,f,c,n) for n in ['arm','fore','hand']]
   bends.append(angle(wrist-elbow,-m[:3,2]))
   arm,fore,hand=[s.P[name(c,n)]for n in ['arm','fore','hand']]
   dl.extend([np.linalg.norm(root-elbow)-np.linalg.norm(arm-fore),np.linalg.norm(elbow-wrist)-np.linalg.norm(fore-hand)])
  turn=[]
  for n in ['Y.hand.R','Y.fore.R']:
   mats=s.M[f-2:f,s.idx[n],:3,:3].astype(float)
   turn.append(np.rad2deg(R.from_matrix(mats[1]@mats[0].T).magnitude()))
  y=skin(s,f,'Y');sleft=skin(s,f,'S');bb=np.linalg.norm(np.maximum(0,np.maximum(y.min(0)-sleft.max(0),sleft.min(0)-y.max(0))))
  gap=cKDTree(y).query(sleft,distance_upper_bound=bb+.511)[0].min()
  data.append([int(f),round(bends[0],4),*np.round(turn,4),round(bends[1],4),round(np.max(np.abs(dl))*1000,6),round(gap*1000,3),np.count_nonzero(leaves>f),np.count_nonzero((leaves<=f)&(counts>f)),np.count_nonzero(counts<=f)])
 if fo:
  with fo.open('w',encoding='utf-8-sig',newline='')as fp:
   w=csv.writer(fp);w.writerow(names);w.writerows(data)
 table=np.array(data);mid=table[(track>=5494)&(track<=5556)]
 vals={}
 for a in (table,mid):
  print('span',int(a[0,0]),int(a[-1,0]),'peaks',np.round(a[:,1:6].max(axis=0),3),'frames',a[a[:,1:6].argmax(axis=0),0].astype(int),'nearest',a[a[:,6].argmin(),[0,6]])
 vals['wristAngle74']=float(mid[:,1].max());vals['wristStep74']=float(mid[:,2].max());vals['forearmStep74']=float(mid[:,3].max());vals['handGapMM']=float(table[:,6].min());vals['armErrorMM']=float(mid[:,5].max())
 sh=shoulder_mesh(s);sets=partitions(s,'Y')
 def measure(f):
  clr=shoulder_tree(s,f,sh)(skin(s,f,'Y'))
  return np.round([np.min(clr[i])*1.e3 for i in sets[:5]],2).tolist()
 vals['shoulderMM']={str(f):measure(f) for f in [4503,4508,4514,4519,4527,4536,4544,4550,4555]}
 vals['landed']={str(f):int(np.count_nonzero(counts<=f)) for f in [5511,5516,5520,5524,5529,5535,5551,5577,5646,6386]}
 vals['releaseRange']=[float(leaves.min()),float(leaves.max())]
 vals['arrivalRange']=[float(counts.min()),float(counts.max())]
 vals['mask5577']=int(s.U[5576,0,3])
 frames=np.arange(5542,6368)
 err=0.
 for i in range(0,len(frames),100):
  f=frames[i:i+100];local=apply(np.linalg.inv(np.stack([s.hand(int(j),'S') for j in f]))[:,None]@s.M[f[:,None]-1,ids],piv)
  err=max(err,np.linalg.norm(local-soil['rest'],axis=2).max())
 vals['maxDriftMM']=float(1000*err)
 print(vals)
 (s.d/(s.tag+'-checks.json')).write_text(json.dumps(vals,indent=2))
 if s.tag=='master':
  assert vals['handGapMM']>10. and vals['maxDriftMM']<.1 and vals['mask5577']&4096 and vals['mask5577']&16
if __name__=='__main__':
 s=Stage(2,sys.argv[1] if len(sys.argv)>1 else 'tuned')
 diagnose(s,s.d/(s.tag+'-hands.csv'))
