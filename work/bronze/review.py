import os,sys,subprocess as sp,numpy as np
from PIL import Image,ImageDraw
from lens import cuts,S
base=sys.argv[1] if len(sys.argv)>1 else 'sun'
anim=sys.argv[2] if len(sys.argv)>2 else 'all'
W=512;H=288
os.makedirs('prev/inspect',exist_ok=True)
with open('review.log','w') as log:
 r=sp.Popen(['./render',base+'.mesh',anim+'.anim',str(W),str(H),'1','2048'],stdout=sp.PIPE,stderr=log)
 old=None; stats=[]; jump=[]; shot=-1
 for i in range(7200):
  if i in cuts:old=None;shot+=1
  buf=r.stdout.read(4*W*H)
  if len(buf)!=W*H*4: print('Error at',i);break
  f=np.frombuffer(buf,'uint8').reshape(H,W,4)[::3,::3,:3].astype('float32')
  lum=f[:,:,0]*.299+f[:,:,1]*.587+f[:,:,2]*.114
  dif=abs(f-old) if old is not None else np.zeros(1)
  stats.append((i,i/24,shot,lum.mean(),lum.std(),dif.mean(),(dif>31).mean()))
  if i%6==0 or dif.mean()>13: Image.frombuffer('RGBA',(W,H),buf).convert('RGB').save(f'prev/inspect/{i:04}.jpg',quality=90)
  old=f
 print('done',r.wait(),flush=True)
st=np.array(stats)
np.savetxt('review.tsv',st,delimiter='\t',fmt='%.4f')
for j,row in enumerate(S):
 a=st[st[:,2]==j]
 if not len(a):break
 b=a[np.argmax(a[:,5])]
 if b[5]>max(np.median(a[:,5])*2.4,7.) or a[:,4].min()<10: print('%2d %s at %.3f delta %.1f median %.1f sd_min %.1f at %.2f'%(j,row[1],b[1],b[5],np.median(a[:,5]),a[:,4].min(),a[a[:,4].argmin(),1]))
