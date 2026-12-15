import os,sys,time
os.environ.update(HF_HUB_OFFLINE='1',TOKENIZERS_PARALLELISM='false',HF_HOME=os.path.abspath('voicecache'))
from pathlib import Path
from story import lines
from scipy.io.wavfile import write
import numpy as np,mlx.core as mx
from mlx_audio.tts.utils import load_model
mdl=load_model(str(Path(os.getenv('VOICE_PATH','../film/Qwen3-TTS')).resolve()))
print(mdl.supported_speakers,mdl.sample_rate,flush=True)
presets={'N':('uncle_fu','中年男子，标准普通话，自然的电影对白，低声，低沉。'),'I':('vivian','奇幻电影独白，成熟女性，低声而温柔的标准普通话，自然而平静的叙述。'),'Y':('vivian','成年女士，声音柔和，低缓，标准普通话，自然的电影对白。'),'K':('ryan','青年男性，标准普通话，年轻清朗，言谈正式，真实的电影对白。'),'S':('dylan','中年男性，浑厚而质朴，低沉嗓音，标准普通话，电影对白，诚恳。'),'A':('serena','成熟女性，威严而沉着，清晰有力，标准普通话，电影对白。'),'E':('uncle_fu','奇幻电影对白，老年男性，很低沉，标准普通话。')}
args=sys.argv[1:]
for j,(a,b,r,t,d) in enumerate(lines,1):
 p=Path(os.getenv('VODIR','vo'))/('%02d.wav'%j)
 if args:
  if str(j) not in args:continue
 elif p.exists():continue
 s,st=presets[r]
 s=os.getenv('CHAR',s);st=os.getenv('STYLE',st)
 seed=int(os.getenv('SEED','1883'))+j;mx.random.seed(seed)
 t0=time.time()
 speech=t.replace('兹里昂','资里昂').replace('诺兹多姆','诺资多姆').replace('……','，').replace('。，','。').strip('，')+'。'
 speech=speech.replace('。。','。').replace('！。','！').replace('？。','？')
 speech=os.getenv('LINE',speech)
 if os.getenv('SECOND'):
  st={'I':'成熟知性的成年女性，标准普通话，低声自然克制地回忆，微微忧伤，正常语速。','Y':'低沉温暖的成年女性，标准普通话，低声说话，自然的对白，正常语速。','A':'中年女性，标准普通话，母亲般的沉稳，失望与担忧，低声。','S':'中年男性，低沉厚实，标准普通话，真实自然的电影对白，语气平和缓慢。','K':'年轻男子，标准普通话，低声，沉稳冷静而又悲伤的电影对白。'}.get(r,st)
  d='语速适中，语气自然，情感克制。'
  if j in [35,36]:speech='萨尔，你听见我说话了吗？' if j==36 else '萨尔，你在这儿啊。'
  if j==43:speech='有些进展，我们再试试吧。'
  if j==3:speech='那天，整座海加尔山都在唱歌。'
  if j==32:speech='从前我闭着眼睛，就能看见整个梦境。'
  if j==48:speech='你脚下的土和奥格瑞玛街上的土，哪儿分得出界线呢？'
 samples=list(mdl.generate_custom_voice(text=speech,speaker=s,language='Chinese',instruct=st+d,temperature=0.66,max_tokens=150,top_p=.92,top_k=35))
 wav=np.concatenate([np.array(x.audio).ravel() for x in samples])
 write(p,mdl.sample_rate,wav.astype('float32'))
 print(j,r,t,round(len(wav)/mdl.sample_rate,3),'slot',round(b-a,2),'elapsed',round(time.time()-t0,2),flush=True)
 mx.clear_cache()
