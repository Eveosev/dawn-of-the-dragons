"""Render a section of the episode or turntable with the native Metal engine. UHD, 24p, SDR, BT.709."""
import subprocess as sp,os,sys,time,shlex
from pathlib import Path
def encode(base,out,start=0,count=7200,aa=8,S=6144,w=3840,codec='hevc',clean=False,title=True):
 h=w*9//16
 env=os.environ.copy()
 env['FILM_CUTS']='sample.cuts' if base.startswith('sample') else 'turn.cuts' if base=='cast' else 'episode.cuts'
 if title:env['FILM_TITLES']='sample.bin' if base.startswith('sample') else 'cards.bin' if base=='cast' else 'clean.bin' if clean else 'titles.bin'
 cmd=['./render',base+'.mesh',base+'.anim',str(w),str(h),str(aa),str(S),str(start),str(count)]
 enc=['ffmpeg','-nostdin','-v','error','-n','-f','rawvideo','-video_size',f'{w}x{h}','-pixel_format','rgba','-framerate','24','-i','pipe:0','-an']
 fmt='p010le' if codec=='hevc' else 'yuv420p'
 enc+=['-filter_threads','5','-vf','scale=out_color_matrix=bt709:out_range=tv:flags=bicubic+accurate_rnd+full_chroma_int,format='+fmt,'-color_primaries','bt709','-color_trc','bt709','-colorspace','bt709','-color_range','tv']
 if codec=='hevc':
  enc+=['-c:v','hevc_videotoolbox','-profile:v','main10','-tag:v','hvc1','-spatial_aq','1','-b:v','39M' if base!='cast' else '27M','-maxrate','75M','-bufsize','110M','-g','48']
 elif codec=='x264':
  enc+=['-c:v','libx264','-preset','medium','-crf','16.1','-maxrate','94M','-bufsize','141M','-threads','7','-profile:v','high','-pix_fmt','yuv420p','-x264-params','aq-mode=3:aq-strength=0.76:deblock=-1,-1','-g','48']
 elif codec=='h264':
  enc+=['-c:v','h264_videotoolbox','-profile:v','high','-b:v','51M','-maxrate','90M','-bufsize','120M','-g','48']
 else:raise ValueError(codec)
 enc+=['-movflags','+faststart','-video_track_timescale','24000','-movie_timescale','24000',str(out)]
 print('Render',shlex.join(cmd),'\nEncode',shlex.join(enc),flush=True)
 if Path(out).exists(): raise FileExistsError(out)
 r=sp.Popen(cmd,stdout=sp.PIPE,env=env)
 e=sp.Popen(enc,stdin=r.stdout);r.stdout.close()
 j=e.wait();k=r.wait()
 if j or k:raise SystemExit('error: ffmpeg %d Metal %d'%(j,k))
 print('finished',out,Path(out).stat().st_size,flush=True)
if __name__=='__main__':
 import argparse
 p=argparse.ArgumentParser()
 p.add_argument('base',choices=['master','cast'])
 p.add_argument('output')
 p.add_argument('--start',type=int,default=0)
 p.add_argument('--count',type=int,default=7200)
 p.add_argument('--aa',type=int,default=8)
 p.add_argument('--width',type=int,default=3840)
 p.add_argument('--shadow',type=int,default=6144)
 p.add_argument('--codec',choices=['x264','hevc','h264'],default='x264')
 p.add_argument('--clean',action='store_true')
 a=p.parse_args()
 encode(a.base,a.output,a.start,a.count,a.aa,a.shadow,a.width,a.codec,a.clean)
