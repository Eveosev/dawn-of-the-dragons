"""Cross-check the SRT, cue list, packed subtitle masks and decoded HD lettering.
All frame intervals in the compiled titles file are zero-based and half-open.
No OCR or edits are applied. Use only the fully visible interval of each subtitle.
"""
from media import *
import gzip,re
def title_panels(k):
 path=kit(k)/'titles.bin.gz'
 with gzip.open(path,'rb') as fd:
  for _ in range(struct.unpack('I',fd.read(4))[0]):
   a,b,in_f,out_f,x,y,w,h=struct.unpack('8i',fd.read(32))
   if y!=1852 or h!=196:
    fd.seek(w*h*4,1)
    continue
   raw=np.frombuffer(fd.read(w*h*4),'u1').reshape(h,w,4)
   assert 100<x<x+w<3740 and y+h<=2048
   alpha=raw[:,:,3]
   assert max(alpha[0].max(),alpha[-1].max(),alpha[:,0].max(),alpha[:,-1].max())<=5
   def pixels(mask):
    full=np.zeros((h,3840),np.uint8)
    full[:,x:x+w]=mask
    return np.flatnonzero(full.reshape(98,2,1920,2).sum(axis=(1,3))>=3)
   ink=pixels((alpha>=235)&(raw[:,:,0]>=216))
   edge=pixels((alpha>=208)&(raw[:,:,0]<=42))
   assert min(ink.size,edge.size)>120
   yield a,b,in_f,out_f,ink,edge
def seconds(s):
 h,m,sec=s.replace(',','.').split(':')
 return int(h)*3600+int(m)*60+float(sec)
def check(k):
 subs=(kit(k).parent/(epname[k]+'.srt')).read_text(encoding='utf-8-sig').strip()
 rows=[s.splitlines() for s in re.split(r'\n\s*\n',subs)]
 cues=json.loads((kit(k)/('cues.json' if k==1 else 'allcues.json')).read_text())
 panels=list(title_panels(k))
 assert len(rows)==len(cues)==len(panels)==(42 if k==1 else 58)
 marks={};end=0
 for j,(r,q,p) in enumerate(zip(rows,cues,panels),1):
  t0,t1=map(seconds,r[1].split(' --> '))
  a,b,fade,dim,ink,edge=p
  assert int(r[0])==j and ''.join(r[2:])==q[3],j
  assert max(abs(t0-q[0]),abs(t1-q[1]))<=.001 and (a,b)==(round(q[0]*24),round(q[1]*24)),j
  assert end<=a and a+fade<b-dim<=7200
  end=b
  for f in range(a+fade,b-dim):
   marks[f]=(j,ink,edge)
 cmd=['ffmpeg','-nostdin','-hide_banner','-xerror','-v','error','-threads','3','-i',movie(k,'1080p'),
  '-map','0:v:0','-map_chapters','-1','-vf','crop=1920:98:0:926,format=gray','-threads','1','-pix_fmt','gray','-f','rawvideo','pipe:1']
 values=[];bytes_per_frame=1920*98
 with sp.Popen(cmd,stdout=sp.PIPE) as proc:
  try:
   for f in range(7200):
    raw=proc.stdout.read(bytes_per_frame)
    assert len(raw)==bytes_per_frame
    if f not in marks:continue
    j,i,e=marks[f];pixels=np.frombuffer(raw,'u1')
    values.append((float(pixels[i].mean()-pixels[e].mean()),j,f+1))
   assert not proc.stdout.read(1) and not proc.wait()
  finally:
   if proc.poll() is None:proc.terminate()
 assert len(values)==len(marks) and len({x[1]for x in values})==len(cues)
 diff,j,n=min(values)
 obj=dict(cues=len(cues),srtMatches=True,packedTimesMatch=True,opaqueFrames=len(values),
  sample='1920x1080, mean luma difference between solid ink and dark outline, full range 0-255',
  minGap=round(diff,2),atFrame=n,atCue=j,medianGap=round(float(np.median([x[0]for x in values])),2))
 print(obj,flush=True)
 assert diff>75
 (work(k)/'captions.json').write_text(json.dumps(obj,indent=2))
if __name__=='__main__':
 for k in map(int,sys.argv[1:]):check(k)
