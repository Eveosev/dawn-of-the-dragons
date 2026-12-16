"""Review the two shot lists against the original cue sheet, animation cuts, focus pulls and three rendered samples per shot."""
from frames import *
from probe import portraits,cues
from cinema import portraits2
import csv,re,html
focus1={1:'金砂离开伤口时的亮度与虚实变化',2:'眼表反光和迟缓的眼睑动作',3:'保留片名及晶体熄灭节奏',4:'山脊尺度、雪线和飞行轮廓',5:'翼膜透光与雪壁视差',6:'脊背、日轮和裂缝的层次',8:'山巅日晷、林线与俯拍空间',9:'爪部落点及石面的接触阴影',11:'两头龙的视线与距离',12:'眼睛近景、眼睑与角质层反光',13:'日晷刻度、龙群站位与投影',16:'吼声的起落和收口',17:'十二道影子与地面反差',18:'回忆与心声留在画外',19:'降低背景亮度，保留午饭约定的停顿',20:'爪边沙粒的逆光和焦点',21:'低头时的焦点与颌部开合',22:'气息衰弱时的目光',25:'时沙的亮度、散射和速度感',26:'沙粒前后的焦点层次',27:'法阵的亮部与鳞片暗面',28:'召回时面部光色与视线',29:'逆行光环的焦点和高光',31:'保留法术撞击时两侧轮廓',34:'光环远近与逆向运动',35:'重复到达时的气氛与明暗',36:'回廊终点的高光收束',39:'远处地平线与尘雾分层',40:'天际暗部保留层次',41:'天幕与剪影之间的反差',43:'军团与前景的空气透视',46:'压低背景和背部亮斑',48:'目光的方向与对白停顿',49:'虹膜细纹与下一镜同一双眼的呼应',50:'镜中目光与冷色反光',51:'未来形象的轮廓和阴影',53:'俯身时的焦点与面部阴影',54:'垂眼与第一次道歉的停顿',55:'第二次道歉时的抬眼与收口',56:'回应时的眼神和呼吸',57:'后退时的景深与负空间',58:'最后一口气与金砂余光',59:'保留心声与表情的时间差',60:'保留片尾时长、字幕与声轨'}
focus2={1:'与第一集眼表反光和鳞片纹理衔接',2:'龙爪与青铜日晷的接触',3:'重用第一集山峰与林线',4:'龙首的焦点与角质层反光',5:'金砂消散与群龙轮廓',6:'树冠、山脊及远雾层次',7:'前景叶片与远处灯光的分离',8:'节庆灯光与远景空气透视',9:'树干、根须和水面的空间层次',10:'嫩叶的逆光与背景虚化',11:'金属与晶体的亮度',14:'手部、胸针与背景焦点',23:'背影的发丝与布料层次',25:'廊桥前后景分离',26:'散页的运动层次与人物轮廓',27:'转动机位，减少纸页连续遮脸',28:'落眼时散页从面前离开',32:'血滴与人物的远近层次',33:'让投影光圈避开面部和口型',34:'光圈与人物的亮暗层次',36:'投影符号与血滴的空间关系',38:'保持符文的分层和亮度',40:'保留剧情闪白，检查前后轮廓',41:'碎片离开时手与背景的层次',43:'血滴和掌心之间的虚实',51:'桌面光色与三人站位',52:'节庆光源与林地入口的色彩过渡',54:'视线、指尖与萤火的关系',55:'林地初遇时兜帽和石珠的轮廓',58:'触肩前的距离与视线',59:'五指分次贴肩，肩与颈部稍后响应',60:'指尖离肩，萨尔抬头',61:'脚掌落稳前先移重心，衣装和石珠跟随',62:'停稳后余摆衰减，致歉时的停顿和收口',66:'保留深水回忆的冷调与剪影',67:'保持水面与手的剪影分离',71:'取土动作与苔藓的遮挡关系',72:'持土姿势和手腕转向的准备',73:'拉远机位，校正肩部和掌宽比例',74:'右前臂向左带动翻腕，土块从掌缘离手',75:'补回萨尔左掌及护腕，移焦至伊瑟拉',76:'机位越过指节，从泥土移焦到眼睛',77:'泥土保持在掌心，弱化后方右手',78:'颈部肤色、发丝和羽毛的受光',81:'先低头看土，再放松眉间和嘴角',82:'释然后的抬眼，念珠保持自然摆幅',83:'笑意渐退，进入答话时的停顿',84:'保持笑意与原声收口',85:'四指依次收拢，拇指从外侧扣住',86:'拳心与泥土同步，抬头答话',87:'呼吸时两人和衣装的轮廓',88:'合眼前的微表情与环境光',89:'根须渐隐前的空间关系',90:'根须和远景光线的节奏',91:'保留回声和投影的时间点',92:'厅堂轮廓与光环层次',93:'睁眼时的虹膜反光和眼睑运动',94:'保留肩后机位与大厅尺度',95:'片尾灯光、字幕与预告时长'}
revised_blocking={
 (2,59):'伊瑟拉的指尖依次贴住萨尔肩头。她再次唤他。',
 (2,74):'伊瑟拉用右前臂带动手掌向左倾，泥土沿小指一侧落进萨尔左掌。',
 (2,75):'萨尔的左掌托住泥土。焦点移向伊瑟拉，她耐心地等着。',
}
def blocking(k,j,original):return revised_blocking.get((k,j),original)
def tc(f):
 m,n=divmod(f-1,24*60);s,k=divmod(n,24);return f'{m:02}:{s:02}:{k:02}'
def tab(path,data):
 with path.open('w',encoding='utf-8-sig',newline='')as f:
  w=csv.DictWriter(f,fieldnames=list(data[0]));w.writeheader();w.writerows(data)
def read(path):
 with path.open(encoding='utf-8-sig') as f:return list(csv.DictReader(f))
def review():
 records=[];samples=assets/'镜头';samples.mkdir(parents=True,exist_ok=True)
 inputs=read(root/'管理/全剧镜头.csv')
 for k in (1,2):
  s=Stage(k,'master');old=Stage(k)
  d=[r for r in inputs if int(r['集别'])==k]
  assert len(d)==len(s.cuts)-1 and s.cuts==old.cuts and s.cuts[-1]==7200
  for row,(a,b) in zip(d,zip(s.cuts,s.cuts[1:])):
   j=int(row['镜号']);first=a+1;last=b;mid=(a+b)//2+1
   assert int(row['首帧'])==first and int(row['末帧'])==last and tc(first)==row['时码（分秒帧）']
   ids=[first,mid,last]
   for f in ids:
    p=s.d/f'samples/{f:04}.jpg'
    assert p.is_file() and p.stat().st_size>1500,p
    shutil.copyfile(p,samples/f'{k}-{f:04}.jpg')
   note=(focus1 if k==1 else focus2).get(j)
   if note is None:
    if k==1:note='目光、眼睑与鳞片受光' if j in portraits else '龙翼和山巅的明暗层次'
    elif j in portraits2:note='人物眼神、皮肤和发丝受光，检查对白停顿'
    else:note='检查人物调度、光色和相邻对话的衔接'
   camera=bool(np.max(abs(s.U[a:b,3:7,:3]-old.U[a:b,3:7,:3]))>1.e-5 or np.max(abs(s.U[a:b,3,3]-old.U[a:b,3,3]))>1.e-5)
   focus=bool(np.max(abs(s.U[a:b,4:6,3]-old.U[a:b,4:6,3]))>1.e-5)
   records.append({'集别':k,'镜号':j,'镜名':row['镜名'],'章节':row['章节'],'时码':tc(first),'首帧':first,'中帧':mid,'末帧':last,'角色':row['角色'],'复核重点':note,'机位或视场修改':'是'if camera else '保留','焦点或景深修改':'是'if focus else '保留','关联项':row['《萨尔的左掌》关联项'],'取样':'首帧、中帧、末帧','调度':blocking(k,j,row['内容与调度']),'原调度':row['内容与调度']})
 assert len(records)==155
 tab(assets/'镜头复核.csv',records)
 print('shot counts',[(k,len([r for r in records if r['集别']==k]),sum(r['机位或视场修改']=='是' for r in records if r['集别']==k),sum(r['焦点或景深修改']=='是' for r in records if r['集别']==k)) for k in (1,2)])
 return records
if __name__=='__main__':review()
