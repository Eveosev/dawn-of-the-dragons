from pathlib import Path
from zipfile import ZipFile
from collections import Counter
from xml.etree import ElementTree as ET
import re
import os
package=Path(__file__).resolve().parent.parent
choice=os.environ.get('DAWN_EPUB')
p=Path(choice).expanduser().resolve() if choice else next(iter(sorted((package/'原始合集').glob('*.epub'))),None)
if p is None or not p.is_file():raise FileNotFoundError('拆书时需要原始 EPUB。请还原分册存档或用 DAWN_EPUB 指定合集路径。')
z=ZipFile(p)
opf=ET.fromstring(z.read('OEBPS/content.opf'))
manifest={i.get('id'):i.get('href') for i in opf.findall('.//{*}item')}
spine=[manifest[i.get('idref')] for i in opf.findall('.//{*}itemref')]
ncx=ET.fromstring(z.read('OEBPS/toc.ncx'))
books=[(node.find('.//{*}text').text,spine.index(node.find('{*}content').get('src').split('#')[0])) for node in ncx.findall('.//{*}navPoint')][2:]
def get(i):return z.read('OEBPS/'+spine[i]).decode()
def body(i):return ET.fromstring(get(i)).find('{*}body')
def flat(i):return ' '.join(''.join(body(i).itertext()).split())
if __name__=='__main__':
 print(books,len(spine),spine[:8],spine[-5:])
 print([f for f in z.namelist() if not f.endswith(('.xhtml','.jpeg'))])
 print('fail',end=' ')
 tags=Counter(); pclasses=Counter(); imgs=[]
 for i,f in enumerate(spine):
  try: b=body(i)
  except Exception as e: print(i,e); continue
  tags.update(x.tag.split('}')[1] for x in b.iter())
  pclasses.update(x.tag.split('}')[1]+' '+str(x.get('class')) for x in b)
  if b.find('.//{*}img') is not None:imgs.append(i)
 print(tags, pclasses.most_common(30), 'img', imgs)
 for name,i in books:
  print(i,name,*(flat(j)[:35] for j in range(i,i+4)),sep=' | ')
 for i in [books[0][1]+a for a in range(4)]+[-1]:
  print(i, get(i)[:950])
