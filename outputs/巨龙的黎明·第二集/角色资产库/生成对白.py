"""将后续剧集的一句台词按本片预设离线合成为单声道 WAV。"""
import argparse,json,os,pathlib,sys,wave
from pathlib import Path
HOME=Path(__file__).resolve().parent
SETTINGS=json.loads((HOME/'配音设置.json').read_text(encoding='utf-8'))
def args():
    p=argparse.ArgumentParser(description='用本地 MLX 语音模型生成一条 48 kHz WAV，不下载模型。')
    p.add_argument('--model',required=True,type=Path,help='本地 Qwen3-TTS-12Hz-1.7B-CustomVoice-4bit 模型目录')
    p.add_argument('--text',required=True,help='一句台词')
    p.add_argument('--preset',choices=SETTINGS['presets'].keys(),required=True,help='角色及情绪，见配音设置.json')
    p.add_argument('--tone',help='以此替换预设的语气提示')
    p.add_argument('--speed',type=float,help='重采样倍率，数值较小会变慢并降调')
    p.add_argument('--seed',type=int,default=1883)
    p.add_argument('--max-tokens',type=int,default=150)
    p.add_argument('--out',type=Path,required=True,help='新 WAV 文件名')
    a=p.parse_args()
    a.model=a.model.expanduser().resolve()
    a.out=a.out.expanduser().resolve()
    if a.out.exists() or a.out.suffix.lower()!='.wav' or not a.out.parent.is_dir():p.error('请指定尚不存在的 .wav 文件')
    for child in ['config.json','model.safetensors','speech_tokenizer/config.json','speech_tokenizer/model.safetensors']:
        if not (a.model/child).is_file():p.error('模型目录缺少 '+child)
    if not a.text.strip() or len(a.text)>160:p.error('每次请给出一条 1 至 160 字的台词')
    if a.speed is not None and not .6<=a.speed<=1.4:p.error('重采样倍率应在 0.6 和 1.4 之间')
    if not 24<=a.max_tokens<=1024:p.error('生成长度应在 24 和 1024 之间')
    return a
def main():
    a=args()
    os.environ.update({'HF_HUB_OFFLINE':'1','TRANSFORMERS_OFFLINE':'1','TOKENIZERS_PARALLELISM':'false','HF_HUB_DISABLE_TELEMETRY':'1'})
    try:
        import numpy as np
        import scipy.signal as sig
        import scipy.ndimage as nd
        import mlx.core as mx
        from mlx_audio.tts.utils import load_model
    except ImportError as err:
        raise SystemExit('需要本机 MLX 语音环境，见角色复用指南。'+str(err))
    style=SETTINGS['presets'][a.preset]
    t=a.text.strip()
    for char,reading in SETTINGS['pronunciation'].items():t=t.replace(char,reading)
    t=t.replace('……','，').replace('。，','。').strip('，')
    if not t:raise SystemExit('未检测到台词')
    if t[-1] not in '。！？…!?':t+='。'
    conf=dict(SETTINGS['synthesis'],max_tokens=a.max_tokens)
    model=load_model(str(a.model))
    mx.random.seed(a.seed)
    result=model.generate_custom_voice(text=t,speaker=style['speaker'],instruct=a.tone or style['instruct'],**conf)
    audio=[np.array(item.audio).ravel() for item in result]
    if not audio:raise SystemExit('模型未产生声音。')
    x=np.concatenate(audio).astype('f')
    fs=48000
    speed=a.speed or style['speed']
    x=sig.resample_poly(x,2000,round(1000*speed*model.sample_rate/24000))
    if len(x)<2400 or not np.isfinite(x).all() or np.max(np.abs(x))<1.e-5:raise SystemExit('音频为空或数值异常。')
    def filter_audio(freq,kind='bandpass',n=2):
        return sig.sosfilt(sig.butter(n,freq,kind,fs=fs,output='sos'),x).astype('f')
    x=filter_audio(63 if style['role'] in 'IYA' else 45,'highpass',3)
    x+=.060*filter_audio([1340,4230])
    if style['role'] in 'NSE':x+=.187*filter_audio([76,218])
    if style['role'] in 'YI':x+=.078*filter_audio([145,389])
    env=np.sqrt(np.maximum(nd.uniform_filter1d(np.square(x),size=4800),2.e-8))
    ref=np.percentile(env,83)
    x*=np.power((.29*ref+env)/(1.29*ref),-.471)
    x*=.1195/np.sqrt(np.mean(x*x)+1.e-10)
    x=np.tanh(x*1.038)*.92
    x[:480]*=np.linspace(0,1,480)
    x[-960:]*=np.linspace(1,0,960)
    with a.out.open('xb') as f:
        with wave.open(f,'wb') as dest:
            dest.setparams((1,2,fs,len(x),'NONE','not compressed'))
            dest.writeframes(np.rint(x*32767).astype('<i2').tobytes())
    print(style['label'],a.out,round(len(x)/fs,3),'秒，随机种子',a.seed)
if __name__=='__main__':main()
