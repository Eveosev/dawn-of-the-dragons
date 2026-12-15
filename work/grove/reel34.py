from sustain import status
from pathlib import Path
import subprocess as sp,json,os
from film_render import encode
def film(base,dst,wav,title,aa=16):
    n=768
    os.environ['SHUTTER']='0.446'
    path=Path(dst+'_v.mp4')
    if not path.exists(): encode(base,path,0,n,aa,8192,3840,'x264')
    status(path,0,n)
    out=Path(dst+'.mp4')
    sp.run(['ffmpeg','-nostdin','-v','error','-n','-i',str(path),'-i',wav,'-map','0:v:0','-map','1:a:0','-metadata','title='+title,'-c:v','copy','-c:a','aac','-ar','48000','-b:a','320k','-metadata:s:a:0','language=zho' if base!='cast' else 'language=und','-movflags','+faststart',str(out)],check=True)
    status(out,0,n)
    data=json.loads(sp.check_output(['ffprobe','-v','error','-show_streams','-of','json',str(out)]))
    assert all(abs(float(s['duration'])-32)<.001 for s in data['streams']) and len(data['streams'])==2
if __name__=='__main__':
 import sys
 if 'cast' not in sys.argv:film('sample34','prayer34','sample.wav','萨尔的左掌 · 林间对白')
 if 'prayer' not in sys.argv:film('cast','cast34','turn.wav','世界之树下 · 五人试镜')
