from act import *
def step(a,b,x):
 u=np.clip((x-a)/(b-a),0,1)
 return u*u*(3-2*u)
def bell(x,m,s):return np.exp(-((x-m)/s)**2)
def paint(c,d,u):
 return c+(d-c)*np.asarray(u)[...,None]
def tr(M,q):
 return np.asarray(q)@M[:3,:3].T+M[:3,3]
def about(q,r=I,off=(0,0,0),s=1):
 return mx(V(q)+V(off)-s*r@V(q),r,s)
class Skin(Craft):
 def __init__(self):
  super().__init__();self.pivots={};self.flags={};self.mod=None
 def joint(self,k,p=(0,0,0),parent='root',size=.032,vec=None):
  self.bone(k);self.pivots[self.prefix+k]=[self.prefix+parent if parent and parent!=k else '',list(map(float,p)),list(map(float,unit(vec if vec is not None else Z)*size))]
  return V(p)
 def mesh(self,*args,**kw):
  super().mesh(*args,**kw)
  a=self.v[-1];d=np.zeros((len(a),24),'f');d[:,:16]=a;d[:,16]=a[:,3];d[:,20]=1.
  self.v[-1]=d
  if self.mod:self.mod(self,d)
  return d
 def weight(self,pairs,a=None):
  if a is None:a=self.v[-1]
  if isinstance(pairs,dict):pairs=list(pairs.items())
  if len(pairs)>4:raise ValueError(len(pairs))
  a[:,16:24]=0
  for i,(joint,w) in enumerate(pairs):
   a[:,16+i]=self.bindex(joint) if isinstance(joint,str) else joint
   a[:,20+i]=w
  np.maximum(a[:,20:],0,out=a[:,20:])
  total=a[:,20:].sum(-1)
  if total.min()<.00001 or not np.all(np.isfinite(total)):raise ValueError('undefined skin weights')
  a[:,20:]/=total[:,None];a[:,3]=a[:,16]
 def save(self,file):
  super().save(file)
  path=Path(file+'.json');meta=json.loads(path.read_text());meta['joints']=self.pivots;meta['flags']=self.flags;path.write_text(json.dumps(meta,ensure_ascii=False))
  if self.flags:
   with open(file+'.mesh','rb+') as fp:
    for i,(name,*_) in enumerate(self.ranges):
     if name in self.flags:fp.seek(16*(i+1)+12);fp.write(struct.pack('I',self.flags[name]))
def geo(key):
 g=np.load('geo/'+key+'.npz');return g['v'].astype(float),g['f']
def maps(file,write=False):
 m=json.load(open(file+'.json'));ofs=16*(len(m['groups'])+1)
 v=np.memmap(file+'.mesh','f','r+' if write else 'r',offset=ofs,shape=(m['n'],24))
 f=np.memmap(file+'.mesh','i','r',offset=ofs+len(v)*96,shape=(m['tri'],3))
 return m,v,f
def surf(key):
 v,f=geo(key+'2')
 v-=V(0,-.040,(1.57371 if key=='M' else 1.53444))
 return v,f
if __name__=='__main__':
 g=Skin();fr=[]
 for i,k in enumerate('FMH'):
  g.group(k,1<<i,k+'.')
  if k=='H':v,f=geo('hand1')
  else:v,f=surf(k)
  g.mesh(v,f,'d7a38a',20)
  if k!='H':
   for s in [-1,1]:
    g.orb((.03288*s,-.0817,0),(.012,)*3,'708495',20,n=48,m=32)
  for a in (0,1.1,pi if k=='H' else .31):
   p=V(sin(a),-cos(a),.015)*.52
   q=V(0,-.022 if k!='H' else 0,-.061 if k=='H' else -.011)
   if a==.31:p=V(.071,-.345,.016);q=V(.009,-.081,-.032)
   u=camera(p+q if a!=.31 else p,q,34 if k=='H' else 31 if a!=.31 else 26,sun=(.64,-.62,.43 if k!='H' else .76),power=2.76,exposure=.99,sc=q,extent=.24,t=i,blur=0,mode=2,mask=1<<i)
   fr.append((u,{}))
 g.save('test');save_anim('anatomy',g.bones,fr)
