from pathlib import Path
import gzip,shutil,subprocess,os,hashlib,json,struct
root=Path('../../outputs/巨龙的黎明·第一集')
kit=root/'制作资料'/'重渲染'
kit.mkdir(parents=True,exist_ok=True)
for name in ['renderer.mm','cine.metal','film_render.py','export.py','titles.py','cues.json','episode.cuts','turn.cuts','chapters.ffmeta']:
 shutil.copyfile(name,kit/name)
for fn in ['titles.bin','cards.bin']:
 with open(fn,'rb') as a,gzip.open(kit/(fn+'.gz'),'wb',compresslevel=6) as b:shutil.copyfileobj(a,b)
 print(fn,(kit/(fn+'.gz')).stat().st_size)
with open('titles.bin','rb') as f:
 total=struct.unpack('I',f.read(4))[0]
 cues=json.load(open('cues.json'))
 for j in range(total):
  ba,bb,_,_,x,y,w,h=struct.unpack('8i',f.read(32));f.seek(w*h*4,1)
  if j>=14:
   a,b,r,t,e=cues[j-14]
   if ba!=round(a*24) or bb!=round(b*24):print(j-13,ba,bb,round(a*24),round(b*24),t)
print('panels',total)
p=kit/'转台音乐.flac'
if not p.exists():subprocess.run(['ffmpeg','-nostdin','-v','error','-n','-i','turn.wav','-compression_level','9',str(p)],check=True)
srt=root/'01 独归者.srt'
if srt.exists() and not (root/'制作资料'/srt.name).exists():srt.rename(root/'制作资料'/srt.name)
