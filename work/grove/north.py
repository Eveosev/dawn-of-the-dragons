from ornament import *
def travelling(g):
 g.group('N · 诺兹多姆 / 旅披与褶领',2,'N.');g.bone('chest')
 # Several layers of brass-stitched linen tuck under the two pauldrons.
 for i in range(4):
  t,p=np.meshgrid(np.linspace(-1.,1.,17),np.linspace(-1.,1.,87),indexing='ij')
  theta=p*(2.311-.071*i)+.021*i
  u=i+t*.387
  rad=.091+.024*(3-u)+.014*(1-t**2)+.0035*np.cos(p*7-u)
  d=.67+.29*np.cos(p*2.48)
  x=(rad+.046-.002*i)*np.sin(theta)
  y=rad*np.cos(theta)+.036
  z=1.508+.033*u+.038*np.abs(p)+.024*np.sin(p*3.11-.713*i)-.029*np.cos(p*3.24)+.017*np.sin(p*6.91+i)
  q=np.stack([x,y,z],-1)
  c=rgb(['522a25','9c632e','644139','bb7c36'][i])*(.688+.174*(1-t*t)+.169*np.cos(11.122*p)*np.sin(3.67*p-u)+.18*t)[...,None]
  g.grid(q,c,25,False,flip=True)
  g.tube(q[-1],.00297,'916137',24,n=7)
  g.tube(q[-2],.00145,gilt if i%2 else brass,3,n=6)
 # Clockmaker's traveling mantle. Weighted to the same five torso and skirt joints.
 def clothwt(g,v):
  z=v[:,2];u=step(.956,1.411,z);w=step(.192,.954,z)
  g.weight([('chest',u),('hip',(1.-u)*w),('hem0',(1.-w)*step(.318,.864,z)),('hem1',(1.-w)*(1.-step(.318,.864,z)))],v)
 g.mod=clothwt
 def fabric(p,t,layer=0):
  p,t=np.broadcast_arrays(p,t)
  theta=5.636*p+.42*np.sin(4.241*t)+t*.44
  w=.173+.079*t+.028*np.sin(4.*t)+.031*bell(t,.081,.09)
  shift=.015*np.sin(5.11*t)*t
  x=p*w+shift
  back=.148+.032*step(-.054,.267,t)+.112*(t**2)+.023*t+.023*bell(t,.097,.14)
  fold=.73*np.sin(1.73*theta+.421)+.39*np.sin(theta*3.821-t*1.61)+.196*np.cos(7.11*theta)*np.sin(5.36*t)
  y=back+.026*fold*(.563+t)-w*.244*p**2+.004*np.cos(8.124*t+16.8*p)+layer
  z=1.544-t*1.19-(.045+.042*bell(t,.015,.176))*p**2+.212*step(.587,1.,t)*abs(p)**1.41
  return np.stack([x,y,z],-1),fold
 t,p=np.meshgrid(np.linspace(0,1,126),np.linspace(-1,1,131),indexing='ij')
 q,w=fabric(p,t)
 col=paint(rgb('4c2736'),rgb('321e29'),step(.033,.467,t))
 col=paint(col,rgb('73402f'),step(.781,.794,abs(p))*(1.-step(.921,.934,abs(p))))
 col=paint(col,rgb('995327'),step(.965,.973,t)*(1-step(.984,.988,t)))
 col*=np.clip(.89+.214*w+.067*np.cos(43.2*p+11.*t)+.081*np.sin(111.*p+13.*t),.46,1.26)[...,None]
 g.grid(q,col,23,False)
 for s in (-1,1):
  for k,wd in [(1.,.0038),(.924,.00156),(.79,.00217),(.762,.0013)]:
   pat=fabric(k*s,np.linspace(.0,1.,136),.002)[0]
   g.tube(pat,wd,gilt if k!=1. else brass,3,n=6)
  t0=np.linspace(.0,.997,274)
  g.tube(fabric(s*(.853+.048*np.sin(t0*64.14)),t0,.002)[0],.00183,brass,3,n=5)
  for j in range(14):
   t0=.059+j*.068
   v=fabric(s*.854,t0,.004)[0]
   orb(g,v,[.005,.004,.008],patina if j%2 else gilt,28 if j%2 else 3,7,5)
  for j in range(3):
   t0=np.linspace(.023,.911-.111*j,91)
   q=fabric(s*(.521-.081*j)*(.966-np.sin(.76+t0*3.818)*.331-t0*.943),t0,.003)[0]
   g.tube(q,.0019,'bc824e' if j%2 else brass,3,n=6)
 for j in (0,1,3):g.tube(fabric(np.linspace(-1.,1.,177),1.-.011*j,.002)[0],.0026,brass,3,n=6)
 for k in range(2):
  phi0=np.linspace(-pi,pi,169)
  for j in range(3):
   p=(.61-.061*j-.297*k)*np.sin(phi0)
   t=.281+.354*k+(.091-.0091*j-.038*k)*np.cos(phi0)
   g.tube(fabric(p,t,.004)[0],.0019,brass if j!=1 else gilt,3,n=5)
  for j in range(12):
   a=j*pi/6
   d0=np.linspace(.07,.91,13)
   p=(.55-.297*k)*np.sin(a+d0*.33)*d0
   t=.281+.354*k+(.084-.038*k)*np.cos(a+d0*.33)*d0
   g.tube(fabric(p,t,.003)[0],.0024,brass,3,n=5)
  base=fabric(0,.281+.354*k,.0)[0]+Y*.017
  orb(g,base,[.022,.012,.023],brass,3,16,8);orb(g,base+Y*.009,[.016,.01,.018],'39766f',28,15,7)
 for i in range(3):
  p=np.linspace(-1.,1.,67);t=.114+.036*i-.113*p*p
  path=fabric(.911*p,t,.033)[0];g.tube(path,.0024,'895634',3,n=5)
  for j in range(1,67,3):
   g.ring(path[j],.00425,.00091,gilt,3,R=rx(.918+1.05*(j%2)),n=8,m=4)
 g.mod=None
 from motion import A
 from fibre import flow,locks,ferrule
 a=A['N']
 rng=random_(7113)
 g.bone('tresses')
 # Avoid looking through his mane towards the nape when he bows.
 t=len(g.v)
 for i in range(27):
  frac=(i-13.)/13.
  x=frac*76.
  l=rng.normal()*5.
  yy=13.*cos(53.57*i)
  path=[[x*.671+2*l,64,73+l],[x*.83+4+l,81+yy*.27,27+l],[x+1.487*l,98+yy*.741,-21+l],[x*.78,126+yy,-79],[x*.81+l,134+yy,-125+l],[x*.447,159+yy*.41,-168],[x*.18+6,207+yy*.24,-206+l*.3],[x*.234,217+yy,-242+l],[x*.412+12,231+yy*1.1,-281+l]]
  flow(g,a,path,[7.,13.,17.7,19.,17.,14.,10.,7.6,.147],tone(a.hair,rng.uniform(.693,1.054)),.738,27,Y,i+52)
 locks(g,g.v[t:],10,rng,1,.77)
 ferrule(g,a,(5,209,-206),(0,21,-73),23,28)
def tailor(v,m):
 from motion import A
 for k in 'YNAKS':
  a=A[k]
  # The thigh underlayers sit just below the inside of the overskirt.
  for s,nm in [(1,'L'),(-1,'R')]:
   i=m['bones'].index(k+'.thigh.'+nm)
   ix=np.flatnonzero((v[:,16]==i)&(v[:,7]==23.))
   w=v[ix];fac=step(.51,.91,w[:,2]/a.hip)
   w[:,0]*=1.-.226*fac
   w[:,1]*=1.-.07*fac
   v[ix]=w
  if k not in 'AY':continue
  idx=m['bones'].index(k+'.hip')
  for j,(nm,_,start,_) in enumerate(m['groups']):
   if nm.startswith(k+' ') and '衣冠' in nm:
    end=m['groups'][j+1][2]
    q=v[start:end]
    z=q[:,2]
    base=step(a.hip-.02,a.hip+.05,z)*step(a.hip+.511,a.hip+.181,z)
    lateral=step(.04,.123,abs(q[:,0]))
    side=np.isin(q[:,7],[23,20])
    q[:,0]*=(1.-.107*base*lateral*side)
    # garment seam should hug the turned edge
    q[:,0]*=(1.-.044*step(a.hip+.241,a.hip+.076,z)*lateral*(q[:,7]==45.))
def append(source,name):
 m,v,f=maps(source)
 g=Skin();g.bones={k:i for i,k in enumerate(m['bones'])}
 travelling(g);vp,fp=g.arrays()
 assert len(g.bones)==len(m['bones'])
 listing=m['groups']+[[nm,mask,a+len(v),b+len(f)] for nm,mask,a,b in g.ranges]
 m.update(n=len(v)+len(vp),tri=len(f)+len(fp),groups=listing)
 Path(name+'.json').write_text(json.dumps(m,ensure_ascii=False))
 with open(name+'.mesh','wb') as out:
  out.write(struct.pack('4I',len(v)+len(vp),len(f)+len(fp),len(m['bones']),len(listing)))
  for i,(nm,mask,a,b) in enumerate(listing):
   end=listing[i+1][3] if i+1<len(listing) else len(f)+len(fp)
   out.write(struct.pack('4I',mask,3*b,3*(end-b),m['flags'].get(nm,0)))
  v.tofile(out);vp.astype('f').tofile(out);f.tofile(out);(fp+len(v)).astype('i').tofile(out)
 m,v,f=maps(name,True)
 tailor(v,m);v.flush()
 print('New mantle',len(vp),len(fp))
if __name__=='__main__':
 append('wardrobe','pilgrim')
 collect('assembly2',['pilgrim','hall','ritual'])
