from unit import *
import time,sys
from echo import memory_start,memory
from overture import big_start,fest,morning_start,dawn
from council import council_start,council
from passage import grove_start,forests
pieces='travel grass3 loam deeps hall ritual peaks garden refuge witness bud'.split()
chap=[(memory_start,memory),(big_start,fest),(council_start,council),(morning_start,dawn),(grove_start,forests)]
def cues(parts,end):
 shots=[(int(round(t*24)),title,txt,func,j) for ls,func in parts for j,(t,title,txt) in enumerate(ls)]
 assert shots[0][0]==0
 return [(a,z,title,txt,func,j) for (a,title,txt,func,j),z in zip(shots,[ss[0] for ss in shots[1:]]+[round(end*24)])]
def stream(body,names,plan,older=None,subset=None):
 n=plan[-1][1];ncol=88+16*len(names);lookup={nm:i for i,nm in enumerate(names)}
 fresh=(subset is None)
 if fresh:
  with open(body+'.anim','wb') as f:
   f.write(struct.pack('4I',n,len(names),88,0))
   f.truncate(n*ncol*4+16)
 a=np.memmap(body+'.anim','f','r+',offset=16,shape=(n,ncol))
 if fresh:
  for first in range(0,n,384):
   a[first:first+384,88:].reshape(-1,len(names),4,4)[:]=np.eye(4,dtype='f')
 if older:
  with open(older+'.anim','rb') as k:n0,b0,_,_=struct.unpack('4I',k.read(16))
  assert json.loads(Path(older+'.names').read_text())==names[:b0]
  a[:n0,:88+16*b0]=np.memmap(older+'.anim','f','r',offset=16,shape=(n0,88+16*b0))
 else:n0=0
 clock=time.monotonic()
 for h,(sta,end,title,note,cmd,j) in enumerate(plan):
  if sta<n0:continue
  if subset is not None and not h in subset:continue
  for i in range(sta,end):
   t=i/24.
   u,b=cmd(j,t,(i-sta)/(end-sta))
   a[i,:88]=u.ravel()
   if not fresh:a[i,88:].reshape(-1,4,4)[:]=np.eye(4,dtype='f')
   if b:
    ii=[lookup[k] for k in b.keys()]
    a[i,88:].reshape(-1,4,4)[ii]=np.array(list(b.values())).transpose(0,2,1)
   assert np.isfinite(a[i]).all() and u[0,3]>0 and u[4,3]>.026,(i,u)
  print(round(time.monotonic()-clock,3),h,title,end,flush=True)
 a.flush()
 Path(body+'.names').write_text(json.dumps(names,ensure_ascii=False))
 Path(body+'.json').write_text(json.dumps([dict(first=i,last=z-1,name=title,desc=note,scene=func.__name__,local=j) for i,z,title,note,func,j in plan],ensure_ascii=False,indent=1))
 Path(body+'.cuts').write_text(''.join(str(x[0])+'\n' for x in plan)+str(n)+'\n')
def prior():
 names=sum([json.load(open(p+'.json'))['bones'] for p in pieces],[])
 assert len(set(names))==len(names)
 print('preparation',len(names))
 stream('interim',names,cues(chap,277.75))
def finish(revise=None):
 from vision import veil_start,veil
 if revise==None: collect('stage',pieces+['depths'])
 plan=cues(chap+[(veil_start,veil)],300)
 names=json.load(open('stage.json'))['bones']
 stream('sequence',names,plan,'interim' if revise==None else None,revise)
 Path('episode.cuts').write_bytes(Path('sequence.cuts').read_bytes())
if __name__=='__main__':
 if 'first' in sys.argv:prior()
 elif len(sys.argv)>1:finish(set(map(int,sys.argv[1:])))
 else:finish()
