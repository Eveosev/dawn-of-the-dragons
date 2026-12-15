from pathlib import Path
from urllib.parse import unquote
from html.parser import HTMLParser
import subprocess as sp, json, re, io, base64, sys, numpy as np, soundfile as sf
from PIL import Image
root=Path(sys.argv[1] if len(sys.argv)>1 else '../stageB').resolve()
links=[]
for p in root.rglob('*.md'):
 t=p.read_text()
 for label,ref in re.findall(r'\[([^\]]*)\]\(([^)]*)\)',t):
  if ref.startswith('https://'):continue
  target=(p.parent/unquote(ref)).resolve()
  assert target.is_file() and target.is_relative_to(root),(p.name,ref)
  links.append((label,ref))
class Page(HTMLParser):
 def handle_starttag(self,tag,attrs):
  for key,v in attrs:
   if key in ['src','href','poster'] and v:
    if v.startswith('data:'):
     with Image.open(io.BytesIO(base64.b64decode(v.split(',')[1]))) as im:im.verify()
    else:
     assert (root/v).is_file(),(tag,v)
     links.append((tag,v))
html=(root/'分镜审片.html').read_text()
Page().feed(html)
data=json.JSONDecoder().raw_decode(html.split('const data=',1)[1])[0]
assert list(map(len,[data['shots'],data['models'],data['cues']]))==[60,4,42]
for kind,total in [('shots',7200),('models',960)]:
 seq=data[kind]
 assert seq[0]['frame']==1 and seq[-1]['last']==total
 for i,item in enumerate(seq):
  assert item['id']==i+1 and item['frame']-1==round(item['a']*24) and item['last']==round(item['b']*24)
  if i>0:assert item['frame']==seq[i-1]['last']+1
  with Image.open(io.BytesIO(base64.b64decode(item['src'].split(',')[1]))) as im:im.verify()
assert len(list((root/'角色资产库/角色设定').glob('*.jpg')))==5
for p in root.rglob('*.jpg'):
 with Image.open(p) as im:im.verify()
code=list(root.rglob('*.py'))
for p in code:compile(p.read_text(),str(p),'exec')
assert len(list(root.rglob('*.blend')))==3
assert len(re.findall(r'^\| \d\d ',(root/'制作资料/分集计划.md').read_text(),re.M))==31
assert len(re.findall(r'^### \d\d',(root/'制作资料/01 独归者 · 剧本与分镜.md').read_text(),re.M))==60
print('Checked links',len(links),'scripts',len(code),'64 thumbnails, 7 images and 31-episode outline',flush=True)
for key,w,h,d,ch in [('01 独归者.mp4',3840,2160,300,12),('角色资产库/造型室 · 四龙.mp4',3840,2160,40,0),('制作资料/两版造型 · 动态对照.mp4',3840,1360,20,0),('制作资料/独归者 · 1080p 审片版.mp4',1920,1080,300,12)]:
 if len(sys.argv)>2 and '1080p' in key:continue
 p=root/key
 inf=json.loads(sp.check_output(['ffprobe','-v','error','-show_streams','-show_chapters','-show_format','-of','json',p]))
 v,a=inf['streams'][:2]
 assert (v['codec_name'],v['width'],v['height'],v['avg_frame_rate'],int(v['nb_frames']))==('h264',w,h,'24/1',d*24)
 assert abs(float(v['duration'])-d)<.001
 assert a['codec_name']=='aac' and a['channels']==2 and a['sample_rate']=='48000'
 assert abs(float(a['duration'])-d)<.01 and len(inf['chapters'])==ch
 if ch:
  chapters=inf['chapters']
  assert float(chapters[0]['start_time'])==0 and float(chapters[-1]['end_time'])==d
  for j,c in enumerate(chapters[1:]): assert abs(float(c['start_time'])-float(chapters[j]['end_time']))<.001
 print(key,w,h,d,'s',v['nb_frames'],'frames',a['duration'],'s',len(inf['chapters']),'chapters')
print('BUNDLE OK')
