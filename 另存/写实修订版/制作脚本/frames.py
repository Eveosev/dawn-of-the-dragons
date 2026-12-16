"""Matched before/after film frames. Render each side from its own original or revised scene and materials."""
from media import *
assets=out/'审片'
pairs={
 1:[(169,'濒死的目光','冷色眼底留一线天光，眼眶与鳞片分开受光。'),
 (742,'越过雪线','把近处积雪、石壁和远山拉开，保留翼膜透光。'),
 (1142,'高峰在望','山腰补林线，山顶日晷补刻度，作为返程的参照。'),
 (1450,'认出兹里昂','焦点压在眼睛上，让头部从山脊与金属环前分离。'),
 (1548,'日晷上的三头龙','调整三头龙的明暗层次和地面反射。'),
 (3287,'法术撞击','减轻泛白，让金砂和两侧的表情仍有层次。'),
 (5491,'同一双眼','把瞳孔、虹膜、眼表反射分层，衔接下一镜。'),
 (6194,'第一次道歉','压住背景亮斑，保留垂眼和颌部细节。'),
 (6326,'第二次道歉','让诺兹多姆的抬眼和收口接住第二声道歉。')],
 2:[(1071,'诺兹多姆','额纹、银发和旧金属分开受光。'),
 (1319,'卡雷苟斯','保留黑发冷调和皮肤暖调，压低肩甲反光。'),
 (2400,'阿莱克丝塔萨','用暗红鳞甲衬托皮肤，给发丝留一圈暖光。'),
 (2708,'投影','让符文留在掌间，避开说话时的眼睛和嘴。'),
 (4185,'萤火','让伊瑟拉的视线、指尖与萤火形成一个近景。'),
 (4519,'触肩','五指错开接触，肩部随后轻沉。'),
 (4591,'起身','先移重心再起身，脚落稳后让石珠继续摆动。'),
 (4616,'停稳','重心落回双脚，石珠和衣料的余摆逐渐减弱。'),
 (4690,'致歉','保留说话时的呼吸停顿，依录音调整唇形和下颌开合。'),
 (5481,'双手靠近','从这个中景对照下一镜。拉开摄影机与前臂的距离，减轻掌心的透视放大。'),
 (5498,'托土','手掌比例和前臂方向一起调整。'),
 (5511,'翻腕','右前臂带动手掌向左翻，拇指与食指分开。'),
 (5524,'传土','镜头移到掌缘一侧，交代泥土怎样离手和堆积。'),
 (5535,'接土','135 块土已抵达萨尔的左掌，掌面和指节随受重下沉。'),
 (5551,'交接后','伊瑟拉的右手抬离，土堆留在萨尔手中，核对掌中的落点。'),
 (5563,'切到侧面','侧面镜头恢复左掌和护腕的显示，接住前一镜的土堆。'),
 (5577,'看清','补回萨尔左手及臂饰，土堆跟随掌心。对应试镜第 337 帧。'),
 (5596,'追看落点','焦点从左掌转回伊瑟拉的视线，土堆与持掌保持连接。'),
 (5646,'端详','从指节上方观察土堆，再把焦点交给萨尔的眼睛。'),
 (5764,'伊瑟拉','统一颈部和面部的光色，保留细发与羽毛的轮廓。'),
 (6093,'顿悟','压低念珠的红色高光，让目光和口型成为重点。'),
 (6152,'笑意','眉间放松，嘴角和下眼睑随之变化。'),
 (6386,'握紧','四指先收，拇指从外侧合拢，掌中泥土随握力收紧。')]}
def still(k,f,after=True):return f'{k}-{f:04}-'+('修订'if after else '原版')+'.jpg'
def feedback():
 old=assets/'原返修截图';old.mkdir(exist_ok=True)
 frames={f for f,*_ in pairs[2]}
 src=orig(2)/'制作资料/返修静帧'
 records=sorted(src.glob('*.jpg'));assert len(records)==16
 for path in records:
  f=int(path.name[:4]);assert f in frames
  target=old/f'{f}.jpg'
  if not target.exists():shutil.copyfile(path,target)
  assert asset_hash(path)==asset_hash(target)
def compare(k,missing=False):
 frames=[i[0] for i in pairs[k] if not missing or not all((assets/still(k,i[0],val)).exists() for val in (False,True))]
 if k==2:feedback()
 if not frames:return
 assets.mkdir(exist_ok=True)
 for after in [False,True]:
  s=Stage(k,'master' if after else 'original')
  if not after:
   old=s.d
   s.d=old/'baseline';s.d.mkdir(exist_ok=True)
   for fname in (['geo'] if k==2 else [])+['render','original.mesh','cine.metal']:
    dest=s.d/fname
    target=old/fname if fname!='cine.metal' else orig(k)/'制作资料/重渲染/cine.metal'
    if not dest.exists():dest.symlink_to(target)
    assert dest.samefile(target)
  s.preview(frames,'paired',1600,6,6144)
  for f in frames:shutil.copyfile(s.d/f'paired/{f:04}.jpg',assets/still(k,f,after))
def edges(k):
 s=Stage(k,'master')
 fs=[f for a,b in zip(s.cuts,s.cuts[1:]) for f in [a+1,(a+b)//2+1,b]]
 for i in range(0,len(fs),96):s.preview(fs[i:i+96],'samples',640,2,3072)
def gallery(k):
 s=Stage(k,'master')
 portraits=[1450,169,1548,5491] if k==1 else [1071,1319,2400,4185,5577,6152]
 s.preview(portraits,'stills',3840,8,6144 if k==1 else 8192)
 for f in portraits:shutil.copyfile(s.d/f'stills/{f:04}.jpg',assets/f'{k}-{f:04}-4K.jpg')
if __name__=='__main__':
 for arg in sys.argv[1:]:
  k=int(arg[-1]);op=arg[:-1]
  {'compare':compare,'supplement':lambda k:compare(k,True),'edges':edges,'gallery':gallery}[op](k)
