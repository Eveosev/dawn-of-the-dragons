from pathlib import Path
import numpy as np,struct,json,sys
shots=json.loads(Path('sequence.json').read_text())
def wrap(base,name,ns,title=False):
 with open(base+'.anim','rb') as f:n,k,*_=struct.unpack('4I',f.read(16))
 a=np.memmap(base+'.anim','f','r',offset=16,shape=(n,88+16*k))
 out=a[ns].copy()
 with open(name+'.anim','wb') as f:
  f.write(struct.pack('4I',len(out),k,88,0));out.tofile(f)
 Path(name+'.list').write_text('\n'.join(map(str,ns)))
 if not title:return
 with open('titles.bin','rb') as p,open(name+'.bin','wb') as o:
  o.write(bytes(4));total=0
  for h in range(struct.unpack('I',p.read(4))[0]):
   a,b,fadeIn,fadeOut,x,y,w,ht=struct.unpack('8i',p.read(32))
   raw=p.read(w*ht*4)
   ix=np.flatnonzero((np.array(ns)>=a+fadeIn*.48)&(np.array(ns)<b-fadeOut*.48))
   if len(ix):
    first=0
    for z in (np.flatnonzero(np.diff(ix)>1)+1).tolist()+[len(ix)]:
     o.write(struct.pack('8i',ix[first],ix[z-1]+1,0,0,x,y,w,ht))
     o.write(raw);total+=1;first=z
  o.seek(0);o.write(struct.pack('I',total))
def main(base):
 mid=[round(x['first']+(x['last']-x['first'])*.482) for x in shots]
 wrap(base,'proof',mid,True)
 wrap(base,'environs',[i for x in shots for i in [x['first']+2,x['last']-2]])
 wrap(base,'panels',mid)
if __name__=='__main__':main(sys.argv[1] if len(sys.argv)>1 else 'master')
