from skin import *
from PIL import Image
def pack(src):
 im=Image.open('geo/'+src+'.png').convert('RGBA')
 print(src,im.size)
 Path('geo/'+src+'.tx').write_bytes(struct.pack('2I',*im.size)+im.tobytes())
if __name__=="__main__":
 for s in ['fa','ma','cloth','robes','robes2','grove']:pack(s)
