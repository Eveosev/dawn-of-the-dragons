from continuity import *
from earth import apply
from handtools import skin
from scipy.spatial import cKDTree
def export():
 s=Stage(2,'master');p=s.d/'master-hands.csv'
 k=np.load(s.d/'soil.npz');i=int(np.argmin(k['release']))
 print('first departing',i,k['release'][i],k['contact'][i],'first to land',np.argmin(k['contact']))
 idx=k['ids'][i];pivot=k['piv'][i];r=k['radii'][i]
 rows=read(p)
 for row in rows:
  f=int(row['帧']);m=s.M[f-1,idx];w=apply(m,pivot)
  y=pt(np.linalg.inv(s.hand(f,'Y')),w);q=pt(np.linalg.inv(s.hand(f,'S')),w)
  n=sum(int(row[x])for x in ('伊瑟拉手中','空中','萨尔手中'));assert n==135
  row['首粒骨骼']=s.names[idx]
  row['首粒状态']='伊瑟拉右掌' if f<k['release'][i] else ('空中'if f<k['contact'][i] else '萨尔左掌')
  for label,xyz in [('世界',w),('右掌局部',y),('左掌局部',q)]:
   for axis,x in zip('XYZ',xyz):row['首粒'+label+axis+'mm']=round(float(x)*1000,3)
  if 5510<=f<=5516:print(f,row['首粒状态'],np.round(w,4),np.round(y,3),np.round(q,3))
 tab(assets/'传土逐帧.csv',rows)
 chart=read(orig(2)/'制作资料/试镜与工程帧号对照.csv')
 total=0
 for row in chart:
  a,b=int(row['Blender 首帧']),int(row['Blender 末帧'])
  assert total+1==int(row['试镜首帧']) and total+b-a+1==int(row['试镜末帧'])
  if a<=5577<=b:assert 5577-a+total+1==337
  total+=b-a+1;row['对应修订项']=row.pop('待查项')
 assert total==768
 tab(assets/'试镜帧号.csv',chart)
if __name__=='__main__':export()
