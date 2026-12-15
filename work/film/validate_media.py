import os,sys,numpy as np,subprocess as sp,json
from pathlib import Path
from PIL import Image,ImageDraw
root=Path('../../outputs/巨龙的黎明·第一集')
def validate(f,frames,edit,track):
 label='episode' if frames==7200 else 'cast'
 with open(label+'_ffprobe.json','w') as fo:sp.run(['ffprobe','-v','error','-show_streams','-show_chapters','-show_format','-of','json',str(f)],stdout=fo,check=True)
 data=json.load(open(label+'_ffprobe.json'))
 streams=data['streams'];video=next(a for a in streams if a['codec_type']=='video');audio=next(a for a in streams if a['codec_type']=='audio')
 assert int(video['nb_frames'])==frames and video['width']==3840 and video['height']==2160 and video['avg_frame_rate']=='24/1'
 assert abs(float(audio['duration'])-frames/24)<.001 and audio['sample_rate']=='48000' and audio['channels']==2
 print(label,'video',video['codec_name'],video['nb_frames'],'audio',audio['codec_name'],audio['duration'],data['format']['size'],len(data.get('chapters',[])),flush=True)
 w,h=512,288
 arg=['ffmpeg','-nostdin','-hide_banner','-nostats','-xerror','-v','error','-threads','7','-i',str(f),'-map','0:v:0','-vf',f'scale={w}:{h}:flags=fast_bilinear','-pix_fmt','rgb24','-f','rawvideo','-']
 r=sp.Popen(arg,stdout=sp.PIPE)
 tests=[];prev=None
 os.makedirs('prev/'+label,exist_ok=True)
 checkpoints={round((a+b)/2) for a,b in zip(edit,edit[1:])}
 for i in range(frames):
  buf=r.stdout.read(w*h*3)
  if len(buf)!=w*h*3:raise RuntimeError(i)
  ar=np.frombuffer(buf,'uint8').reshape(h,w,3)
  comp=ar[::4,::4,1].astype('f')
  diff=abs(comp-prev).mean() if prev is not None else -1
  tests.append((i,comp.mean(),comp.std(),diff))
  prev=comp
  if i%24==0 or i in checkpoints:
   im=Image.fromarray(ar);im.save(f'prev/{label}/{i:04d}.jpg',quality=95)
  if i in checkpoints:im.save('prev/%s%03d.jpg'%(label,len([v for v in checkpoints if v<i])),quality=94)
  if i%960==959:print(label,i+1,flush=True)
 assert not r.stdout.read(1) and r.wait()==0
 tests=np.array(tests)
 np.savetxt(label+'-levels.csv',tests,fmt='%.6f',delimiter=',')
 for nom,crit in [('black',tests[:,1]<3),('freeze',(tests[:,3]<.11)&(tests[:,3]>=0)),('white',tests[:,1]>248)]:
  span=np.diff(np.r_[0,crit.astype(int),0])
  print(nom,[(round(x/24,3),round(y/24,3)) for x,y in zip(np.flatnonzero(span==1),np.flatnonzero(span==-1))])
 stats=[]
 for j,(a,b) in enumerate(zip(edit,edit[1:])):
  delta=tests[a+1:b,3]
  m=delta.max()
  if m>max(12,np.median(delta)*2.32):stats.append((j+1,round((a+1+np.argmax(delta))/24,3),round(m,2)))
 print('Transition spikes',stats)
 with open(label+'_loudness.log','w') as fo:
  sp.run(['ffmpeg','-nostdin','-xerror','-nostats','-hide_banner','-i',str(f),'-vn','-map','0:a:0','-af','ebur128=peak=true','-f','null','-'],stderr=fo,check=True)
 print('OK',label)
if __name__=='__main__':
 if 'cast' in sys.argv:validate(root/'角色资产库/造型室 · 四龙.mp4',960,list(map(int,Path('turn.cuts').read_text().split())),1)
 else:validate(root/'01 独归者.mp4',7200,list(map(int,Path('episode.cuts').read_text().split())),1)
