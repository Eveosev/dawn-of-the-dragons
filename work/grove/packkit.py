from pathlib import Path
from story import OUT
import os,gzip,shutil,json,subprocess as sp
kit=OUT/'制作资料/重渲染'
(kit/'geo').mkdir(parents=True,exist_ok=True)
def pack(source):
 p=Path(source);dest=kit/(source+'.gz')
 if not dest.is_file() or p.stat().st_mtime>dest.stat().st_mtime:
  temp=dest.with_suffix('.packing')
  with gzip.open(temp,'wb',compresslevel=6) as d,p.open('rb') as f:shutil.copyfileobj(f,d)
  os.replace(temp,dest)
 print(source,dest.stat().st_size,flush=True)
for p in 'rebuild.py renderer.mm cine.metal titles.py allcues.json turn.cuts episode.cuts show.cuts chapters.ffmeta'.split():shutil.copy2(p,kit/p)
# Copy the exporter, including the packed sound of an isolated dialogue shot.
exporter=Path('export.py').read_text()
exporter=exporter.replace(' animation(s,base,int(args[2]) if len(args)>2 else 0)', ''' if base=='trial':
  seq=s.sequence_editor
  if not seq:raise ValueError('单句试演中没有录音')
  sounds=[i for i in seq.strips if i.type=='SOUND' and not i.mute]
  if len(sounds)!=1:raise ValueError('请选择一条未静音的录音')
  t=sounds[0]
  if not t.sound.packed_file:raise ValueError('请先把录音打包进 Blender 文件')
  Path('trial.wav').write_bytes(t.sound.packed_file.data)
  Path('trial.offset').write_text(str(int(t.frame_start-s.frame_start)))
 animation(s,base,int(args[2]) if len(args)>2 else 0)''')
assert 'trial.wav' in exporter
(kit/'export.py').write_text(exporter)
film=Path('film_render.py').read_text().split("if __name__")[0]
film=film.replace("env['FILM_CUTS']='sample.cuts' if base.startswith('sample') else 'turn.cuts' if base=='cast' else 'episode.cuts'", """env.pop('FILM_CUTS',None);env.pop('FILM_TITLES',None)
 if base!='slate':env['FILM_CUTS']={'cast':'turn.cuts','trial':'trial.cuts','master':'episode.cuts'}[base]""")
film=film.replace("'sample.bin' if base.startswith('sample') else ","")
(kit/'film_render.py').write_text(film)
for p in 'titles.bin clean.bin cards.bin geo/fa.tx geo/ma.tx geo/cloth.tx geo/robes.tx geo/robes2.tx geo/grove.tx'.split():pack(p)
song=kit/'试镜配乐.flac'
if not song.exists():sp.run(['ffmpeg','-nostdin','-v','error','-n','-i','turn.wav','-c:a','flac','-compression_level','7','-sample_fmt','s32',str(song)],check=True)
for p in kit.glob('*.py'):compile(p.read_text(),str(p),'exec')
print(kit,flush=True)
