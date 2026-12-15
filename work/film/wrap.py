import os,sys,subprocess as sp,json
from pathlib import Path
root=Path('../../outputs/巨龙的黎明·第一集').resolve()
def chapters():
 with open('chapters.ffmeta','w') as f:
  f.write(';FFMETADATA1\ntitle=巨龙的黎明 第一集 独归者\nalbum=巨龙的黎明\ncomment=非官方动画 · 据《龙王的职责》改编\n')
  cuts=[(0,'金砂'),(9.5,'独归者'),(20.5,'海加尔山'),(52.5,'归来的只有他'),(81.08333,'出发之前'),(94.375,'时沙逆流'),(138.75,'同一个法术'),(171.66667,'暮光审判'),(191.5,'谁伤了他'),(227.5,'同一双眼'),(248.916667,'原谅我'),(288.83333,'时沙落尽'),(300,'')]
  for (t,title),(t1,_) in zip(cuts,cuts[1:]):
   f.write('[CHAPTER]\nTIMEBASE=1/24000\nSTART=%d\nEND=%d\ntitle=%s\n'%(round(t*24)*1000,round(t1*24)*1000,title))
def episode():
 chapters()
 out=root/'01 独归者.mp4'
 sp.run(['ffmpeg','-nostdin','-n','-v','error','-i','picture.mp4','-i','master.wav','-f','ffmetadata','-i','chapters.ffmeta','-map','0:v:0','-map','1:a:0','-map_metadata','2','-map_chapters','2','-c:v','copy','-c:a','aac','-ar','48000','-b:a','320k','-metadata:s:a:0','language=zho','-metadata:s:a:0','title=普通话','-movflags','+faststart',str(out)],check=True)
 print('completed',out,out.stat().st_size)
def turn():
 out=root/'角色资产库/造型室 · 四龙.mp4'
 sp.run(['ffmpeg','-nostdin','-n','-v','error','-i','carousel.mp4','-i','turn.wav','-map','0:v','-map','1:a','-metadata','title=龙族造型室 · 四龙','-c:v','copy','-c:a','aac','-ar','48000','-b:a','256k','-movflags','+faststart',str(out)],check=True)
 print('completed',out,out.stat().st_size)
if __name__=='__main__':
 if 'cast' in sys.argv:turn()
 else:episode()
