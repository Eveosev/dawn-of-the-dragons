from PIL import Image,ImageDraw,ImageFont
from pathlib import Path
o=sorted(Path('prev').glob('episode[0-9][0-9][0-9].jpg'))
a=Image.new('RGB',(1392,1560))
for j,path in enumerate(o):
 im=Image.open(path).resize((232,130))
 d=ImageDraw.Draw(im);d.text((5,4),str(j+1),stroke_fill='black',stroke_width=2)
 a.paste(im,(j%6*232,j//6*130))
a.crop((0,0,1392,1300)).save('prev/filmstrip.jpg',quality=93)
