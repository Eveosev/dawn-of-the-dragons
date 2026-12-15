"""Complete 116.25s acting excerpt for the S review, with the final six shot groups used as-is except the fade."""
from finish02 import *
from sustain import marks,f
from audio_verify import cue
opening,closing=3936,6726
segments=[f(i) for i in range(5,10)]
last=f(10)
counts=[marks[i+1]-marks[i] for i in range(5,10)]
tail_count=closing-marks[-2]
assert tail_count==60 and sum(counts)+tail_count==closing-opening==2790
clip=Path('grove52-90.mp4')
def make():
 assert all(p.is_file() for p in segments+[last])
 tail=Path('end90.mp4')
 if not tail.exists():
  # Only the last 60 frames are encoded again. Fade out on the underground tracking shot.
  sp.run(['ffmpeg','-v','error','-nostdin','-n','-xerror','-threads','6','-i',str(last),'-an','-frames:v',str(tail_count),'-filter_threads','4','-vf','fade=t=out:start_frame=39:nb_frames=20','-c:v','libx264','-preset','medium','-crf','13.6','-maxrate','94M','-bufsize','141M','-threads','6','-profile:v','high','-pix_fmt','yuv420p','-x264-params','aq-mode=3:aq-strength=0.76:deblock=-1,-1','-g','48','-color_primaries','bt709','-color_trc','bt709','-colorspace','bt709','-color_range','tv','-video_track_timescale','24000','-movie_timescale','24000','-movflags','+faststart',str(tail)],check=True)
 verify(tail,3840,60,False,False)
 path=Path('scene.txt')
 path.write_text(''.join("file '"+str(p)+"'\nduration %.6f\n"%(n/24.) for p,n in zip(segments+[tail],counts+[tail_count])))
 original,sr=sf.read('master.wav',dtype='float32',start=opening*2000,stop=closing*2000)
 assert sr==48000 and len(original)==2790*2000
 original[:int(sr*.43)]*=np.sin(np.linspace(0,np.pi/2,int(sr*.43)))[:,None]
 original[-sr:]*=np.cos(np.linspace(0,np.pi/2,sr))[:,None]
 sf.write('grove.wav',original,sr,subtype='PCM_24')
 # Preserve the chapter names and the original 24fps timeline.
 info=Path('grove.ffmeta')
 md=[';FFMETADATA1','title=世界之树下 · 萨尔与伊瑟拉','album=巨龙的黎明','comment=第 2 集林间段落 · 取自第 52–90 镜']
 chapters=[('次日清晨',3936),('两声呼唤',4295),('深水',4816),('左掌',5364),('就在眼前',6038),('',closing)]
 for (name,a),(_,b) in zip(chapters,chapters[1:]):
  md+=['[CHAPTER]','TIMEBASE=1/24000','START='+str(1000*(a-opening)),'END='+str(1000*(b-opening)),'title='+name]
 info.write_text('\n'.join(md)+'\n')
 if not clip.exists():
  sp.run(['ffmpeg','-nostdin','-v','error','-n','-f','concat','-safe','1','-i',str(path),'-i','grove.wav','-f','ffmetadata','-i',str(info),'-map','0:v:0','-map','1:a:0','-map_metadata','2','-map_chapters','2','-c:v','copy','-video_track_timescale','24000','-movie_timescale','24000','-c:a','aac','-ar','48000','-b:a','320k','-metadata:s:a:0','language=zho','-metadata:s:a:0','handler_name=普通话 · 立体声','-movflags','+faststart',str(clip)],check=True)
 verify(clip,3840,2790,True,False)
 st=metadata(clip)
 assert len(st['chapters'])==5
 for c,(name,a) in zip(st['chapters'],chapters):
  assert c['tags']['title']==name and abs(float(c['start_time'])-(a-opening)/24)<.001
 audio=muxed(clip,'grove.wav',164.)
 assert [x[0] for x in audio['corr']]==list(range(32,56))
 # The midpoint of shot 90 is on the beginning of the fade.
 frames,pairs=inspect(clip,'groveQA',opening,closing-opening)
 assert len(pairs)==39 and frames[-1][1]<2
 assert all(p[3]>.93 for p in pairs[:-1])
 print('Verified shots 52–90, cues 32–55',clip.stat().st_size,flush=True)
if __name__=='__main__':make()
