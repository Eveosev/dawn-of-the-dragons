"""Local screening copies, deterministic audio joins and per-frame QC. Frame numbers in this module are 1-based."""
from stage import *
import shutil,hashlib,wave
sample=[(4503,4721),(5460,5708),(6039,6158),(6305,6484)]
labels=['触肩与起身','传土与端详','顿悟','握紧与回应']
epname={1:'01 独归者',2:'02 世界之树下',3:'萨尔的左掌'}
def title(k):return epname[k]+(' · 写实修订版' if k!=3 else ' · 32秒试镜')
def movie(k,res='4K'):
 return release(min(k,2))/(title(k)+' '+res+'.mp4')
def work(k):return temp/str(min(k,2))/('trial-QC' if k==3 else 'film-QC')
def probe(p,frames,width):
 data=json.loads(sp.check_output(['ffprobe','-v','error','-show_streams','-show_chapters','-show_format','-of','json',p]))
 v=next(q for q in data['streams'] if q['codec_type']=='video')
 assert (int(v['nb_frames']),v['width'],v['height'],v['r_frame_rate'],v['codec_name'])==(frames,width,width*9//16,'24/1','h264'),v
 assert v['color_space']=='bt709' and v['color_transfer']=='bt709'
 assert abs(float(v['duration'])-frames/24)<1.e-4
 return data
def verify(p,k,width=3840):
 frames=768 if k==3 else 7200
 d=probe(p,frames,width)
 a=next(q for q in d['streams'] if q['codec_type']=='audio')
 assert a['codec_name']=='aac' and int(a['sample_rate'])==48000 and abs(float(a['duration'])-frames/24)<.024,a
 chapters=d['chapters']
 assert len(chapters)==(4 if k==3 else (kit(k)/'chapters.ffmeta').read_text().count('[CHAPTER]')),len(chapters)
 assert abs(float(chapters[-1]['end_time'])-frames/24)<.022,chapters[-1]
 print('verified',p.name,frames,'frames,',len(chapters),'chapters,',a['sample_rate'],'Hz',flush=True)
 return d
def asset_hash(p):
 h=hashlib.sha256()
 with p.open('rb') as f:
  for chunk in iter(lambda:f.read(2**20),b''):h.update(chunk)
 return h.hexdigest()
def sample_audio(picture,output,wd,width=3840):
 # Keep the same three stems and align the selected stretches to the exact 2000 original samples per frame.
 text=[';FFMETADATA1','title=萨尔的左掌 · 32秒试镜','album=巨龙的黎明','comment=选段来自第二集《世界之树下》']
 command=['ffmpeg','-nostdin','-v','error','-xerror','-n','-i',picture]
 for stem in ('01 对白.flac','02 配乐.flac','03 音效.flac'):command+=['-i',kit(2).parent/'音轨'/stem]
 # Blend only music/ambience through each edit. The extra 48 ms at each side comes from the surrounding scene.
 pad=2304
 filt=['[1:a]aresample=48000,asplit=4[s0][s1][s2][s3]',
       '[2:a][3:a]amix=inputs=2:normalize=0:duration=longest,aresample=48000,asplit=4[r0][r1][r2][r3]']
 start=0
 for j,(a,b) in enumerate(sample):
  count=b-a+1;length=count*2000
  text+=['[CHAPTER]','TIMEBASE=1/24000',f'START={start*1000}',f'END={(start+count)*1000}','title='+labels[j]]
  # Picture is a straight cut. Ramp just 9 ms at the edges of the audio to suppress clicks.
  filt.append(f'[s{j}]atrim=start_sample={(a-1)*2000}:end_sample={b*2000},asetpts=PTS-STARTPTS,afade=t=in:ss=0:ns=432,afade=t=out:ss={length-432}:ns=432[a{j}]')
  lo=(a-1)*2000-(pad if j>0 else 0);hi=b*2000+(pad if j<3 else 0)
  filt.append(f'[r{j}]atrim=start_sample={lo}:end_sample={hi},asetpts=PTS-STARTPTS[b{j}]')
  start+=count
 assert start==768
 meta=wd/'left.ffmeta';meta.write_text('\n'.join(text)+'\n')
 filt.append('[a0][a1][a2][a3]concat=n=4:v=0:a=1[voice]')
 prev='b0'
 for j in (1,2,3):
  filt.append(f'[{prev}][b{j}]acrossfade=ns={2*pad}:c1=qsin:c2=qsin[bed{j}]')
  prev=f'bed{j}'
 filt.append('[bed3]afade=t=in:ss=0:ns=2304,afade=t=out:ss=1526400:ns=9600[space]')
 filt.append('[voice][space]amix=inputs=2:normalize=0:duration=longest[track]')
 command+=['-f','ffmetadata','-i',meta,'-filter_complex',';'.join(filt),'-map','0:v:0','-map','[track]','-map_metadata','4','-map_chapters','4',
     '-c:v','copy','-c:a','aac','-ar','48000','-b:a','320k','-metadata:s:a:0','language=zho','-metadata:s:a:0','title=普通话','-video_track_timescale','24000','-movie_timescale','24000','-movflags','+faststart',output]
 sp.run(command,check=True)
 verify(output,3,width)
def publish(src,dst):
 if dst.exists():
  if dst.samefile(src):return
  raise FileExistsError(dst)
 os.link(src,dst)
def hd(k):
 src=movie(k);dest=movie(k,'1080p')
 info=verify(src,k)
 if dest.exists():verify(dest,k,1920);return
 wd=work(k);wd.mkdir(exist_ok=True)
 preview=wd/'screen.mp4';scan=wd/'master.y8';audio=wd/'decoded.wav'
 print('Decoding master and generating',dest.name,flush=True)
 filt='[0:v]split=2[main][check];[main]scale=1920:1080:flags=lanczos+accurate_rnd:in_color_matrix=bt709:out_color_matrix=bt709,format=yuv420p[hd];[check]scale=192:108:flags=area,format=gray[q]'
 sp.run(['ffmpeg','-nostdin','-v','error','-xerror','-y','-threads','4','-i',src,'-filter_complex_threads','4','-filter_complex',filt,
  '-map','[hd]','-map','0:a:0','-map_metadata','0','-map_chapters','0','-c:v','libx264','-preset','fast','-crf','16.8','-threads','5','-pix_fmt','yuv420p','-profile:v','high','-g','48',
  '-x264-params','aq-mode=3:aq-strength=0.78:deblock=-1,-1:colorprim=bt709:transfer=bt709:colormatrix=bt709','-color_primaries','bt709','-color_trc','bt709','-colorspace','bt709','-color_range','tv',
  '-c:a','copy','-video_track_timescale','24000','-movie_timescale','24000','-movflags','+faststart',preview,
  '-map','[q]','-map_chapters','-1','-an','-c:v','rawvideo','-threads','1','-pix_fmt','gray','-f','rawvideo',scan,
  '-map','0:a:0','-vn','-c:a','pcm_s16le',audio],check=True)
 verify(preview,k,1920)
 publish(preview,dest)
def spans(flags):
 k=np.flatnonzero(np.diff(np.r_[0,flags.astype(int),0]))
 return [[int(a+1),int(b)] for a,b in k.reshape(-1,2)]
def scan(k):
 wd=work(k)
 frames=768 if k==3 else 7200
 pf=movie(k,'1080p')
 p=wd/'hd.y8'
 sp.run(['ffmpeg','-nostdin','-xerror','-v','error','-y','-threads','4','-i',pf,'-map','0:v:0','-map_chapters','-1','-vf','scale=192:108:flags=area,format=gray',
         '-threads','2','-pix_fmt','gray','-f','rawvideo',p,'-map','0:a:0','-f','null','-'],check=True)
 a,b=[np.memmap(q,'u1','r').reshape(frames,-1) for q in [wd/'master.y8',p]]
 assert a.shape==b.shape==(frames,192*108)
 mse=[];step=[]
 for i in range(0,frames,144):
  x=a[i:i+144].astype('f');y=b[i:i+144].astype('f')
  mse.extend(((x-y)**2).mean(1))
  first=a[max(0,i-1)].astype('f')
  step.extend(np.abs(np.diff(x,axis=0,prepend=first[None])).mean(1))
 mean=a.mean(1);sig=a.std(1);black=spans((mean<4.2)&(sig<4.0))
 freeze=[x for x in spans(np.array(step)<.007) if x[1]-x[0]>=10]
 with wave.open(str(wd/'decoded.wav'),'rb') as w:
  assert w.getframerate()==48000 and abs(w.getnframes()-frames*2000)<1100
  channels=w.getnchannels();sample_count=w.getnframes()
  rms=[float(np.sqrt(np.mean((np.frombuffer(w.readframes(24000),dtype='<i2').astype(float)/32768)**2))) for i in range(frames//12)]
 assert np.max(rms)>.012
 result=dict(frames=frames,black=black,still=freeze,meanLuma=[round(float(v),2) for v in (mean.min(),mean.mean(),mean.max())],
  minMaxHDMeanSquare=[float(np.min(mse)),float(np.max(mse))],audioSamples=sample_count,audioChannels=channels,
  source=asset_hash(movie(k)),review=asset_hash(pf))
 if k==3:
  result['joins']={str(x):np.round(mean[x-3:x+3],2).tolist()for x in [219,468,588]}
  assert all(np.min(v)>7 for v in result['joins'].values())
 (wd/'media.json').write_text(json.dumps(result,indent=2))
 print('QC',k,result)
if __name__=='__main__':
 for j in map(int,sys.argv[1:]):
  hd(j);scan(j)
