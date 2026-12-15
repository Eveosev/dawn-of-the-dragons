import os,sys,time,hashlib
os.environ['HF_HUB_OFFLINE']='1'
os.environ['TOKENIZERS_PARALLELISM']='false'
os.environ['HF_HOME']=os.path.abspath('voicecache')
from pathlib import Path
from dialogue import lines
from scipy.io.wavfile import write
import numpy as np,mlx.core as mx
from mlx_audio.tts.utils import load_model
mdl=load_model(str(Path('Qwen3-TTS').resolve()))
print(mdl.supported_speakers,mdl.sample_rate,flush=True)
args=sys.argv[1:]
for j,(a,b,r,t,d) in enumerate(lines,1):
 p=Path('vo')/('%02d.wav'%j)
 if args:
  if str(j) not in args:continue
 elif p.exists():continue
 s,st=('serena','奇幻电影对白，成熟的成年女性，中低音，自然的标准普通话。') if r=='提' else ('uncle_fu','奇幻电影角色，威严而沧桑的中年男性，嗓音浑厚，低音，标准普通话。'+('内心独白，缓缓地讲述。' if r=='心' else '真实自然的对白。'))
 seed=int(os.getenv('SEED','1724'))+j;mx.random.seed(seed)
 t0=time.time()
 speech=t.replace('兹里昂','兹里昂').replace('……','，').replace('。，','。').replace('我，','我，').strip('，')+'。'
 speech=speech.replace('。。','。').replace('！。','！').replace('？。','？')
 if r=='心':
  st='低沉的中年男子，电影内心独白。低声，用自然的普通话讲述往事，正常语速。';d='心情沉重。'
 elif r=='提':
  st='电影对白，年轻的成年女性，标准普通话，低声，语速适中。';d='紧张而又悲伤。' if j!=6 else '焦急地呼喊。'
 else:
  st='中年男子，标准普通话，自然的电影对白，低声，低沉。';d='声音极轻，神情悲痛。' if j in (38,39,40) else '焦虑不安。'
 if j==21:speech='有人抢在我之前，施了同一个法术。'
 if j==28:speech='那是我见过无数次的，我自己的死期。'
 samples=list(mdl.generate_custom_voice(text=speech,speaker=s,language='Chinese',instruct="标准普通话，正常语速，认真地说话。",temperature=0.58,max_tokens=150,top_p=.92,top_k=35))
 wav=np.concatenate([np.array(x.audio).ravel() for x in samples])
 write(p,mdl.sample_rate,wav.astype('float32'))
 print(j,r,t,round(len(wav)/mdl.sample_rate,3),'slot',round(b-a,2),'elapsed',round(time.time()-t0,2),flush=True)
 mx.clear_cache()
