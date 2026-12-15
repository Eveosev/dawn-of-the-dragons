from titles import *
from story import OUT
from shutil import copyfile
def plate(name,items,subtitle,footer,main='萨 尔',en='THRALL',sml='大地之环  ·  萨满',title='凡人形态'):
 bg='#0b1113';im=Image.new('RGB',(3840,2160),bg);d=ImageDraw.Draw(im)
 c='#a3aaa3';cx=65
 tracked(d,cx,101,main,85,'#efe0bd',7,1,'l')
 tracked(d,cx+288,116,en,35,'#c29d60',9,-1,'l')
 tracked(d,3775,79,'巨龙的黎明   /   世界之树下',40,'#daba7b',5,1,'r')
 tracked(d,3775,146,sml,28,c,6,-1,'r')
 d.line((cx,193,3775,193),fill='#776350',width=2)
 w=(3840-2*cx-12*(len(items)-1))//len(items)
 h=1782
 for j,(shot,f,x0,what) in enumerate(items):
  src=Image.open('prev/'+shot+'.jpg');xl=round(src.width*x0)
  sz=round(src.height*f/2);xc=round(sz*w/h)
  yc=src.height//2
  x=cx+j*(w+12)
  im.paste(src.crop((xl-xc,yc-sz,xl+xc,yc+sz)).resize((w,h),Image.Resampling.LANCZOS),(x,210))
  d.line((x,1993,x+w-1,1993),fill='#c29969',width=3)
  tracked(d,x+w//2,2073,what,50,ivory,11,1)
 tracked(d,686,109,subtitle,34,c,5,1,'l')
 tracked(d,67,2082,title,27,'#cdaa77',4,1,'l')
 tracked(d,3771,2082,footer,26,'#cdaa77',4,1,'r')
 fn=OUT/'角色资产库'/(name+'.jpg');im.save(fn,quality=98,subsampling=0)
 copyfile(fn,Path('../../outputs/巨龙的黎明·第二集/角色资产库')/fn.name)
plate('萨尔·双造型',[('vow000',.979,.49,'发辫'),('vow008',.979,.49,'仪式兜帽')],'林 中 冥 想','01  /  02',title='服 装')
plate('萨尔·表情试镜',[('comparison012',.865,.5,'正面'),('comparison015',.927,.5,'冥想'),('comparison016',.89,.5,'开口'),('comparison013',.93,.49,'侧转')],'眉 眼 与 下 颌','02  /  02',title='表 演')
