from titles import *
from story import OUT,people
from shutil import copyfile
sheets=OUT/'角色资产库'/'角色设定'
dst=Path('../../outputs/巨龙的黎明·第二集/角色资产库/角色设定')
for p in (sheets,dst):p.mkdir(exist_ok=True)
rows=[
 ('N','NOZDORMU','青铜龙王','#e3b87e',66,6,'精灵形态'),
 ('A','ALEXSTRASZA','红龙女王','#f59888',66,6,'精灵形态'),
 ('Y','YSERA','绿龙女王','#9cdaba',67,8,'精灵形态'),
 ('K','KALECGOS','蓝龙王','#9ebde6',66,6,'半精灵形态'),
 ('S','THRALL','大地之环的萨满','#d6c795',67,8,'仪式兜帽'),
 ('s','THRALL','大地之环的萨满','#d6c795',67,8,'发辫')]
def src(i):return Path('prev/prints34%03d.jpg'%i)
def save(i):
 key,en,rank,col,bones,actions,variant=rows[i]
 k=key.upper()
 name=people[k]
 W,H=5920,2460
 pad=90
 im=Image.new('RGB',(W,H),'#0b1114')
 d=ImageDraw.Draw(im)
 x=pad
 tracked(d,x,119,name,97,ivory,9,1,'l')
 tracked(d,x+len(name)*106+55,142,en,46,col,9,-1,'l')
 tracked(d,3060,129,rank+'    /    '+variant,49,col,9,1)
 tracked(d,W-pad,78,'巨龙的黎明   ／   世界之树下',49,'#d5bb89',8,1,'r')
 tracked(d,W-pad,163,'角色设定   ·   %02d    /    06'%(i+1),36,'#a8b1ae',8,-1,'r')
 d.line((pad,230,W-pad,230),fill='#74654d',width=2)
 widths=[1118,1118,1118,1118,1204]
 h=1978
 for j,(label,w) in enumerate(zip(['正面','斜侧','侧面','背面','近景'],widths)):
  pic=Image.open(src(i*6+j));mid=pic.width//2
  cx=round((pic.height*w/h)/2)
  x=pad+sum(widths[:j])+16*j
  im.paste(pic.crop((mid-cx,0,mid+cx,pic.height)).resize((w,h),Image.Resampling.LANCZOS),(x,250))
  d.line((x,2229,x+w-1,2229),fill=col,width=3)
  tracked(d,x+w/2,2335,label,57,ivory,15,1)
  if j==0:tracked(d,x,2335,'0°',32,col,5,-1,'l')
  if j==1:tracked(d,x,2335,'39°',32,col,4,-1,'l')
  if j==2:tracked(d,x,2335,'90°',32,col,4,-1,'l')
  if j==3:tracked(d,x,2335,'180°',32,col,4,-1,'l')
  if j==4:tracked(d,x+w,2335,'20°',32,col,4,-1,'r')
 n=k+' '+name+(' · 发辫' if key=='s' else '')+'.jpg'
 im.save(sheets/n,quality=97,subsampling=0)
 copyfile(sheets/n,dst/n)
 im.thumbnail((1512,740),Image.Resampling.LANCZOS)
 im.save('prev/setup_'+key+str(i)+'.jpg',quality=96,subsampling=0)
for i,r in enumerate(rows):save(i)
for n,j in [('萨尔·发辫.jpg',40),('萨尔·兜帽.jpg',41)]:
 copyfile(src(j),sheets/n);copyfile(sheets/n,dst/n)
def revised():
 t=Path('thrall_plate.py').read_text()
 for j,prev in enumerate(['comparison012','comparison013','comparison015','comparison016','vow000','vow008']):
  t=t.replace(prev,'prints34%03d'%(j+36))
 exec(compile(t,'thrall_plate.py','exec'),{'__name__':'__main__'})
 t=Path('board.py').read_text().replace('prev/actors%03d.jpg\'%i','prev/prints34%03d.jpg\'%(42+i)')
 assert 'prev/prints' in t
 exec(compile(t,'board.py','exec'),{'__name__':'__main__'})
revised()
