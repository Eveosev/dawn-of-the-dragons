from roundtrip import *
def audit(base="stage",original="sequence",test="master"):
 m,v,f=maps(base)
 a,b=curves(original)
 u,x=curves(test)
 check={}
 assert len(u)==len(a)==7200 and x.shape==b.shape
 assert np.allclose(a,u,atol=4.e-5,rtol=1.e-5)
 groups=m['groups'];names=m['bones'];masks=u[:,0,3].astype(int)
 activated=np.zeros((len(x),len(names)),bool)
 for i,(name,mask,j,t) in enumerate(groups):
  end=groups[i+1][2] if i+1<len(groups) else len(v)
  tags=v[j:end,16:20][v[j:end,20:24]>.000001].astype(int)
  bits=np.unique(tags);active=masks&mask>0
  activated[np.ix_(active,bits)]=True
  check[name]=int(active.sum())
 result=[]
 for i in range(0,len(x),180):
  d=np.abs(b[i:i+180]-x[i:i+180])
  diff=d.max((2,3))*activated[i:i+180];w=np.unravel_index(diff.argmax(),diff.shape)
  result.append([float(diff[w]),w[0]+i,names[w[1]]])
 print('active matrices',int(activated.sum()),'of',np.prod(activated.shape))
 print('max',sorted(result,reverse=True)[:4])
 print('not visible',[(k,q) for k,q in check.items() if not q])
 print('max camera change',float(np.max(np.abs(a[:,3:7]-u[:,3:7]))))
 assert max(result)[0]<.001
 return check
if __name__=='__main__':audit()
