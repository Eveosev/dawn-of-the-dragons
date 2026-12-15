from pathlib import Path
s=Path('voicegen2.py').read_text()
exec(s[:s.index('args=sys.argv')])
Path('duos').mkdir(exist_ok=True)
for j,script in enumerate(['他们穿过时间，往前，往后。每一次，都落在同一天。','他们穿过时间。往前，往后……每一次，都落在同一天。','他们穿过时间，往前，往后。每一次，都落在同一天。','他们穿过时间，往前，往后……每一次，都落在同一天。']):
 mx.random.seed(147+j*42)
 st='电影对白，年轻的成年女性，标准普通话，低声，语速适中。紧张而又悲伤。' if j<=1 else '电影对白，年轻的成年女性，标准普通话，声音轻柔，讲述恐怖的经历，语速缓慢，伤心，恐惧。'
 samples=list(mdl.generate_custom_voice(text=script,speaker='serena',language='Chinese',instruct=st,temperature=0.66,max_tokens=184,top_p=.92,top_k=35))
 wav=np.concatenate([np.array(x.audio).ravel() for x in samples])
 write(Path('duos')/('%d.wav'%j),mdl.sample_rate,wav.astype('float32'))
 print(j, len(wav)/mdl.sample_rate,flush=True)
 mx.clear_cache()
