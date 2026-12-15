from titles import *
from story import OUT,people
from shutil import copyfile
def keyart():
 w=3840;h=1728;bg='#0e161a';im=Image.new('RGB',(w,h),bg);d=ImageDraw.Draw(im)
 cx=88
 tracked(d,cx,116,'世 界 之 树 下',88,ivory,1,1,'l')
 tracked(d,w-cx,93,'巨龙的黎明    /    第 二 集',42,gold,4,1,'r')
 tracked(d,w-cx,160,'人 物 定 妆     ·     海 加 尔 山',26,'#97aaa9',3,-1,'r')
 d.line((cx,218,w-cx,218),fill='#74654d',width=2)
 w1=724;h1=1118
 for i,(k,f,en,desc,col) in enumerate([('N',0,'NOZDORMU','青铜龙王','#d19a58'),('A',1,'ALEXSTRASZA','红龙女王','#c4695c'),('Y',2,'YSERA','绿龙女王','#78bda5'),('K',3,'KALECGOS','蓝龙王','#85b2d2'),('S',9,'THRALL','大地之环的萨满','#b9af72')]):
  x=cx+i*(w1+11);y=242
  src=Image.open('prev/camerahead%03d.jpg'%f);a=src.width//2;t=round(src.height*w1/h1/2)
  src=src.crop((a-t,0,a+t,src.height)).resize((w1,h1),Image.Resampling.LANCZOS)
  im.paste(src,(x,y))
  d.line((x,y+h1+2,x+w1,y+h1+2),fill=col,width=5)
  x+=w1/2
  tracked(d,x,1423,desc,33,col,5,-1)
  tracked(d,x,1519,people[k],69,ivory,7,1)
  tracked(d,x,1616,en,30,'#a4b1af',8,-1)
 fn=OUT/'五人定妆.jpg';im.save(fn,quality=96,subsampling=0)
 im.resize((1280,576),Image.Resampling.LANCZOS).save('prev/heads.jpg',quality=95,subsampling=0)
 copyfile(fn,Path('../../outputs/巨龙的黎明·第二集')/fn.name)
if __name__=='__main__':keyart()
