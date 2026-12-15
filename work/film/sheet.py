from PIL import Image,ImageDraw,ImageFont
from pathlib import Path
import sys
name=sys.argv[1];nx,ny=map(int,sys.argv[2:4]);w=int(sys.argv[4]);h=round(w*9/16)
files=sorted(Path('prev').glob(name+'[0-9][0-9][0-9].jpg'))
for s in range(0,len(files),nx*ny):
 im=Image.new('RGB',(w*nx,h*ny));drawer=ImageDraw.Draw(im)
 for i,p in enumerate(files[s:s+nx*ny]):
  x=i%nx*w;y=i//nx*h
  im.paste(Image.open(p).resize((w,h)),(x,y))
  drawer.text((x+5,y+3),'%02d'%(s+i),font=ImageFont.truetype('/System/Library/Fonts/Supplemental/Arial Bold.ttf',18),stroke_width=2,stroke_fill='black',fill='white')
 im.save('prev/sheet_'+name+'%d.jpg'%(s//(nx*ny)),quality=92)
