"""Reproducible voice presets and edited dry takes. #57 contains only the three remembered voices."""
from story import OUT, people, lines
from voices import takes, cuts, ratios, filters, pace
from pathlib import Path
import json,ast,shutil
import numpy as np
import soundfile as sf
studio=OUT/'角色资产库'
tgt=OUT/'制作资料/单句对白'
prev=Path('../stageB/角色资产库')
cfg=json.loads((prev/'配音设置.json').read_text())
cfg={k:cfg[k] for k in 'description model revision tested synthesis audio pronunciation'.split()}
cfg['description']='《巨龙的黎明》第二集普通话对白。58 条单句对应同号字幕。第 57 条为第 28 条的远处回声。时间单位为秒。换台词时用预设生成新录音，原片演绎请读单句 WAV。'
cfg['pronunciation']['诺兹多姆']='诺资多姆'
cfg['timing']='单位为秒。start 和 sub_end 记录字幕起止。audio_start 为单句音频起点。第 57 条的回声比字幕早 10 毫秒，voice_end 取第一声结束时间，完整尾音长度见 wav_s。'
cfg['roles']={k:people[k] for k in 'NAYKSEI'}
cfg['roles']['回']='卡雷苟斯 · 回声'
body=Path('speech.py').read_text()
presets=ast.literal_eval(body.split('presets=')[1].splitlines()[0])
variant=ast.literal_eval(body.split('if os.getenv(\'SECOND\'):')[1].split('st=')[1].split('.get(')[0])
cfg['presets']={}
for k,(s,p) in presets.items():
 for tag,v in zip(['','_soft'],[p,variant.get(k)]):
  if not v:continue
  cfg['presets'][k+tag]={'role':k,'label':people[k]+(' · 轻声' if tag else ''),'speaker':s,'instruct':v+'语气自然，情感克制。','speed':ratios[k]}
cfg['cues']=[]
L=json.load(open('allcues.json'))
for i,(a,b,r,t,e) in enumerate(L,1):
 j=i if i<57 else (28 if i==57 else 57)
 name='%02d.wav'%i
 path=tgt/name
 if i!=57:
  assert lines[j-1][2:4]==(r,t)
  shutil.copyfile('cut/%02d.wav'%j,path)
 else:
  # Recompose the cue from take 28, leaving out any tail of the preceding narration.
  x=filters(sf.read('cut/28.wav',dtype='float32')[0],4100,'lowpass')
  x=pace(x,max(1.,len(x)/48000/2.4))
  y=np.zeros(round(2.72*48000),'f')
  for delay,gain in [(0,.375),(.357,.178),(.951,.098)]:
   pos=round(delay*48000);n=min(len(x),len(y)-pos);y[pos:pos+n]+=x[:n]*gain
  y[-4800:]*=np.linspace(1,0,4800);y*=.571/np.max(np.abs(y))
  sf.write(path,y,48000,'PCM_16')
 r0={'回':'K','I':'Y'}.get(r,r)
 voice='K' if r=='回' else r
 preset=voice+('_soft' if takes.get(j)=='alt' and voice in variant else '')
 meta=sf.info(path)
 assert (meta.subtype,meta.samplerate,meta.channels)==('PCM_16',48000,1)
 cfg['cues'].append(dict(id=i,file='../制作资料/单句对白/'+name,role=r0,speaker=cfg['roles'][r],voice=voice,preset=preset,start=a,audio_start=282.36 if i==57 else a,sub_end=round(b,6),voice_end=round(e,6),wav_s=round(meta.duration,6),on_screen=r in 'NAYKS' and i>2,text=t,delivery=lines[j-1][-1] if r!='回' else '同第 28 条，从远处传来。'))
(studio/'配音设置.json').write_text(json.dumps(cfg,ensure_ascii=False,indent=2)+'\n')
shutil.copyfile(prev/'配音环境.txt',studio/'配音环境.txt')
s=(prev/'生成对白.py').read_text()
s=s.replace("default=611","default=1883").replace("style['role']=='T'","style['role'] in 'IYA'").replace('66 if','63 if').replace("else 49,","else 45,").replace('x+=.075*filter_audio','x+=.060*filter_audio')
s=s.replace("if style['role']!='T':x+=.185*filter_audio([76,213])","if style['role'] in 'NSE':x+=.187*filter_audio([76,218])\n    if style['role'] in 'YI':x+=.078*filter_audio([145,389])")
s=s.replace('.28*ref+env)/(1.28*ref),-.495','.29*ref+env)/(1.29*ref),-.471').replace('x*=.119/','x*=.1195/').replace('x*1.056','x*1.038').replace('1200','960')
(studio/'生成对白.py').write_text(s)
print('Cues',len(cfg['cues']),sum(sf.info(x).duration for x in tgt.glob('*.wav')))
print(cfg['cues'][49])
