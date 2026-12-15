from inspect_book import *
from posixpath import dirname,join,normpath
root=Path(__file__).resolve().parent.parent/'outputs'
eps=sorted((root/'魔兽世界·分册 EPUB').glob('*.epub'))
txts=sorted((root/'魔兽世界·分册 TXT').glob('*.txt'))
merged=next(root.glob('*.txt')).read_text(encoding='utf-8')
assert len(eps)==len(txts)==len(books)==23
assert z.testzip() is None
def tight(t):return re.sub(r'\s','',t)
combined=[p.stem,flat(1),flat(2)]
allfiles=[]; links=0; images=0; ncxlinks=0; uids=set()
for j,(ep,txt,(title,s)) in enumerate(zip(eps,txts,books)):
 assert ep.stem==txt.stem==f'{j+1:02d} {title}'
 with ZipFile(ep) as v:
  assert v.testzip() is None
  assert v.namelist()[0]=='mimetype' and v.infolist()[0].compress_type==0 and v.read('mimetype')==b'application/epub+zip'
  op=ET.fromstring(v.read(ET.fromstring(v.read('META-INF/container.xml')).find('.//{*}rootfile').get('full-path')))
  assert op.find('.//{*}title').text==title
  mf={x.get('id'):x.get('href') for x in op.findall('.//{*}item')}
  assert all('OEBPS/'+f in v.namelist() for f in mf.values())
  sp=[mf[x.get('idref')] for x in op.findall('.//{*}itemref')]
  assert sp==spine[s:books[j+1][1] if j<22 else len(spine)]
  allfiles.extend(sp)
  xmls={f:ET.fromstring(v.read('OEBPS/'+f)) for f in sp+['toc.ncx','content.opf']}
  assert mf[op.find('.//{*}meta[@name="cover"]').get('content')].endswith('jpeg')
  uids.add(op.find('.//{*}identifier').text)
  assert xmls['toc.ncx'].find('.//{*}meta[@name="dtb:uid"]').get('content')==op.find('.//{*}identifier').text
  for f,x in xmls.items():
   for elem in x.iter():
    r=elem.get('src') or elem.get('href')
    if not r:continue
    links+=1
    dest,_,anc=r.partition('#')
    dest=normpath(join(dirname(f),dest)) if dest else f
    assert dest in mf.values(),(f,dest)
    if anc:assert xmls[dest].find(f'.//*[@id="{anc}"]') is not None,(f,r)
    if f=='toc.ncx':
     ncxlinks+=1
     if anc=='chapter-start':assert xmls[dest].find(f'.//*[@id="{anc}"]').text in ['第一章','间奏']
    if elem.tag.endswith('}img'):
     images+=1
     assert v.read('OEBPS/'+dest)==z.read('OEBPS/'+dest)
  local=[f'第{j+1:02d}册　{title}']
  for i,f in enumerate(sp,s):
   orig=''.join(body(i).itertext())
   assert ''.join(xmls[f].find('{*}body').itertext())==orig
   local.append(orig)
  assert tight(''.join(local))==tight(txt.read_text(encoding='utf-8'))
  combined.extend(local)
assert len(uids)==23 and allfiles==spine[3:] and len(allfiles)==722
assert tight(merged)==tight(''.join(combined))
print('Verified',len(eps),'EPUB,',len(txts),'TXT,',len(allfiles),'XHTML sections,',images,'images,',ncxlinks,'nav points,',links,'references,',len(tight(merged)),'nonspace characters')
print(merged[:430])
