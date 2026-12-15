from PIL import Image
import subprocess,sys,os,json
w=int(sys.argv[3]);h=w*9//16
p=subprocess.Popen(['./render',sys.argv[1]+'.mesh',sys.argv[2]+'.anim',str(w),str(h)]+sys.argv[4:],stdout=subprocess.PIPE)
i=0
while True:
 data=p.stdout.read(w*h*4)
 if not data:break
 Image.frombytes('RGBA',(w,h),data).convert('RGB').save('prev/'+sys.argv[2]+'%03d.jpg'%i,quality=96,subsampling=0);i+=1
sys.exit(p.wait())
