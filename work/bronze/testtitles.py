import subprocess as sp,os,sys
from PIL import Image
W=int(sys.argv[1]);H=W*9//16
for base,stamps,times in [('master','titles',[4.,14.75,24.,43.,59.57,68.9,74.,103.75,114.9,133.,151.89,172.5,189.16,230.36,269.68,282.85,292.,297.33]),('cast','cards',[1.3,14.4,27,33.3])]:
 for i,t in enumerate(times):
  r=sp.run(['./render',base+'.mesh',base+'.anim',str(W),str(H),'4','4096',str(round(24*t)),'1'],stdout=sp.PIPE,env={**os.environ,'FILM_TITLES':stamps+'.bin'},check=True)
  Image.frombytes('RGBA',(W,H),r.stdout).convert('RGB').save('prev/mix%03d.jpg'%(i+(0 if base=='master' else 18)),quality=96,subsampling=0)
