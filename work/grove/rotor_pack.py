from pathlib import Path
from story import OUT
from PIL import Image
import sys,os,base64,io,collections,hashlib
fake='qa' in sys.argv
folio=OUT/'角色资产库'
script=Path('rotor.html').read_text()
partA,partB=script.split('__SHOTS__')
path=folio/'萨尔 · 360° 造型室.html' if not fake else Path('prev/turn-preview.html')
b64=lambda data:base64.b64encode(data)
partA=partA.encode().replace(b'__LINE__',b64((OUT/'制作资料/单句对白/50.wav').read_bytes()))
if fake:
 refs=[]
 for i in range(24):
  name=('q360%03d'%i) if i<12 else ('qslate%03d'%((i-12)*8//12))
  im=Image.open('prev/'+name+'.jpg')
  w,h=im.size;im=im.crop(((w-h)//2,0,(w+h)//2,h)).resize((572,572))
  out=io.BytesIO();im.save(out,'WEBP',quality=70)
  refs.append(out.getvalue())
keys=set()
with open(path.with_suffix('.assembling'),'wb') as out:
 out.write(partA)
 for i in range(480):
  if fake:raw=refs[(i//120)*6+int(i%120/20)]
  else:
   raw=Path('rotor/%03d.webp'%i).read_bytes()
   im=Image.open(io.BytesIO(raw));im.load();assert im.size==(1344,1344)
   keys.add(hashlib.sha256(raw).digest())
  if i:out.write(b'|')
  out.write(b64(raw))
 out.write(partB.encode())
if not fake:assert len(keys)==480
os.replace(path.with_suffix('.assembling'),path)
print(path,path.stat().st_size,len(keys))
