from screenplay import *
from PIL import Image
from shutil import copyfile
import json,io,base64,re
def payload(p,w):
 im=Image.open(p).convert('RGB')
 if im.width>w:im.thumbnail((w,round(w*9/16)),Image.Resampling.LANCZOS)
 b=io.BytesIO();im.save(b,quality=90,optimize=True,format='JPEG',subsampling=0)
 return 'data:image/jpeg;base64,'+base64.b64encode(b.getvalue()).decode()
def make():
 rows,cues=build()
 for j,row in enumerate(rows):row['src']=payload('prev/pan34%03d.jpg'%j,304)
 limits=[0,6,12,20,26,32]
 models=[]
 for j,(name,kind,detail) in enumerate([
 ('诺兹多姆','青铜龙王','灰褐的发丝被风吹起。目光越过镜头，胸前的天球仪和三道金环承接上一集。'),
 ('阿莱克丝塔萨','红龙女王','深红卷角与叶形金冠压住长发。她略抬下巴，保持肩线平稳。'),
 ('伊瑟拉','绿龙女王','月牙垂在枝角之间。她看向指尖，萤火的暖光照亮眼睑。'),
 ('卡雷苟斯','蓝龙王','蓝黑长发，立起的高领和银蓝胸针。抬头时能看清颈部和肩甲的关系。'),
 ('萨尔','大地之环的萨满','低眉弓、蓝眼和前伸的下颌。开口时，獠牙和下颌随动。打开「造型对照」检查兜帽或发辫。')]):
  a,b=limits[j:j+2]
  models.append(dict(a=a,b=b,id=j+1,frame=a*24+1,last=b*24,kind=kind,desc=detail,name=name,src=payload('prev/prints34%03d.jpg'%(42+j),304)))
 h=Path('review.html').read_text()
 assert h.count('REVIEW_DATA')==h.count('POSTER_DATA')==1
 h=h.replace('REVIEW_DATA',json.dumps(dict(shots=rows,cues=cues,models=models),ensure_ascii=False,separators=(',',':')).replace('</','<\\/')).replace('POSTER_DATA',payload('prev/press34019.jpg',1776))
 h=h.replace('id(\'artInfo\').textContent=note;', "id('artInfo').textContent=note;")
 for old in ('01 独归者','龙族角色','提克','四龙','第12镜','REVIEW_DATA','POSTER_DATA'):
  assert old not in h,old
 target=root/'分镜审片.html'
 target.write_text(h)
 print(target,target.stat().st_size,len(rows),len(cues),len(models))
if __name__=='__main__':make()
