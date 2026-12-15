from inspect_book import *
from xml.sax.saxutils import escape
from zipfile import ZIP_DEFLATED,ZIP_STORED
from uuid import uuid5,NAMESPACE_URL
from posixpath import normpath, join, dirname
out=Path(__file__).resolve().parent.parent/'outputs'
ep=out/'魔兽世界·分册 EPUB'
tx=out/'魔兽世界·分册 TXT'
for d in [ep,tx]: d.mkdir(exist_ok=True)
def compact(t):
 return re.sub(r'\s+','',t)
def plain(b):
 paras=[]
 for x in b:
  for br in x.findall('.//{*}br'):
   br.text='\n'
  t=''.join(x.itertext())
  t='\n'.join(l.strip() for l in t.splitlines() if l.strip())
  if t:
   if paras and (x.tag.endswith(('}h1','}h2','}h4')) or x.get('class')=='calibre4'): paras.append('')
   paras.append(t)
   if x.tag.endswith(('}h1','}h2','}h4')) or x.get('class')=='calibre4': paras.append('')
 return re.sub(r'\n{3,}','\n\n','\n'.join(paras).strip())
def ref(f,r):return normpath(join(dirname(f),r))
def text_of(x):return ''.join(x.itertext()).strip()
def build(k,title,s,e):
 name=f'{k:02d} {title}'
 label=f'第{k:02d}册　{title}'
 pages={spine[i]:get(i) for i in range(s,e)}
 if k==12:
  for i in (308,313,325):
   f=spine[i]
   assert pages[f].count('<h2 class="fragment">')==1
   pages[f]=pages[f].replace('<h2 class="fragment">','<h2 class="fragment" id="chapter-start">')
   toc=spine[s+2]
   pages[toc]=pages[toc].replace('X'*34,f.split('/')[-1]+'#chapter-start',1)
  assert 'X'*34 not in pages[toc]
 nodes={f:ET.fromstring(src).find('{*}body') for f,src in pages.items()}
 texts=[plain(n) for n in nodes.values()]
 txt='\n\n\n'.join([label]+[t for t in texts if t])+'\n'
 assert compact(txt)==compact(label+''.join(flat(i) for i in range(s,e)))
 (tx/(name+'.txt')).write_text(txt,encoding='utf-8')
 front=nodes[spine[s+1]]
 info=dict(text_of(x).split('：',1) for x in front if '：' in text_of(x))
 assert info['书名']==title
 uid='urn:uuid:'+str(uuid5(NAMESPACE_URL,'1083486116/'+name))
 images=sorted({ref(f,img.get('src')) for f,b in nodes.items() for img in b.findall('.//{*}img')})
 styles=sorted({ref(f,link.get('href')) for f,src in pages.items() for link in ET.fromstring(src).findall('.//{*}link')})
 cover=ref(spine[s],nodes[spine[s]].find('.//{*}img').get('src'))
 items={f:('page'+str(i),'application/xhtml+xml') for i,f in enumerate(pages)}
 items.update({f:('img'+str(i),'image/jpeg') for i,f in enumerate(images)})
 items.update({f:('css'+str(i),'text/css') for i,f in enumerate(styles)})
 items['toc.ncx']=('ncx','application/x-dtbncx+xml')
 navigation=[('封面',spine[s]),('版权信息',spine[s+1]),('目录',spine[s+2])]
 for link in nodes[spine[s+2]].findall('.//{*}a'):
  navigation.append((text_of(link),ref(spine[s+2],link.get('href'))))
 navmap=''
 for i,(item,href) in enumerate(navigation,1):
  navmap+=f'<navPoint id="n{i}" playOrder="{i}"><navLabel><text>{escape(item)}</text></navLabel><content src="{href}"/></navPoint>\n'
 nxml=f'''<?xml version="1.0" encoding="UTF-8"?>
<ncx xmlns="http://www.daisy.org/z3986/2005/ncx/" version="2005-1" xml:lang="zh-CN">
<head><meta name="dtb:uid" content="{uid}"/><meta name="dtb:depth" content="1"/><meta name="dtb:totalPageCount" content="0"/><meta name="dtb:maxPageNumber" content="0"/></head>
<docTitle><text>{escape(title)}</text></docTitle>
<navMap>{navmap}</navMap></ncx>'''
 mxml='\n'.join(f'<item id="{key}" href="{f}" media-type="{media}"/>' for f,(key,media) in items.items())
 sxml='\n'.join(f'<itemref idref="{items[f][0]}"/>' for f in pages)
 authors=''.join(f'<dc:creator opf:role="aut">{escape(a)}</dc:creator>' for a in info['作者'].split('　'))
 if '译者' in info:authors+=f'<dc:contributor opf:role="trl">{escape(info["译者"])}</dc:contributor>'
 package=f'''<?xml version="1.0" encoding="UTF-8"?>
<package xmlns="http://www.idpf.org/2007/opf" version="2.0" unique-identifier="uid">
<metadata xmlns:dc="http://purl.org/dc/elements/1.1/" xmlns:opf="http://www.idpf.org/2007/opf">
<dc:title>{escape(title)}</dc:title>{authors}
<dc:language>zh-CN</dc:language><dc:identifier id="uid" opf:scheme="UUID">{uid}</dc:identifier>
<dc:publisher>{info["出版社"]}</dc:publisher><dc:date>{info["出版日期"].replace(".","-")}</dc:date>
<meta name="cover" content="{items[cover][0]}"/>
<meta name="calibre:series" content="魔兽世界官方小说合集典藏版"/><meta name="calibre:series_index" content="{k}"/>
</metadata><manifest>{mxml}</manifest>
<spine toc="ncx">{sxml}</spine>
<guide><reference type="cover" title="封面" href="{spine[s]}"/><reference type="toc" title="目录" href="{spine[s+2]}"/><reference type="text" title="正文" href="{spine[s+3]}"/></guide></package>'''
 with ZipFile(ep/(name+'.epub'),'w',compression=ZIP_DEFLATED) as dest:
  dest.writestr('mimetype','application/epub+zip',compress_type=ZIP_STORED)
  dest.writestr('META-INF/container.xml',z.read('META-INF/container.xml'))
  dest.writestr('OEBPS/content.opf',package)
  dest.writestr('OEBPS/toc.ncx',nxml)
  for f in images+styles: dest.writestr('OEBPS/'+f,z.read('OEBPS/'+f))
  for f,src in pages.items():
   section=next((t for t,l in navigation if l.split('#')[0]==f),title)
   src=src.replace('<title>未知</title>','<title>'+escape(section)+'</title>')
   dest.writestr('OEBPS/'+f,src)
 print(k,title,len(compact(txt)),len(images),len(navigation))
 return txt
alltext=[p.stem,plain(body(1)),plain(body(2))]
for j,(title,s) in enumerate(books):
 e=books[j+1][1] if j+1<len(books) else len(spine)
 alltext.append(build(j+1,title,s,e).rstrip())
(out/(p.stem+'.txt')).write_text('\n\n\n\n'.join(alltext)+'\n',encoding='utf-8')
