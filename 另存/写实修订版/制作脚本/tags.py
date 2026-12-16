"""Restore explicit BT.709 primaries and transfer in H.264 VUI by stream copy when required by the installed FFmpeg."""
from media import *
def check_tags(k):
 target=movie(k);cache=temp/str(k)/('movie' if k==1 else 'parts')
 assert target.samefile(cache/'finished.mp4') or ((cache/'tagged.mp4').exists() and target.samefile(cache/'tagged.mp4'))
 v=json.loads(sp.check_output(['ffprobe','-v','error','-select_streams','v:0','-show_streams','-of','json',target]))['streams'][0]
 if v.get('color_transfer')==v.get('color_primaries')=='bt709':
  verify(target,k);return
 dest=cache/'tagged.mp4'
 sp.run(['ffmpeg','-v','error','-xerror','-nostdin','-n','-i',target,'-map','0:v:0','-map','0:a:0','-map_metadata','0','-map_chapters','0',
   '-c','copy','-bsf:v','h264_metadata=colour_primaries=1:transfer_characteristics=1:matrix_coefficients=1:video_full_range_flag=0','-color_primaries','bt709','-color_trc','bt709','-colorspace','bt709',
   '-color_range','tv','-video_track_timescale','24000','-movie_timescale','24000','-movflags','+faststart',dest],check=True)
 verify(dest,k)
 link=cache/'tagged-link.mp4';os.link(dest,link)
 assert target.samefile(cache/'finished.mp4')
 os.replace(link,target)
if __name__=='__main__':check_tags(int(sys.argv[1]))
