from pathlib import Path
from story import OUT as root, people
import json,io,base64
from PIL import Image
prod=root/'制作资料'
sequence=json.load(open('sequence.json'))
voices=json.load(open('allcues.json'))
speakers=people|{'回':'卡雷苟斯 · 回声'}
groups=[
(1,'风里的时沙','青铜龙王把手伸向兹里昂。那只手救不了他。'),
(6,'山脚的庆典','一片烧焦的树皮先长出嫩芽，接下来才让人听见圆桌上的沙漏。'),
(11,'等候','诺兹多姆说起死去的斥候。他最想回去等那些还没有回来的人。'),
(24,'半句话','伊瑟拉想开口挽留。念头好不容易拼成一句话，诺兹多姆已经走远。'),
(29,'两滴血','蓝龙王以为实验会带来转机。奥术的白光熄灭，血滴却又在原处聚拢。'),
(44,'觉醒者','卡雷想到了前所未有的武器。姐姐问起梦境，伊瑟拉只能承认眼前的一片空白。'),
(52,'次日清晨','人声渐远。翅膀上的光把伊瑟拉引到树根深处。'),
(55,'两声呼唤','萨尔听见了山里的动静，却没有听见近在身旁的两声呼唤。'),
(64,'深水','萨尔试着把感知伸出海加尔山。水底越来越安静，连水流也难以分辨。'),
(71,'左掌','伊瑟拉把一把泥土交给萨尔。他们眼前只看得见这一小块土地。'),
(81,'就在眼前','萨尔想起老师的教诲。他说出那几个字时，伊瑟拉的笑容停了半拍。'),
(90,'旧日回声','树根把两人送进不同的方向。卡雷的声音逐渐远去，另一个声音替他把话说完。')]
# 镜头编号按表从一开始。角色仅统计在画面中承担表演或处于焦点的人物。
casting="""
Z/极近景 N/特写 NZ/双人 Z/特写 NZ/远景
-/片名 -/远景 -/推进 -/远景 -/微距
-/特写 NAYK/全景 N/近景 N/特写 N/近景
K/反打 NK/过肩 NYK/中景 N/近景 A/近景
N/近景 NAK/中景 N/背影 Y/近景 N/远景
Y/环绕 Y/近景 Y/近景 AYK/全景 A/近景
K/中景 K/特写 K/近景 AYK/全景 K/近景
AK/特写 A/近景 -/俯拍 K/近景 -/闪白
K/特写 A/近景 K/中景 K/近景 K/特写
AYK/全景 A/近景 Y/近景 Y/近景 A/近景
AYK/俯拍 Y/远景 Y/跟拍 Y/特写 YS/全景
Y/近景 S/近景 YS/双人 YS/特写 S/近景
YS/双人 S/近景 Y/近景 YS/双人 S/近景
S/仰拍 S/主观 S/近景 YS/过肩 Y/近景
Y/特写 Y/近景 YS/双人 YS/特写 Y/近景
S/近景 S/特写 Y/近景 YS/双人 Y/近景
S/近景 YS/双人 Y/近景 S/近景 S/特写
S/近景 YS/双人 Y/近景 YS/俯拍 -/跟拍
-/特写 -/仰拍 Y/极近景 Y/远景 -/片尾
""".split()
def stamp(fr):
 f=round(fr);return f'{f//1440:02d}:{f//24%60:02d}:{f%24:02d}'
def chaptermarks():
 return [(sequence[k-1]['first'],v) for k,v,_ in groups]+[(7200,'')]
def write_meta():
 marks=chaptermarks()
 with open('chapters.ffmeta','w') as f:
  f.write(';FFMETADATA1\ntitle=巨龙的黎明 第二集 世界之树下\nalbum=巨龙的黎明\ncomment=非官方三维动画 · 据《龙王的职责》改编\n')
  for (a,t),(b,_) in zip(marks,marks[1:]):
   f.write('[CHAPTER]\nTIMEBASE=1/24000\nSTART=%d\nEND=%d\ntitle=%s\n'%(a*1000,b*1000,t))
def build():
 assert len(sequence)==len(casting)==95
 assert all(x['last']+1==y['first'] for x,y in zip(sequence,sequence[1:])) and sequence[-1]['last']==7199
 assert [x['first'] for x in sequence]+[7200]==list(map(int,Path('episode.cuts').read_text().split()))
 cues=[dict(id=i,a=a,b=b,name=speakers[r],line=t,end=e,role=r) for i,(a,b,r,t,e) in enumerate(voices,1)]
 script=['# 巨龙的黎明　第二集《世界之树下》','','**5 分钟　｜　95 镜　｜　58 条声音　｜　每秒 24 帧**','',
 '伊瑟拉教萨尔把一把泥土当作起点。萨尔一句无心的感谢，却让她想起自己也有一道解不开的难题。','',
 '## 改编说明','',
 '依据本地第 01 册《巨龙的黎明》楔子〈龙王的职责〉。楔子由马特·伯恩斯撰写。开头回到兹里昂退缩的一瞬，主体从海加尔山庆典讲到伊瑟拉在龙王之厅看见过去。旧日的仪式留在下一集。','',
 '本集让伊瑟拉说出自己的心声。散落的纸页表现她难以组织语言，水下的萨尔表现他延伸感知时的困境。两滴血和奥术轮是卡雷在会议桌上演示的幻象。林间的萤火、纸页与末尾的金环把三段经历接在一起。对白做了缩写与改写。','',
 '三个手部动作贯穿本集。青铜龙王伸爪却被躲开，伊瑟拉伸手却没能挽留他，萨尔最终接住了她递来的土。拍传土的镜头时，萨尔用左掌，伊瑟拉用右手。','',
 '## 读表','',
 '镜头标题依次标明镜号、片内时码与 Blender 首末帧。时码按分、秒、帧计，从 00:00:00 开始，工程从第 1 帧开始。对白列在起声的镜头下，圆括号内的两位编号对应单句录音和字幕。','']
 rows=[];placed=[]
 for i,(x,spec) in enumerate(zip(sequence,casting),1):
  k,kind=spec.split('/');a=x['first'];b=x['last']+1
  actors=[people[ch] for ch in k if ch!='-'];desc=x['desc']
  group=next(g for g in reversed(groups) if i>=g[0])
  row=dict(id=i,name=x['name'],a=a/24,b=b/24,tc=stamp(a),frame=a+1,last=b,actors=actors,kind=kind,desc=desc,group=group[1])
  rows.append(row)
  if i==group[0]:script+=['## %02d　%s'%(groups.index(group)+1,group[1]),'',group[2],'']
  script+=['### %02d　%s　·　%s　（%d–%d）'%(i,row['name'],row['tc'],a+1,b),'',f'**{kind}**　{desc}','']
  for item in cues:
   if a<=item['a']*24<b:
    placed.append(item['id'])
    script+=[f'> {stamp(item["a"]*24)}　**{item["name"]}**　{item["line"]}　[（{item["id"]:02d}）](单句对白/{item["id"]:02d}.wav)','']
 assert placed==list(range(1,59))
 (prod/'02 世界之树下 · 剧本与分镜.md').write_text('\n'.join(script))
 plan=Path('../stageB/制作资料/分集计划.md').read_text().replace('本次拍摄第 1 集。','前两集已拍到伊瑟拉看见旧日的龙王之厅。')
 plan=plan.replace('阿莱克丝塔萨的造型另行设计。','第二集的阿莱克丝塔萨使用独立的凡人形态模型。')
 plan+='- 第 3 集开场承接第 2 集第 94 镜的厅堂与金环。接回林间时，萨尔的左手仍握着泥土，兜帽和念珠沿用第 2 集。\n'
 (prod/'分集计划.md').write_text(plan)
 Path('review.json').write_text(json.dumps(dict(shots=rows,cues=cues),ensure_ascii=False))
 write_meta()
 return rows,cues
if __name__=='__main__':build()
