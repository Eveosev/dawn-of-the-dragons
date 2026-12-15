import json, wave,hashlib, pathlib
from dialogue import lines
path=pathlib.Path('../stageB/角色资产库')
vid=json.load(open('voice_info.json'))
meta=dict(description='《巨龙的黎明》普通话演绎设定。V2 版沿用第一集已选定的 42 条录音。合成参数用于续写新对白，原声请直接读取各条单声道 WAV。时间以秒计。',model=vid['modelId'],revision=vid['sha'],
 tested=dict(python='3.12',mlx='0.32.4',mlx_audio='0.6.5',numpy='2.5.5',scipy='1.18.1',transformers='5.22.2'),synthesis=dict(language='Chinese',temperature=.66,top_p=.92,top_k=35,max_tokens=150),
 audio=dict(raw_rate=24000,export_rate=48000,channels=1,encoding='PCM16',pace_note='speed 同时改变基频和语速，成片另有逐句剪辑、节奏修整和混响。'),
 pronunciation={'兹里昂':'资里昂'},roles={'N':'诺兹多姆，独白和对白使用同一个预设声线。','T':'提克，焦急呼喊和低声转述分别控制语气。','Z':'兹里昂，第一集无对白。','D':'永恒之影，音效使用第 19 条的变调回声。','R':'焰帆，尚未分配声线。'})
styles={
 'N':('N','诺兹多姆 · 对白','中年男子，标准普通话，自然的电影对白，低声，低沉。焦虑不安。',.925),
 'N_inner':('N','诺兹多姆 · 心声','低沉的中年男子，电影内心独白。低声，用自然的普通话讲述往事，正常语速。心情沉重。',.951),
 'N_soft':('N','诺兹多姆 · 悔恨','中年男子，标准普通话，自然的电影对白，低声，低沉。声音极轻，神情悲痛。',.925),
 'T':('T','提克 · 对白','电影对白，年轻的成年女性，标准普通话，低声，语速适中。紧张而又悲伤。',.95),
 'T_call':('T','提克 · 呼喊','电影对白，年轻的成年女性，标准普通话，低声，语速适中。焦急地呼喊。',.95),
 'T_fear':('T','提克 · 转述','电影对白，年轻的成年女性，标准普通话，声音轻柔，讲述恐怖的经历，语速缓慢，伤心，恐惧。',.96)}
meta['presets']={k:dict(role=r,label=n,instruct=s,speed=v,speaker=('uncle_fu' if r=='N' else 'serena')) for k,(r,n,s,v) in styles.items()}
meta['cues']=[]
for j,(t,end,r,words,out) in enumerate(json.load(open('cues.json')),1):
 style='T_call' if j==6 else 'T_fear' if j in [23,24] else 'N_soft' if j in (38,39,40) else {'王':'N','心':'N_inner','提':'T'}[r]
 preset=meta['presets'][style]
 speed={6:.95,7:.91,23:.96,24:.96,25:.925,26:.91,30:.91,32:.9,36:.84,38:.95,40:.878}.get(j,preset['speed'])
 link=f'../制作资料/单句对白/{j:02d}.wav';file=path/link
 with wave.open(str(file),'rb') as wav:
  assert (wav.getframerate(),wav.getnchannels(),wav.getsampwidth())==(48000,1,2)
  assert abs(wav.getnframes()/48000+t-out)<.00005
 data=dict(id=j,role=preset['role'],preset=style,start=t,voice_end=round(out,6),subtitle_end=round(end,6),text=words,direction=lines[j-1][-1],speed=speed,file=link,sha256=hashlib.sha256(file.read_bytes()).hexdigest(),on_screen=(r!='心'))
 if j in (23,24):data['note']='两句同一次录制后分切，seed 231，max_tokens 184。'
 meta['cues'].append(data)
(path/'配音设置.json').write_text(json.dumps(meta,ensure_ascii=False,indent=2)+'\n')
print('Verified',len(meta['cues']),'takes.')
