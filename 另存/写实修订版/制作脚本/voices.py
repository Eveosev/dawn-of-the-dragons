"""Compare the actual recorded syllable energy with the jaw channel of the visible actor. Keep off-camera lines intact."""
from continuity import *
from speech import envelope,angles
def energy_match(q,env,mask):
 e=env[mask];v=q[mask]
 if len(e)<5 or np.std(e)<1.e-6 or np.std(v)<1.e-6:return ''
 return round(float(np.corrcoef(e,v)[0,1]),3)
def jaw(s,c,ids):
 if s.k==1:return angles(s,ids,c)
 H=s.M[ids,s.idx[c+'.head']].astype(float)
 P=np.linalg.inv(H)@s.M[ids,s.idx[c+'.jaw']]
 return np.arctan2(P[:,2,1],P[:,1,1])
def run():
 rows=[]
 for k in [1,2]:
  src=Stage(k);s=Stage(k,'master')
  for r in cues(k):
   n=int(r['录音号']);pid=r['预设'];c=pid[0]
   audio=root/r['录音相对路径'];copy=kit(k).parent/'单句对白'/audio.name
   assert asset_hash(audio)==asset_hash(copy)==r['SHA256']
   idx,env,noise,voiced=envelope(r)
   onset=int(round(float(r['起声秒'])*24))+1
   end=int(np.ceil(float(r['声音结束秒'])*24))
   valid=(idx>=onset-2)&(idx<=end+1)
   flags='随原声调整'
   if k==2 and c in 'YNAKS':
    valid&=((s.U[idx,0,3].astype('i')&(1<<'YNAKS'.index(c)))!=0)&(s.U[idx,1,1]!=11)
    if len(idx[valid])<4:flags='画外或切至听者'
   if 'inner' in pid or (k==2 and c not in 'YNAKS'):
    flags='保留旧日回声' if c=='E' else '保留心声';valid[:]=False
    if k==2:c='Y'
   if k==2 and np.all(s.U[idx,1,1]<5.):
    valid[:]=False;flags='保留回忆段画外声部'
   pre=jaw(src,c,idx);post=jaw(s,c,idx)
   old=energy_match(pre,env,valid);new=energy_match(post,env,valid)
   if k==2 and n in (36,37,45,46,50,52,53):
    flags='重点句，按可见时段处理' if valid.sum()>=4 else '重点句，人物嘴部在画外'
    print(n,onset,end,valid.sum(),old,new)
   rows.append({'集别':k,'录音号':n,'起始镜号':r['起始镜号'],'声部':r['声部'],'台词':r['台词'],'起声帧':onset,'结束帧':end,'标记':flags,'原声文件校验':'一致','原颌角与响度包络相关系数':old,'修订颌角与响度包络相关系数':new})
  for item in (kit(k).parent/'音轨').glob('*.flac'):assert asset_hash(item)==asset_hash(orig(k)/'制作资料/音轨'/item.name)
  for item in kit(k).parent.glob('*.srt'):assert asset_hash(item)==asset_hash(orig(k)/'制作资料'/item.name)
 assert len(rows)==100
 tab(assets/'对白核对.csv',rows)
if __name__=='__main__': run()
