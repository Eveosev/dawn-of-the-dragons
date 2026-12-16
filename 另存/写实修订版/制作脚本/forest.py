"""Continuous forest dialogue with the shots either side of the abridged trial."""
from media import *
start,end=3937,6720
count=end-start+1
forest=release(2)/'林间对戏 · 连续审片 1080p.mp4'
def verify_forest(p):
 info=probe(p,count,1920)
 cues=json.loads((kit(2)/'allcues.json').read_text())
 left=(start-1)/24;right=end/24
 assert not any(a<t<b for a,b,*_ in cues for t in [left,right])
 complete=[j for j,(a,b,*_) in enumerate(cues,1) if left<=a<b<=right]
 assert complete==list(range(32,56))
 audio=next(x for x in info['streams'] if x['codec_type']=='audio')
 assert abs(float(audio['duration'])-count/24.)<.024 and audio['sample_rate']=='48000'
 assert len(info['chapters'])==7
 path=work(2)/'forest.y8'
 sp.run(['ffmpeg','-v','error','-xerror','-nostdin','-y','-i',p,'-map','0:v:0','-vf','scale=192:108:flags=area,format=gray',
  '-threads','2','-pix_fmt','gray','-f','rawvideo',path,'-map','0:a:0','-f','null','-'],check=True)
 a=np.memmap(work(2)/'master.y8','u1','r').reshape(7200,108,192)[start-1:end]
 b=np.memmap(path,'u1','r').reshape(count,108,192)
 mae=[]
 for i in range(0,count,96):mae.extend(np.abs(a[i:i+96].astype('f')-b[i:i+96]).mean((1,2)))
 print('Forest',count,'frames, mean and maximum luma difference at 192x108:',np.mean(mae),np.max(mae))
 assert np.max(mae)<3.5
 return {'file':str(forest.relative_to(out)),'frames':count,'first':start,'last':end,'chapters':7,'meanLumaError':float(np.mean(mae)),'maxLumaError':float(np.max(mae)),'completeCues':complete,'duration':count/24,'sha256':asset_hash(p)}
def make():
 d=work(2);meta=d/'forest.ffmeta';tmp=d/'forest.mp4'
 marks=[(3937,'翌日清晨'),(4503,'触肩'),(4620,'致歉'),(4972,'深水'),(5365,'传土'),(6039,'顿悟'),(6486,'呼吸'),(6721,'')]
 txt=[';FFMETADATA1','title=世界之树下 · 林间对戏','album=巨龙的黎明']
 for (f,label),(g,_) in zip(marks,marks[1:]):
  txt+=['[CHAPTER]','TIMEBASE=1/24000',f'START={(f-start)*1000}',f'END={(g-start)*1000}','title='+label]
 meta.write_text('\n'.join(txt)+'\n')
 if not forest.exists():
  cmd=['ffmpeg','-v','error','-xerror','-nostdin','-n','-threads','4','-ss',f'{(start-1)/24.:.12f}','-i',movie(2)]
  for f in sorted((kit(2).parent/'音轨').glob('*.flac')):cmd+=['-i',f]
  mix=f'[1:a][2:a][3:a]amix=inputs=3:normalize=0:duration=longest,atrim=start_sample={(start-1)*2000}:end_sample={end*2000},asetpts=PTS-STARTPTS,afade=t=in:ss=0:ns=576,afade=t=out:ss={count*2000-9600}:ns=9600[m]'
  cmd+=['-f','ffmetadata','-i',meta,'-filter_complex',mix,'-map','0:v:0','-map','[m]','-map_metadata','4','-map_chapters','4',
    '-vf',f'trim=end_frame={count},setpts=PTS-STARTPTS,scale=1920:1080:flags=lanczos+accurate_rnd:in_color_matrix=bt709:out_color_matrix=bt709,format=yuv420p',
    '-c:v','libx264','-preset','fast','-crf','16.8','-threads','5','-pix_fmt','yuv420p','-profile:v','high','-g','48','-x264-params',
    'aq-mode=3:aq-strength=0.78:deblock=-1,-1:colorprim=bt709:transfer=bt709:colormatrix=bt709','-color_primaries','bt709','-color_trc','bt709','-colorspace','bt709','-color_range','tv',
    '-c:a','aac','-ar','48000','-b:a','320k','-metadata:s:a:0','language=zho','-video_track_timescale','24000','-movie_timescale','24000','-movflags','+faststart',tmp]
  sp.run(cmd,check=True)
  report=verify_forest(tmp)
  publish(tmp,forest)
 else:report=verify_forest(forest)
 (d/'forest.json').write_text(json.dumps(report,ensure_ascii=False,indent=2))
if __name__=='__main__':make()
