import json,numpy as np,soundfile as sf
import voices
from pathlib import Path
from scipy.signal import resample_poly
x,sr=sf.read('duos/2.wav',dtype='float32')
cues=json.load(open('cues.json'))
def split(points,n):
 raw=[]
 for a,b in points:
  v=x[round(a*sr):round(b*sr)].copy()
  v[:240]*=np.linspace(0,1,240);v[-240:]*=np.linspace(1,0,240)
  raw.append(v)
 x2=np.concatenate(raw);goal=round((cues[n-1][-1]-cues[n-1][0])*.96*sr)
 if len(x2)>goal+25:x2=voices.pace(x2,len(x2)/goal)
 x2=np.pad(x2,(0,max(0,goal-len(x2))))[:goal]
 x2[-360:]*=np.linspace(1.,0.,360)
 sf.write('vo/%02d.wav'%n,x2,sr,subtype='FLOAT')
split([(0,2.053),(2.554,3.653),(4.676,5.603)],23)
split([(6.187,8.226),(9.153,11.04)],24)
p=Path('voices.py')
s=p.read_text().replace('23:.923,25:', '23:.96,24:.96,25:');p.write_text(s)
