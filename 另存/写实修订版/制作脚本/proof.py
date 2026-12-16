"""Delivery checks that run on decoded frames and samples. Reports contain only local, relative paths."""
from player import *
import soundfile as sf
from contextlib import ExitStack
from html.parser import HTMLParser
from urllib.parse import unquote
def mixmatch(k):
 with ExitStack() as ctx:
  dst=ctx.enter_context(sf.SoundFile(work(k)/'decoded.wav'))
  inputs=[ctx.enter_context(sf.SoundFile(p))for p in sorted((kit(k).parent/'音轨').glob('*.flac'))]
  assert len(inputs)==3 and all(t.samplerate==48000 and t.channels==2 for t in [dst]+inputs)
  dot=0.;level=[0.,0.];short=[];pk=0
  for j in range(150):
   x=sum((t.read(96000,dtype='float32',always_2d=True)for t in inputs))
   y=dst.read(96000,dtype='float32',always_2d=True)
   assert len(x)==96000 and len(y)>95000
   x=x[:len(y)]
   xy=np.sum(x*y,dtype='d')
   xx=np.sum(x*x,dtype='d');yy=np.sum(y*y,dtype='d')
   dot+=xy;level[0]+=xx;level[1]+=yy;pk=max(pk,np.abs(y).max())
   if xx>1.:short.append(xy/np.sqrt(max(.00001,xx*yy)))
 corr=dot/np.sqrt(level[0]*level[1])
 print('mix',k,'correlation at original time',round(corr,6),'local min',min(short),'peak',pk,flush=True)
 assert corr>.97
 return {'sameTimeCorrelation':round(float(corr),7),'minActive2s':round(float(min(short)),6),'decodedPeak':float(pk)}
def trial_match():
 x=np.memmap(work(2)/'master.y8','u1','r').reshape(7200,-1)
 y=np.memmap(work(3)/'master.y8','u1','r').reshape(768,-1)
 ref=np.concatenate([x[a-1:b] for a,b in sample])
 err=np.abs(ref.astype('i2')-y)
 diff=np.count_nonzero(err.max(1));print('selected-frame luma differences',diff,err.max(),err.mean())
 assert diff==0
 return int(diff)
def packet_hashes(p,track):
 data=sp.check_output(['ffprobe','-v','error','-select_streams',track,'-show_entries','packet=pts_time,data_hash',
  '-show_data_hash','sha256','-of','json',p],text=True)
 rows=sorted(json.loads(data)['packets'],key=lambda x:float(x['pts_time']))
 assert len(rows)>0 and all(x['data_hash'].startswith('SHA256:') for x in rows)
 return [x['data_hash'] for x in rows]
def packet_match():
 full=packet_hashes(movie(2),'v:0')
 trial=packet_hashes(movie(3),'v:0')
 ref=[x for a,b in sample for x in full[a-1:b]]
 assert len(full)==7200 and len(trial)==len(ref)==768 and ref==trial
 print(len(ref),'unchanged H.264 packets in presentation order')
 return len(ref)
def check_packet_clock(p):
 a=sp.check_output(['ffprobe','-v','error','-select_streams','v:0','-show_entries','packet=pts_time','-of','csv=p=0',p],text=True)
 f=np.sort(np.array([float(v) for v in a.splitlines()]))
 assert np.max(np.abs(f-np.arange(len(f))/24.))<.000003
 return len(f)
def inspect(k):
 m=json.loads((work(k)/'media.json').read_text())
 for res,sz,attr in [('4K',3840,'source'),('1080p',1920,'review')]:
  p=movie(k,res);info=verify(p,k,sz)
  assert check_packet_clock(p)==m['frames']
  assert asset_hash(p)==m[attr]
  v=next(q for q in info['streams'] if q['codec_type']=='video')
  assert v.get('color_primaries')==v.get('color_transfer')==v.get('color_space')=='bt709'
  m[res]=dict(file=str(p.relative_to(out)),bytes=p.stat().st_size,width=sz,height=sz*9//16,rate=24,format='H.264, 4:2:0, BT.709',duration=float(v['duration']),chapters=len(info['chapters']),signal='AAC 48 kHz')
 assert packet_hashes(movie(k),'a:0')==packet_hashes(movie(k,'1080p'),'a:0')
 m['identicalAacInBothEncodes']=True
 if k!=3:
  m['audioVsOriginal']=mixmatch(k)
  caption_record=work(k)/'captions.json'
  if caption_record.is_file():m['captions']=json.loads(caption_record.read_text())
  d=temp/str(k)
  for f in ['verification','mesh-verification','native']:
   m[f]=json.loads((d/(f+'.json')).read_text())
  if k==2:m['contact']=json.loads((d/'master-checks.json').read_text())
 else:
  m['differentFramesAt192x108']=trial_match()
  m['identical4KH264PacketsBySha256']=packet_match()
  script=json.loads((kit(2)/'allcues.json').read_text())
  parts=[]
  for start,end in sample:
   left,right=(start-1)/24,end/24
   assert not any(a<t<b for a,b,*_ in script for t in (left,right))
   nums=[j for j,(a,b,*_) in enumerate(script,1) if left<=a<b<=right]
   parts.append(dict(first=start,last=end,completeCues=nums))
  assert [n for part in parts for n in part['completeCues']]==[36,37,45,46,50,52,53]
  m['sections']=parts
 return m
class HtmlAudit(HTMLParser):
 def handle_starttag(self,t,attrs):
  for a,v in attrs:
   if a in ('href','src','poster') and v and not v.startswith('#'):
    p=out/unquote(v.partition('#')[0])
    assert p.is_file(),str(p)
def verify_index():
 for p in [out/'风格对照.html',out/'审片.html']:
  s=p.read_text()
  h=HtmlAudit();h.feed(s);h.close()
  for x in re.findall('"(?:url|uhd|blend|poster|feedback|high|before|after)":"([^"]+)"',s):assert (out/unquote(x)).is_file(),x
  assert '<script src=' not in s
 for k in [1,2]:
  for f,*_ in pairs[k]:
   for mode in [False,True]:assert (assets/still(k,f,mode)).is_file()
 assert len(list((assets/'镜头').glob('*.jpg')))==465
 assert len(list(assets.glob('*-4K.jpg')))==10
 for doc in out.rglob('*.md'):
  for x in re.findall(r'\]\(([^)]+)\)',doc.read_text()):
   f=doc.parent/unquote(x.partition('#')[0])
   if f.name!='文件哈希.sha256':assert f.is_file(),f
 assert sum(map(len,pairs.values()))==32
 assert len(list((assets/'原返修截图').glob('*.jpg')))==16
 for p in (orig(2)/'制作资料/返修静帧').glob('*.jpg'):
  assert asset_hash(p)==asset_hash(assets/'原返修截图'/(p.name[:4]+'.jpg'))
 assert '32 组' in (out/'审片.html').read_text() and '32 组' in (out/'风格对照.html').read_text()
 for k in (1,2):
  for stem in [epname[k]+'.blend']:
   p=release(k)/stem
   assert p.is_file() and p.stat().st_size>200*1024**2
def save():
 report={epname[k]:inspect(k) for k in [1,2,3]}
 assert sum(report[epname[k]]['captions']['cues'] for k in (1,2))==100
 report["林间对戏"]=json.loads((work(2)/"forest.json").read_text())
 forest=report["林间对戏"]
 assert forest['frames']==2784 and forest['completeCues']==list(range(32,56))
 assert check_packet_clock(out/forest['file'])==forest['frames']
 assert asset_hash(out/forest['file'])==forest['sha256']
 (assets/'校验记录.json').write_text(json.dumps(report,ensure_ascii=False,indent=2))
 verify_index()
 sha=assets/'文件哈希.sha256';records=[]
 for p in sorted(out.rglob('*')):
  if p.is_file() and p!=sha and '__pycache__' not in p.parts and not p.name.startswith('.') and '另存片段' not in p.parts:
   records.append(asset_hash(p)+'  '+str(p.relative_to(out)))
 sha.write_text('\n'.join(records)+'\n')
 print(len(records),'files verified')
if __name__=='__main__':
 if len(sys.argv)>1:
  for i in sys.argv[1:]:print(inspect(int(i)).keys())
 else:save()
