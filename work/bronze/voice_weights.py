import subprocess,concurrent.futures as fut,json,pathlib
meta=json.load(open('voice_info.json'))
def get(f):
 dst=pathlib.Path('Qwen3-TTS')/f
 dst.parent.mkdir(parents=True,exist_ok=True)
 if dst.is_file():return
 p=str(dst)+'.download'
 url='https://huggingface.co/mlx-community/Qwen3-TTS-12Hz-1.7B-CustomVoice-4bit/resolve/f35faf19b0cc2160865af64ecf0f22f83d335135/'+f
 res=subprocess.run(['curl','--connect-timeout','20','-fLsS','--retry','3','--retry-delay','3','--max-time','1200','-o',p,url])
 if res.returncode:print('failed',f,flush=True);return
 pathlib.Path(p).rename(dst);print(dst,dst.stat().st_size,flush=True)
with fut.ThreadPoolExecutor(4) as pool:list(pool.map(get,[x['rfilename'] for x in meta['siblings'] if x['rfilename'].endswith(('.json','.safetensors','.txt'))]))
