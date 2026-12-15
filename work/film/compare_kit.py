import numpy as np,subprocess as sp
from pathlib import Path
src=Path('../../outputs/巨龙的黎明·第一集')/'01 独归者.mp4'
def audio(p,t):
 r=sp.check_output(['ffmpeg','-v','error','-ss',str(t),'-i',p,'-t','3.125','-f','f32le','pipe:1'])
 return np.frombuffer(r,dtype=np.float32)
a=audio('kit-check.mp4',0);b=audio(src,1412/24)
print('audio',len(a),len(b),np.corrcoef(a,b)[0,1])
p=sp.run(['ffmpeg','-hide_banner','-nostats','-ss',str(1412/24),'-t','3.125','-i',src,'-i','kit-check.mp4','-filter_complex','[0:v][1:v]ssim','-an','-f','null','-'],stderr=sp.PIPE)
print(p.stderr.decode().splitlines()[-3:])
