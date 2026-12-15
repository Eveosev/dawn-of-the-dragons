"""Small contiguous shot groups, checked as they finish. Retain each group for notes and re-takes."""
import os,subprocess as sp,sys,json
from pathlib import Path
from film_render import encode
clips=Path("rush33");clips.mkdir(exist_ok=True)
marks=[0,900,1604,2322,3119,3936,4295,4816,5364,6038,6666,7200]
order=[9,8,6,7,10,0,1,2,3,4,5]
def status(dst,start,n):
 result=sp.run(['ffprobe','-v','error','-select_streams','v:0','-show_entries','stream=height,width,nb_frames,r_frame_rate,duration,codec_name,pix_fmt,color_space','-of','json',str(dst)],check=True,stdout=sp.PIPE)
 r=json.loads(result.stdout)['streams'][0]
 assert (int(r['nb_frames']),r['width'],r['height'],r['r_frame_rate'],r['codec_name'],r['color_space'])==(n,3840,2160,'24/1','h264','bt709'),r
 assert abs(n/24.-float(r['duration']))<.000001
 sp.run(['ffmpeg','-nostdin','-v','error','-xerror','-threads','5','-i',str(dst),'-map','0:v:0','-f','null','-'],check=True)
 print('verified',dst.name,start,n,dst.stat().st_size,flush=True)
def f(i):return clips/('take%03d.mp4'%(i+1))
def film():
 assert set(marks).issubset(set(map(int,Path('episode.cuts').read_text().split())))
 assert 'active matrices' in Path('precision33.log').read_text() and 'not visible []' in Path('precision33.log').read_text()
 os.environ['SHUTTER']='0.446'
 for i in order:
  a,z=marks[i:i+2];dst=f(i)
  if dst.exists():
   status(dst,a,z-a);continue
  print('take',i+1,'frames',a+1,z,flush=True)
  tmp=clips/('build%03d-%d.mp4'%(i+1,os.getpid()))
  encode('master',tmp,a,z-a,16,8192,3840,'x264')
  status(tmp,a,z-a)
  os.link(tmp,dst)
  tmp.unlink()
def conform():
 path=clips/'assembly.txt'
 assert all(f(i).is_file() for i in order)
 path.write_text(''.join("file '"+f(i).name+"'\nduration %.6f\n"%((marks[i+1]-marks[i])/24) for i in range(len(order))))
 sp.run(['ffmpeg','-nostdin','-v','error','-n','-f','concat','-safe','1','-i',str(path),'-map','0:v:0','-c:v','copy','-video_track_timescale','24000','-movie_timescale','24000','-movflags','+faststart','picture.mp4'],check=True)
 status(Path('picture.mp4'),0,7200)
if __name__=='__main__':
 if 'join' not in sys.argv:film()
 conform()
