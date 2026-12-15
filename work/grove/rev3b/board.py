import json,sys
from titles import *
from story import OUT,people
from shutil import copyfile
from divas import seq,portrait
from act import save_anim
def shoot(frames):
 bs=json.load(open('wardrobe.json'))['bones']
 save_anim('actors',bs,[portrait(seq[ix%5],ix//5) for ix in frames])
def printBoard():
 w,h=3840,1936
 bg='#0e1416';im=Image.new('RGB',(w,h),bg);d=ImageDraw.Draw(im)
 c='#9da89e';cx=74
 tracked(d,cx,118,'世界之树下',87,'#f1e4c5',14,1,'l')
 tracked(d,cx+541,134,'第 二 集',32,'#cdac73',4,1,'l')
 tracked(d,w-cx,97,'巨 龙 的 黎 明    ／    人 物 试 镜',38,'#dab67c',4,1,'r')
 tracked(d,w-cx,161,'海 加 尔 山    ·    凡 人 形 态',26,c,3,-1,'r')
 d.line((cx,218,w-cx,218),fill='#74654d',width=2)
 w1,h1=731,1341
 for i,(k,en,desc,col) in enumerate([('N','NOZDORMU','青铜龙王','#d19a58'),('A','ALEXSTRASZA','红龙女王','#c4695c'),('Y','YSERA','绿龙女王','#78bda5'),('K','KALECGOS','蓝龙王','#85b2d2'),('S','THRALL','大地之环的萨满','#b9af72')]):
  x=cx+i*(w1+9);y=241
  src=Image.open('prev/actors%03d.jpg'%i);a=src.width//2;t=round(src.height*w1/h1/2)
  src=src.crop((a-t,0,a+t,src.height)).resize((w1,h1),Image.Resampling.LANCZOS)
  im.paste(src,(x,y))
  d.line((x,y+h1+2,x+w1,y+h1+2),fill=col,width=5)
  x+=w1/2
  tracked(d,x,1653,desc,32,col,6,-1)
  tracked(d,x,1747,people[k],69,ivory,7,1)
  tracked(d,x,1842,en,30,'#a4b1af',8,-1)
 fn=OUT/'五人定妆.jpg';im.save(fn,quality=98,subsampling=0)
 im.resize((1440,726),Image.Resampling.LANCZOS).save('prev/headsB.jpg',quality=96,subsampling=0)
 copyfile(fn,Path('../../outputs/巨龙的黎明·第二集')/fn.name)
if __name__=='__main__':
 if len(sys.argv)>1:shoot(list(map(int,sys.argv[1:])))
 else:printBoard()
