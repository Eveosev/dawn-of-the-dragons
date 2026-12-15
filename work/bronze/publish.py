from pathlib import Path
import hashlib,sys,json,os,subprocess,uuid
ROOT=Path('../../outputs/巨龙的黎明·第一集').resolve()
STAGE=Path('../stageB').resolve()
V1=Path('../第一集旧版').resolve()
COMP=Path('制作资料/第12镜 · 造型前后.jpg')
INTERIM='8ee76eaa3e6cad739d437cf80755661ebc2200a30914d1c104111b611c5ea451'
def sha(p):
 with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
def catalog(base):
 return sorted([p.relative_to(base) for p in base.rglob('*') if p.is_file() and not any(n.startswith('.') or n=='__pycache__' for n in p.relative_to(base).parts)])
def clone(src,dest):
 assert src.is_file() and not src.is_symlink()
 assert not dest.exists() and not dest.is_symlink()
 dest.parent.mkdir(parents=True,exist_ok=True)
 subprocess.run(['/bin/cp','-c','-n',str(src),str(dest)],check=True)
def publish():
 first='--main' in sys.argv
 if not first:
  assert (STAGE/'分镜审片.html').is_file() and (STAGE/'角色资产库/造型室 · 四龙.mp4').is_file()
  for filename,phrase in [('verify_media.log','OK episode'),('verify_cast.log','OK cast'),('page.log','\nOK')]:assert phrase in Path(filename).read_text()
 paths=[p for p in catalog(STAGE) if not first or p.name not in ['分镜审片.html','独归者 · 1080p 审片版.mp4']]
 records={};todo=[]
 for p in paths:
  dest=ROOT/p;source=STAGE/p
  assert not dest.is_symlink() and dest.resolve().is_relative_to(ROOT)
  stamp=sha(source);records[str(p)]={'bytes':source.stat().st_size,'sha256':stamp}
  if dest.exists():
   a=sha(dest)
   if a==stamp:continue
   backup=V1/p
   if p==COMP and a==INTERIM:
    if not backup.exists():clone(dest,backup)
   if not backup.is_file() or a!=sha(backup):raise ValueError('A file was independently edited '+str(dest))
   original=dest.stat()
  else:original=None
  todo.append((source,dest,original,stamp))
 print('publish',len(paths),'files, updates',len(todo),flush=True)
 if '--check' in sys.argv:return
 for source,dest,original,stamp in todo:
  temp=dest.with_name('.dawn-'+uuid.uuid4().hex)
  clone(source,temp)
  assert sha(temp)==stamp
  if original:
   cur=dest.stat()
   assert (cur.st_ino,cur.st_mtime_ns,cur.st_size)==(original.st_ino,original.st_mtime_ns,original.st_size)
  else:assert not dest.exists()
  os.replace(temp,dest)
  print('updated',dest.relative_to(ROOT),flush=True)
 assert all(sha(ROOT/p)==records[str(p)]['sha256'] for p in paths)
 Path('main_manifest.json' if first else 'final_manifest.json').write_text(json.dumps(records,ensure_ascii=False,indent=2))
 print('VERIFIED',len(paths),sum(v['bytes'] for v in records.values()),'bytes')
if __name__=='__main__':publish()
