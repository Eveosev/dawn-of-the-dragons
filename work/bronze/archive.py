from pathlib import Path
import hashlib,subprocess,json,sys,shutil
source=Path('../../outputs/巨龙的黎明·第一集').resolve()
if len(sys.argv)!=2:raise SystemExit('用法：在 work/bronze 目录下运行 python3 archive.py 目标父目录')
book=Path(sys.argv[1]).expanduser().resolve()
dest=book/'巨龙的黎明·第一集'
if not book.is_dir() or book.is_symlink():raise ValueError('未确认小说目录')
if dest.is_symlink() or dest.exists():raise FileExistsError(dest)
records=json.loads(Path('final_manifest.json').read_text())
def sha(p):
 with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
for filename,k in records.items():
 src=source/filename
 assert src.resolve().is_relative_to(source) and src.is_file() and not src.is_symlink()
 assert (dest/filename).resolve().is_relative_to(dest) and sha(src)==k['sha256']
dest.mkdir(exist_ok=False)
for filename,k in records.items():
 src,target=source/filename,dest/filename
 target.parent.mkdir(parents=True,exist_ok=True)
 assert not target.exists() and not target.is_symlink()
 shutil.copy2(src,target)
 assert target.stat().st_size==k['bytes'] and sha(target)==k['sha256']
print('VERIFIED',dest,len(records),sum(c['bytes'] for c in records.values()))
