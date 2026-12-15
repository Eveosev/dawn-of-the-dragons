from film_render import *
env={**os.environ,'FILM_CUTS':'episode.cuts','FILM_TITLES':'titles.bin'}
cmd=['./render','master.mesh','master.anim','3840','2160','4','6144','1752','48']
r=sp.Popen(cmd,stdout=sp.PIPE,env=env)
ref=sp.Popen(['ffmpeg','-v','error','-n','-f','rawvideo','-s','3840x2160','-pix_fmt','rgba','-r','24','-i','pipe:0','-vf','scale=out_color_matrix=bt709:out_range=tv:flags=bicubic+accurate_rnd+full_chroma_int,format=yuv420p','-c:v','rawvideo','raw48.yuv'],stdin=r.stdout)
r.stdout.close()
assert not ref.wait() and not r.wait()
for fmt in ['hevc','x264','h264']:
 p=Path('comp-'+fmt+'.mp4')
 if not p.exists():continue
 for filt in ['ssim','psnr']:
  v=sp.run(['ffmpeg','-nostdin','-hide_banner','-s','3840x2160','-pix_fmt','yuv420p','-f','rawvideo','-r','24','-i','raw48.yuv','-i',str(p),'-filter_complex',f'[1:v]format=yuv420p[dis];[0:v][dis]{filt}','-f','null','-'],capture_output=True,text=True)
  print(fmt,filt,v.stderr.splitlines()[-1])
