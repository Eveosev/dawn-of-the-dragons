import numpy as np,subprocess as sp
from pathlib import Path
src=Path('../../outputs/巨龙的黎明·第一集')/'01 独归者.mp4'
def vid(p,t,num):
 r=sp.check_output(['ffmpeg','-v','error','-ss',str(t),'-i',p,'-frames:v',str(num),'-an','-vf','scale=512:288','-pix_fmt','gray','-f','rawvideo','pipe:1'])
 return np.frombuffer(r,dtype=np.uint8).reshape(-1,288,512).astype('f')
test=vid('kit-check.mp4',0,75);ref=vid(src,58,108)
for i in [0,3,10,19,22,32,42,52,60,65,70,74]:
 dif=abs(test[i]-ref).mean((1,2))
 print(i,i+20,np.argmin(dif),np.round(dif[i+18:i+23],3))
