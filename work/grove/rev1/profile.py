from slices import *
from PIL import Image,ImageDraw,ImageFont
im=Image.new('RGB',(1200,920),'#141619');g=ImageDraw.Draw(im)
def plot(i,j,xs,box):
 v,f=surf('FM'[i]);v*=1000;cx=j*400;cy=i*460;left,right,bot,top=box;dx=362/(right-left);dy=409/(top-bot)
 def pt(y,z):return (cx+25+dx*(y-left),cy+430-dy*(z-bot))
 for y in np.arange(left,right,5):
  g.line([pt(y,bot),pt(y,top)],fill='#37383a')
  g.text(pt(y,bot),str(y),fill='white')
 for z in np.arange(bot,top,5):
  g.line([pt(left,z),pt(right,z)],fill='#37383a')
  g.text((cx+1,pt(0,z)[1]),str(z),fill='white')
 for x,c in zip(xs,['#ff9374','#7bdaff','#b3fe8a','#efe1b1']):
  p=slice_x(v,f,x)
  for _,y,z in p:
   if left<y<right and bot<z<top:
    u,w=pt(y,z);g.ellipse((u-1.32,w-1.32,u+1.32,w+1.32),c)
for i in range(2):
 plot(i,0,[.2,10,18,23],(-120,-90,-90,-50))
 plot(i,1,[25,33,41,45],(-100,-75,-14,14))
 plot(i,2,[.2,32,55,69],(-145,70,-138,120))
im.save('prev/prof.jpg',quality=95,subsampling=0)
