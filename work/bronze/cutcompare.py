from pathlib import Path
from PIL import Image,ImageDraw,ImageFont
import os,sys,struct,subprocess as sp,numpy as np
from math import sin
frames=[(698,'05   飞越海加尔','前伸的颈部与后掠的长角'),(1198,'09   落地','承重的肩胛、趾节和弯爪'),(1264,'10   提克','外展的浅色双角与细长的眼眶'),(1348,'11   兹里昂','断角和磨损的鳞片'),(1418,'12   诺兹多姆','眉骨、吻部和长须'),(1511,'13   山巅','三头青铜龙同框时的体态'),(1951,'17   斥候队','飞行队列和展开的翼膜'),(5590,'50   永恒之影','与龙王相呼应的轮廓')]
# choose an unbroken 60-frame excerpt from each shot
cuts=list(map(int,Path('episode.cuts').read_text().split()))
frames=[(max(cuts[int(title[:2])-1],min(base,cuts[int(title[:2])]-60)),title,caption) for base,title,caption in frames]
print(frames)
W,H=1920,1080
seq=np.array([b+round(i*min(59,cuts[int(title[:2])]-1-b)/59) for b,title,_ in frames for i in range(60)])
N=len(seq)
for prefix,root in [('first',Path('../film')),('second',Path('.'))]:
 f=root/'master.anim'
 hdr=np.fromfile(f,dtype='u4',count=4)
 buf=np.memmap(f,'f','r',offset=16,shape=(hdr[0],hdr[1]*16+hdr[2]))
 with open(prefix+'.anim','wb') as out:
  out.write(struct.pack('4I',N,*hdr[1:]));buf[seq].tofile(out)
Path('comparison.cuts').write_text(' '.join(str(q) for q in range(0,N+1,60)))
font='/System/Library/Fonts/Supplemental/Songti.ttc'
gold='#dfbf82';silver='#adbec7';ivory='#f5ead7'
def title(j):
 band=Image.new('RGB',(W*2,280),'#0c151e')
 d=ImageDraw.Draw(band)
 def t(x,y,text,sz,col,anchor='lm',weight=1):
  d.text((x,y),text,font=ImageFont.truetype(font,sz,index=weight),fill=col,anchor=anchor)
 t(74,67,'第一版',64,silver);t(W+74,67,'第二版',64,gold)
 t(W*2-72,66,'巨龙的黎明    /    龙族造型',51,ivory,'rm')
 t(74,206,frames[j][1],55,gold)
 t(W+74,207,frames[j][2],48,ivory)
 t(W*2-72,206,f'{j+1:02d}     /     08',44,silver,'rm')
 d.line((0,137,2*W,137),'#957e54',3)
 d.line((0,141,2*W,141),'#635542',2)
 return np.asarray(band)
bands=[title(i) for i in range(len(frames))]
assert len(bands)==8
if '--prepare' in sys.argv:sys.exit()
dst=Path('../stageB/制作资料/两版造型 · 动态对照.mp4')
assert not dst.exists()
proc=[]
for prefix,root in [('first',Path('../film')),('second',Path('.'))]:
 proc.append(sp.Popen(['./render','master.mesh',str(Path(prefix+'.anim').resolve()),str(W),str(H),'4','4096'],cwd=root,stdout=sp.PIPE,env=dict(os.environ,FILM_CUTS=str(Path('comparison.cuts').resolve()))))
enc=sp.Popen(['ffmpeg','-v','error','-nostdin','-n','-f','rawvideo','-pixel_format','rgb24','-s','3840x1360','-framerate','24','-i','pipe:0','-i','turn.wav','-t','20','-af','afade=t=in:d=0.3,afade=t=out:st=18.4:d=1.6','-vf','scale=out_color_matrix=bt709:out_range=tv,format=yuv420p','-threads','5','-c:v','libx264','-preset','fast','-crf','16.8','-color_primaries','bt709','-color_trc','bt709','-colorspace','bt709','-c:a','aac','-b:a','256k','-movflags','+faststart','-metadata','title=巨龙的黎明 · 两版动态造型对照',dst],stdin=sp.PIPE)
screen=np.empty((1360,3840,3),'uint8')
for i in range(N):
 if i%60==0:
  band=bands[i//60];screen[:140]=band[:140];screen[-140:]=band[140:]
 for j,p in enumerate(proc):
  raw=p.stdout.read(W*H*4);assert len(raw)==W*H*4
  screen[140:1220,j*W:(j+1)*W]=np.frombuffer(raw,'u1').reshape(H,W,4)[:,:,:3]
 screen[140:1220,W-5:W+5]=[12,21,30]
 if i%60==26:
  Image.fromarray(screen).resize((1212,430)).save('prev/duo%d.jpg'%(i//60),quality=91)
 enc.stdin.write(screen)
enc.stdin.close()
assert not any([j.wait() for j in proc+[enc]])
print('comparison rendered',dst.stat().st_size)
