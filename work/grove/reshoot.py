from sustain import *
i=9;a,z=marks[i:i+2];new=clips/'retake010.mp4'
assert 'not visible []' in Path('precision34.log').read_text()
os.environ['SHUTTER']='0.446'
encode('master',new,a,z-a,16,8192,3840,'x264')
status(new,a,z-a)
dst=f(i)
if dst.exists():
 os.link(dst,clips/'mantle-original.mp4')
 os.replace(new,dst)
 print('Updated',dst,flush=True)
else:
 print('Retake available at',new,flush=True)
