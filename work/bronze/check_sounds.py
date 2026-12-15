import numpy as np, soundfile as sf, json,wave,re,hashlib
from pathlib import Path
S=Path('../stageB');P=S/'制作资料';A=S/'角色资产库'
spec=json.loads((A/'配音设置.json').read_text())
srt=(P/'01 独归者.srt').read_text(encoding='utf-8-sig').strip().split('\n\n')
cues=json.loads((P/'重渲染/cues.json').read_text())
def milli(t):
 k=list(map(int,re.split('[,:]',t)))
 return ((k[0]*60+k[1])*60+k[2])*1000+k[3]
assert len(srt)==len(cues)==len(spec['cues'])==42
prev=0.
for j,(s,c,d) in enumerate(zip(srt,cues,spec['cues']),1):
 a,b,r,words,tail=c
 assert prev<a<tail<=b<300 and d['text']==words
 n,t,st=s.split('\n')
 assert int(n)==j==d['id'] and st==words
 t0,t1=map(milli,t.split(' --> '))
 assert t0==round(a*1000) and t1==round(b*1000)
 prev=b
 track=(A/d['file']).resolve()
 assert track.parent==(P/'单句对白').resolve() and hashlib.sha256(track.read_bytes()).hexdigest()==d['sha256']
 x,sr=sf.read(track)
 assert 48000==sr and len(x.shape)==1 and abs(len(x)/sr-(tail-a))<.00005
 assert abs(x).max()>.05 and np.isfinite(x).all()
print('SRT, script and all voice recordings aligned',len(cues))
stems=[sf.SoundFile(p) for p in sorted((P/'音轨').glob('*.flac'))]
assert len(stems)==3
for f in stems:assert len(f)==14400000 and f.samplerate==48000 and f.channels==2 and f.subtype=='PCM_24'
err=0;cnt=0
with sf.SoundFile('master.wav') as master:
 for ref in master.blocks(blocksize=48000,dtype='float32'):
  all_stems=sum([r.read(len(ref),dtype='float32') for r in stems])
  assert np.isfinite(all_stems).all()
  err=max(err,abs(ref-all_stems).max())
  cnt+=len(ref)
assert err<.00000072 and cnt==14400000
print('FLAC stereo tracks sum to master',cnt,'samples. max difference',err)
for f in stems:f.close()
