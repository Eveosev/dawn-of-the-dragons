from PIL import Image,ImageDraw,ImageFont
from pathlib import Path
import numpy as np
out=Path('../../outputs/巨龙的黎明·第一集');out.mkdir(exist_ok=True)
font='/System/Library/Fonts/Supplemental/Songti.ttc'
def typography(d,x,y,txt,size,color='#f2e5be',index=1,spacing=0):
 f=ImageFont.truetype(font,size,index)
 for char in txt:
  d.text((x,y),char,font=f,fill=color,anchor='lm')
  x+=d.textlength(char,font=f)+spacing
 return x
a=Image.new('RGB',(3840,2440),'#08131d')
d=ImageDraw.Draw(a)
gold='#d8b477';dusk='#8297a2'
x=typography(d,98,128,'巨龙的黎明',83,index=0,spacing=16)
d.line((x+45,88,x+45,176),gold,3)
x=typography(d,x+103,135,'龙族造型研究',49,gold,spacing=12)
d.line((x+82,136,2947,136),'#475152',2)
typography(d,3026,137,'第一集   ·   独归者',46,gold,spacing=7)
typography(d,3563,135,'01',48,dusk,spacing=4)
roles=[('诺兹多姆','青铜龙王','高冠长角，深色颌须，三道金环'),('提克','青铜龙','低平弯角，耳侧坠饰，琥珀瞳'),('兹里昂','青铜龙','断角，褪色的铜鳞，磨损的背棘'),('焰帆','红龙造型试作','双层冠角，扇形颊鳍，红金翼膜')]
for i,(who,clan,descr) in enumerate(roles):
 x=98+i%2*1848;y=241+i//2*1083
 pic=Image.open('prev/design%03d.jpg'%(i*3))
 pic=pic.resize((1796,1010),Image.Resampling.LANCZOS)
 pic=pic.crop((0,0,1796,987))
 w,h=pic.size
 grad=np.clip((np.arange(h)-h*.657)/(.34*h),0,1)**1.181
 shade=Image.new('RGB',pic.size,'#07111a')
 shade=Image.composite(shade,pic,Image.fromarray((247*grad).astype('uint8').reshape(h,1)).resize((w,h)))
 a.paste(shade,(x,y))
 d.line((x,y+h,x+w,y+h),fill='#77603c',width=2)
 d.line((x,y+h,x+217,y+h),fill=gold,width=4)
 tx=typography(d,x+56,y+843,who,70,index=0,spacing=8)
 typography(d,tx+38,y+853,clan,43,gold,spacing=8)
 typography(d,x+60,y+931,descr,37,'#bac6c7',index=6,spacing=6)
 for dx,dy,sx,sy in [(0,0,1,1),(w,0,-1,1)]:
  d.line([(x+dx+sx*66,y+dy),(x+dx,y+dy),(x+dx,y+dy+sy*65)],gold,width=3)
typography(d,95,2369,'原创三维造型     /     红龙仅作造型对照，本集未出场',35,dusk,spacing=4)
a.save(out/'龙族造型对照.jpg',quality=96,subsampling=0)
a.thumbnail((1440,1440),Image.Resampling.LANCZOS)
a.save('prev/lineup.jpg',quality=96,subsampling=0)
