"""Episode delivery, with every cut timestamp, sound and image held to the Blender timeline."""
import sys,os,json,subprocess as sp,re,math
from pathlib import Path
import numpy as np
from PIL import Image
import soundfile as sf
from audio_verify import muxed
stage=Path('../stage02')
title='世界之树下'
movie=stage/('02 '+title+'.mp4')
review=stage/'制作资料'/(title+' · 1080p 审片版.mp4')
source=Path('picture.mp4')
master=Path('master.wav')
meta=Path('chapters.ffmeta')
def metadata(p):
 return json.loads(sp.check_output(['ffprobe','-v','error','-show_streams','-show_format','-show_chapters','-of','json',str(p)]))
def packetcheck(p,n):
 out=sp.check_output(['ffprobe','-v','error','-select_streams','v:0','-show_packets','-show_entries','packet=pts,dts,duration,size,flags','-of','json',str(p)])
 pack=json.loads(out)['packets']
 assert len(pack)==n and min(int(q['size']) for q in pack)>0
 pts=np.array([int(q['pts']) for q in pack])
 dts=np.array([int(q['dts']) for q in pack])
 length=np.array([int(q['duration']) for q in pack])
 expected=np.arange(len(pts))*1000
 assert np.array_equal(np.sort(pts),expected), (p,pts[:5],pts[-5:],np.where(np.sort(pts)!=expected)[0][:8])
 assert np.all(np.diff(dts)==1000) and np.all(length==1000)
 assert 'K' in pack[0]['flags']
 return sum(int(q['size']) for q in pack),int(sum('K' in q['flags'] for q in pack))
def verify(p,width,frames=7200,with_audio=True,chapters=True):
 m=metadata(p);video=[s for s in m['streams'] if s['codec_type']=='video'];audio=[s for s in m['streams'] if s['codec_type']=='audio']
 assert len(video)==1 and len(audio)==int(with_audio)
 duration=frames/24
 v=video[0]
 assert (v['width'],v['height'],v['codec_name'],v['pix_fmt'],v['color_space'])==(width,width*9//16,'h264','yuv420p','bt709')
 assert v['time_base']=='1/24000' and int(v['start_pts'])==0 and int(v['duration_ts'])==frames*1000
 assert v['avg_frame_rate']==v['r_frame_rate']=='24/1' and int(v['nb_frames'])==frames
 assert abs(float(m['format']['duration'])-duration)<.00101
 size,keys=packetcheck(p,frames)
 if with_audio:
  a=audio[0];assert a['codec_name']=='aac' and a['sample_rate']=='48000' and a['channels']==2
  assert abs(float(a['start_time']))<.0001 and abs(float(a['duration'])-duration)<.0001
  assert a['tags']['language']=='zho'
 if chapters:
  keys0=re.findall('START=(\\d+)\\nEND=(\\d+)\\ntitle=([^\\n]+)',meta.read_text())
  assert len(m['chapters'])==len(keys0)==12
  for c,(a,b,t) in zip(m['chapters'],keys0):
   assert t==c['tags']['title']
   assert abs(float(c['start_time'])-int(a)/24000)<.0011 and abs(float(c['end_time'])-int(b)/24000)<.0011
 print('Verified',p,width,frames,'frames,',keys,'keys,',size,'video bytes,',len(m['chapters']),'chapters, duration',duration,flush=True)
 return size
def wrap(dst,low=False):
 if dst.exists():
  verify(dst,1920 if low else 3840)
  return
 out=Path('final-view.tmp.mp4' if low else 'final-master.tmp.mp4')
 assert not out.exists()
 cmd=['ffmpeg','-nostdin','-n','-v','error','-xerror','-threads','7','-i',str(source),'-i',str(master),'-f','ffmetadata','-i',str(meta),'-map','0:v:0','-map','1:a:0','-map_metadata','2','-map_chapters','2']
 if low:
  cmd+=['-filter_threads','5','-vf','scale=1920:1080:flags=lanczos+accurate_rnd+full_chroma_int:in_color_matrix=bt709:out_color_matrix=bt709:in_range=tv:out_range=tv,format=yuv420p','-c:v','libx264','-pix_fmt','yuv420p','-preset','medium','-crf','18.7','-maxrate','14M','-bufsize','24M','-g','48','-profile:v','high','-threads','8','-x264-params','aq-mode=3:aq-strength=0.79:deblock=-1,-1','-metadata','title=巨龙的黎明 第二集 世界之树下 · 1080p 审片','-color_primaries','bt709','-color_trc','bt709','-colorspace','bt709','-color_range','tv']
 else:cmd+=['-c:v','copy']
 cmd+=['-video_track_timescale','24000','-movie_timescale','24000','-c:a','aac','-ar','48000','-b:a','256k' if low else '320k','-metadata:s:a:0','language=zho','-metadata:s:a:0','title=普通话','-metadata:s:a:0','handler_name=普通话 · 立体声','-movflags','+faststart',str(out)]
 print('Encoding',dst,flush=True)
 sp.run(cmd,check=True)
 total=verify(out,1920 if low else 3840)
 if not low:assert packetcheck(source,7200)[0]==total
 audio=muxed(out)
 Path('final-audio'+('1080' if low else '2160')+'.json').write_text(json.dumps(audio))
 assert not dst.exists()
 os.link(out,dst);out.unlink()
 print('Ready',dst,dst.stat().st_size,flush=True)
def loudness(p):
 proc=sp.run(['ffmpeg','-nostdin','-hide_banner','-nostats','-i',str(p),'-map','0:a','-vn','-af','ebur128=peak=true','-f','null','-'],check=True,stderr=sp.PIPE,text=True)
 stats=proc.stderr.split('Summary:')[-1]
 print('Loudness',p,stats[:354].strip(),flush=True)
 lu=float(re.search('I:\\s+(-?[^ ]+) LUFS',stats)[1])
 tp=float(re.search('Peak:\\s+(-?[^ ]+) dBFS',stats)[1])
 assert -16.5<lu<-15.4 and tp<0.
 return lu,tp
def inspect(p,dest,offset=0,total=7200):
 # Decode the entire picture. At every cut match an actual frame against the earlier independent still.
 ref=np.loadtxt('pan34.list',int).reshape(-1)
 idx={int(k-offset):i for i,k in enumerate(ref) if offset<=k<offset+total}
 charts=json.loads(Path('review.json').read_text())['shots']
 cuts=[q['frame']-1-offset for q in charts if offset<q['frame']<=offset+total]
 assert len(cuts)==len(idx)
 w=320;h=180
 cmd=['ffmpeg','-v','error','-nostdin','-xerror','-threads','6','-i',str(p),'-map','0:v:0','-an','-filter_threads','4','-vf',f'scale={w}:{h}:flags=area+accurate_rnd:in_color_matrix=bt709:in_range=tv:out_range=pc,format=rgb24','-pix_fmt','rgb24','-c:v','rawvideo','-threads','1','-fps_mode','passthrough','-f','rawvideo','pipe:1']
 proc=sp.Popen(cmd,stdout=sp.PIPE)
 rows=[];prev=None;match=[];thumbs=[]
 for frame in range(total):
  data=proc.stdout.read(w*h*3)
  if len(data)!=w*h*3:raise ValueError(('truncated',frame,len(data)))
  a=np.frombuffer(data,'u1').reshape(h,w,3)
  g=a.astype('f')@np.array([.2126,.7152,.0722],'f')
  delta=(float(np.mean(abs(g-prev))) if prev is not None else -1.)
  rows.append([frame+offset+1,round(float(g.mean()),4),round(float(g.std()),4),round(delta,5)])
  prev=g
  if frame not in idx:continue
  i=idx[frame]
  pic=Image.open('prev/pan34%03d.jpg'%i).convert('RGB').resize((w,h),Image.Resampling.LANCZOS)
  orig=np.asarray(pic,dtype='f')@np.array([.2126,.7152,.0722],'f')
  def cool(y):return y[6:141,8:w-8]
  f0=cool(g);f1=cool(orig)
  err=float(abs(f0-f1).mean());sd=float(f1.std())
  score=float(np.corrcoef(f0.ravel(),f1.ravel())[0,1]) if sd>.01 and f0.std()>.01 else None
  match.append([i+1,frame+offset+1,round(err,3),round(score,5) if score is not None else None])
  thumbs.append(a.copy())
  if i%16==15:print('checked frames',frame+1,'/',total,flush=True)
 assert not proc.stdout.read(1)
 assert proc.wait()==0
 assert len(match)==len(idx)
 print('check',p,'all frames',total,'largest errors',sorted(match,key=lambda x:-x[2])[:6],flush=True)
 print('flat frames',len([q for q in rows if q[2]<.8]),'identical frames',len([q for q in rows if q[3]==0.]),flush=True)
 Path(dest+'.json').write_text(json.dumps({'samples':match,'frames':rows}))
 # Sheet from the actual encoded movie for internal editorial checks.
 for k in range(0,len(thumbs),16):
  page=thumbs[k:k+16]
  board=Image.new('RGB',(4*w,(len(page)+3)//4*h))
  for j,u in enumerate(page):board.paste(Image.fromarray(u),(j%4*w,j//4*h))
  board.save('prev/'+dest+'_%d.jpg'%(k//16),quality=94,subsampling=0)
 return rows,match
if __name__=='__main__':
 argv=sys.argv[1:]
 if argv and argv[0]=='rush':
  from sustain import marks
  for item in argv[1:]:
   q=int(item)
   p=Path('rush33/take%03d.mp4'%q)
   a,b=marks[q-1:q+1]
   verify(p,3840,b-a,False,False)
   inspect(p,'rushcheck'+str(q),a,b-a)
 elif argv and argv[0]=='dialogue':
  print(loudness(Path('prayer34.mp4')))
 else:
  assert sf.info(master).frames==48000*300
  verify(source,3840,7200,False,False)
  wrap(movie);loudness(movie)
  wrap(review,True);loudness(review)
  inspect(review,'previewQA')
  inspect(movie,'pictureQA')
  print('Finished all checks.',flush=True)

