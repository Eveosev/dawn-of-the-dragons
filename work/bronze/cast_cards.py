from PIL import Image,ImageFont,ImageDraw
from pathlib import Path
from beasts import pal
from drakebio import dorsal
from functools import lru_cache
from math import sin,cos,pi
import numpy as np
path=Path('../stageB/角色资产库/角色设定');path.mkdir(parents=True,exist_ok=True)
body='/System/Library/Fonts/STHeiti Light.ttc'
serif='/System/Library/Fonts/Supplemental/Songti.ttc'
ivory='#ede3c8';gold='#d6b673';light='#b5c4c9';ash='#8b9ca5';line='#3e5056'
def font(sz,face):
 return ImageFont.truetype(body if face==-1 else serif,sz,index=max(0,face))
def label(x,y,s,sz,col=ivory,face=1,letter=0,anchor='l'):
 f=font(sz,face)
 w=sum(pen.textlength(ch,font=f) for ch in s)+letter*(len(s)-1)
 if anchor=='r':x-=w
 if anchor=='c':x-=w*.5
 for ch in s:
  pen.text((x,y),ch,font=f,fill=col,anchor='lm')
  x+=pen.textlength(ch,font=f)+letter
 return x
def rule(y,st=112,end=3728):
 pen.line((st,y,end,y),fill=line,width=2)
def place(j,x,y,w):
 p=Image.open('prev/portrait%03d.jpg'%(idx*5+j)).convert('RGB').resize((w,w*9//16),Image.Resampling.LANCZOS)
 a.paste(p,(x,y))
def emblem(x,y):
 for r in (58,65):
  pen.ellipse((x-r,y-r,x+r,y+r),outline=gold if r==58 else line,width=3)
 for j in range(12):
  s=sin(pi*j/6);c=cos(pi*j/6)
  pen.line((x+68*c,y+68*s,x+78*c,y+78*s),fill=gold if j%3==0 else line,width=4)
 pen.line([(x-26,y-35),(x+26,y-35),(x-26,y+35),(x+26,y+35),(x-26,y-35)],fill=gold,width=4)
 pen.polygon([(x-15,y-29),(x+15,y-29),(x,y-8)],fill=gold)
 pen.polygon([(x-14,y+29),(x+14,y+29),(x,y+16)],fill=gold)
for idx,(code,name,title,info,note,size,nact) in enumerate([
 ('N','诺兹多姆','青铜龙王','长角向后上方展开，角根有三道金环。','蓝色竖瞳藏在低垂的眉骨下，长须分成两束。','1.108',6),
 ('T','提克','青铜龙','浅色双角向外舒展，耳下悬有一枚青色坠饰。','淡绿竖瞳，颌刺贴近下颌，翼膜偏暖。','0.890',6),
 ('Z','兹里昂','青铜龙','左角断裂，颌刺短，鳞甲呈暗淡的旧铜色。','此处为站姿。山巅受伤时可从专属伏地动作起拍。','0.742',7),
 ('R','焰帆','红龙造型试作','旋角套有金环，耳后展开琥珀色的颊鳍。','深红背甲，翼膜绯红。用于后续试镜，本集未出场。','1.000',6),
 ('D','永恒之影','时间幻象','沿用龙王的长角与颌须，鳞片转为冷灰紫。','冰蓝的眼睛和淡色角尖在暗处勾出熟悉的轮廓。','1.630',6)]):
 a=Image.new('RGB',(3840,2496),'#0c151e');pen=ImageDraw.Draw(a)
 emblem(191,132)
 x=label(319,123,name,105,ivory,0,18)
 pen.line((x+42,73,x+42,181),fill=gold,width=3)
 x=label(x+103,130,title,54,gold,1,8)
 rule(133,x+70,2761)
 label(2844,133,'巨龙的黎明',51,ivory,1,8)
 label(3312,132,'角色设定',37,ash,-1,4)
 label(3726,127,code+'  /  0'+str(idx+1),45,gold,1,3,'r')
 place(0,112,243,2096);place(1,2240,243,1488)
 pen.rectangle((2240,1080,3727,1421),fill='#121f2b')
 pen.line((2240,1080,3727,1080),fill='#826f53',width=2)
 pen.line((2240,1080,2440,1080),fill=gold,width=5)
 label(2303,1158,info,43,ivory,1,4);label(2305,1231,note,39,light,1,4)
 cc=pal[code]
 for j,(k,color) in enumerate(zip(['主鳞','背棘','腹甲','翼膜','虹膜'],[cc[0],dorsal(code),cc[6],cc[9],cc[8]])):
  x=2306+j*282
  pen.rounded_rectangle((x,1313,x+111,1351),4,fill='#'+color,outline='#616059',width=1)
  label(x+134,1336,k,32,light,-1,3)
 for j,(k,t) in enumerate([('正面','胸廓与翼根'),('后侧','肩胛与尾脊'),('俯视','飞行与展翼')]):
  x=112+1216*j
  place(j+2,x,1454,1184)
  pen.line((x,2120,x+1183,2120),fill='#806e4e',width=2)
  pen.line((x,2120,x+172,2120),fill=gold,width=4)
  label(x+3,2197,k,54,ivory,1,8)
  pen.line((x+160,2173,x+160,2220),fill='#796c52',width=2)
  label(x+204,2200,t,38,light,1,5)
 rule(2291)
 label(112,2388,'龙族 1.0     ·     90 根骨骼     ·     %d 段动作     ·     24 帧／秒'%nact,39,light,1,3)
 label(3728,2388,'建议缩放   × '+size+'       /       原创三维造型      02',39,ash,1,4,'r')
 a.save(path/(code+' '+name+'.jpg'),quality=96,subsampling=0)
 a.thumbnail((1344,970),Image.Resampling.LANCZOS);a.save('prev/card'+code+'.jpg',quality=94,subsampling=0)
