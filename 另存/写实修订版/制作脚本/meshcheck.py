"""Read geometry back from the two Metal exports without holding them in memory."""
from stage import *
def meshcheck(k):
 d=temp/str(k)
 files=[d/(t+'.mesh') for t in ('tuned','master')]
 headers=[np.fromfile(p,'I',4).tolist()for p in files]
 print(headers)
 assert headers[0]==headers[1]
 nv,nt,nb,ng=headers[0];hi=16+ng*16;vsz=16 if k==1 else 24
 assert all(p.stat().st_size==hi+nv*4*vsz+nt*12 for p in files)
 groups=[np.fromfile(p,'I',ng*4,offset=16)for p in files]
 assert np.array_equal(*groups),'incorrect draw groups'
 md=np.zeros(vsz);bad=np.zeros(vsz,int)
 with files[0].open('rb')as a,files[1].open('rb')as b:
  a.seek(hi);b.seek(hi)
  for i in range(0,nv,65536):
   n=min(65536,nv-i)
   x,y=[np.fromfile(fp,'f',n*vsz).reshape(n,vsz) for fp in (a,b)]
   dif=np.abs(x-y);md=np.maximum(md,dif.max(0));bad+=(dif>1.e-5).sum(0)
  for i in range(0,nt,65536):
   n=min(65536,nt-i)
   assert a.read(n*12)==b.read(n*12),'topology mismatch'
 print('peak',md,'vertices different >1e-5',bad)
 (d/'mesh-verification.json').write_text(json.dumps(dict(vertices=nv,triangles=nt,joints=nb,meshes=ng,identicalTopology=True,maxDelta=md.tolist()),indent=2))
 assert (md<1.e-4).all()
if __name__=='__main__':meshcheck(int(sys.argv[1]))
