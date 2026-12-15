from pathlib import Path
import sustain as prod
import os,sys
i=5
path=prod.f(i)
a,z=prod.marks[i:i+2]
assert (a,z)==(3936,4295)
assert not path.exists() and not Path('picture.mp4').exists()
assert not list(path.parent.glob('build006-*'))
out=path.parent/'lead-into-grove.mp4'
os.environ['SHUTTER']='0.446'
prod.encode('master',out,a,z-a,16,8192,3840,'x264')
prod.status(out,a,z-a)
os.link(out,path)
out.unlink()
print('Grove approach ready',path.resolve(),flush=True)
