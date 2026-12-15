"""Oral cavity, ivory and mandibular deformation for S. Coordinates below in face-local millimetres."""
from unit import *
from motion import A
def carve(g):
 g.group('S · 萨尔 / 牙弓与口腔',16,'S.')
 a=A['S'];u=a.mm;o=V([0,0,a.H])
 def loc(p):return o+u*p
 # Close the passage behind the cheeks with a soft, vertically deforming dark mucosal lining.
 g.bone('head')
 X0,Y0=np.meshgrid(np.linspace(-1,1,61),np.linspace(0,1,27),indexing='ij')
 x=57.3*np.sin(X0*1.887);z=-106.+Y0*54.
 y=-106.+41.06*X0**2+4.53*np.sin(Y0*pi)
 noise=.936+.061*np.sin(4.33*x+z*.48)
 c=paint(rgb('2a0d19'),rgb('511f24'),.33*X0**2+.21*Y0)*noise[...,None]
 g.grid(loc(np.stack((x,y,z),-1)),c,26,False)
 h=step(.51,.03,Y0)
 g.weight({'jaw':h.reshape(-1),'head':(1.-h).reshape(-1)})
 # Buccal planes close the molar recess obliquely; carry the lower corners with the jaw.
 for side in [-1.,1.]:
  a0,b0=np.meshgrid(np.linspace(.0,1.,32),np.linspace(.0,1.,29),indexing='ij')
  x=side*(41.32+2.646*np.sin(a0*pi)-2.224*bell(a0,.15,.127))
  y=-126.37+43.873*a0+3.397*bell(b0,1.,.287)+2.13*bell(b0,.0,.231)
  z=-92.119+23.761*b0
  cc=paint(rgb('502329'),rgb('270f19'),.573+.362*a0)
  g.grid(loc(np.stack([x,y,z],-1)),cc,26,False)
  h=step(.728,.248,b0);g.weight({'jaw':h.ravel(),'head':(1.-h).ravel()})
 # Incisor roots disappear into the alveolar surfaces. Upper and lower arcs do not share the same radius.
 for arc,base in enumerate(['head','jaw']):
  g.bone(base)
  zsgn=1. if arc==0 else -1.
  xs=np.linspace(-1.,1.,78)
  z0=-77.32 if arc==0 else -80.173
  for side0 in range(2):
   r=np.linspace(.0,1.,13)
   p,v=np.meshgrid(xs,r,indexing='ij')
   x=49.71*p;z=z0+zsgn*(.82+v*15.+1.39*bell(p,0.,.566))-.811*p*p
   y=-127.054+18.4*p*p+4.83*abs(p)**6+1.5*np.cos(v*pi)
   if side0:y+=12.61-8.42*v
   else:y-=(1.-v)*2.76
   y-=arc*2.16
   y+=.42*np.cos(p*32.11+.171*arc)
   c=paint(rgb('311822'),rgb('85483a'),(.11+.761*bell(p,.0,.951))*(1.-v*.647))
   g.grid(loc(np.stack((x,y,z),-1)),c,26,False)
  for i in range(12):
   h=i-5.5
   x0=h*8.209-.041*h**3
   y0=-130.64+.00749*x0*x0-arc*2.26+1.71*(abs(h)/6)**5
   # Age, a small chip, asymmetric wear; softly squared rather than spherical crowns.
   ztip=(-81.11 if arc==0 else -75.28)+.52*sin(i*6.61+1.714*arc)+.423*cos(5.331*i+.611)+(1.31 if i==3 else .0)*zsgn
   w=4.094-.0283*h*h-.15*arc
   t,a0=np.meshgrid(np.linspace(0.,1.,14),np.linspace(0,2*pi,22,endpoint=False),indexing='ij')
   def signed(y,e):return np.sign(y)*np.abs(y)**e
   q=signed(np.cos(a0),.588);r=signed(np.sin(a0),.65)
   body=np.clip(1.-(t-.397)**4*3.838,.467,1.)
   bevel=.614+.386*step(.0,.137,t)
   xx=q*w*bevel*body
   yy=r*2.864*(.115+.885*step(.0,.151,t))+.974*(t-.281)
   zz=ztip+zsgn*(t*11.52-.727*bell(t,.116,.087)+.18*q+.127*np.sin(q*3.81+i*.756)+.237*np.abs(q)**3+.207*abs(r)**3+.208*np.sin(a0+i*.37)*(1.-t)**4)
   if i==3 or i==9:zz+=zsgn*1.29*bell(q,.33,.41)*bell(t,0.,.124)
   P=np.stack([xx,yy,zz-ztip],-1)@(rz(.01486*x0-.0471*sin(i*1.846))@ry(.029*cos(i*.8))).T+V([x0,y0,ztip])
   dis=.9-.632*step(.37,.879,t)-.114*(h/6)**2
   col=paint(rgb('715042'),rgb('c8a879'),np.clip(.034+dis,.0,.97))
   col*=((.639+.025*np.sin(11*q)+.0116*np.sin(a0*11.6+1.441*t))*(.976-.096*arc))[:,:,None]
   g.grid(loc(P),col,27,True,flip=arc==1)
   cap=(P[0].mean(0)+V([0.,.0,-.243*zsgn]))
   ii=np.arange(1,len(P[0])+1);nf=np.stack([ii,np.roll(ii,-1),ii*0],1)
   g.mesh(loc(np.vstack([cap,P[0]])),nf if arc else nf[:,::-1],np.vstack([col[0].mean(0),col[0]]),27)
 # The top of the tongue rises behind the inner edge of the lower incisors.
 g.bone('jaw')
 a0,b=np.meshgrid(np.linspace(-1.,1.,39),np.linspace(-1.,1.,28),indexing='ij')
 x=31.5*a0
 y=-105.82+b*22.36+4.277*a0**2
 z=-78.014-5.734*a0**2-3.763*b**2+1.027*b-.687*bell(a0,.0,.077)
 al=.9-.124*np.sin(a0*17.+2.14*b)-.16*a0*a0
 cc=paint(rgb('5d2227'),rgb('7f3b42'),(.533+.444*bell(b,-.416,.371))*al)
 g.grid(loc(np.stack([x,y,z],-1)),cc,26,False)
def tune(source='pilgrim',name='elder'):
 # Keep all original bone names and vertex indices so previous action clips remain valid.
 m,v,f=maps(source);g=Skin();g.bones={k:i for i,k in enumerate(m['bones'])}
 carve(g);p,faces=g.arrays()
 assert len(g.bones)==len(m['bones'])
 listing=m['groups']+[[nm,mask,a+len(v),b+len(f)] for nm,mask,a,b in g.ranges]
 m.update(n=len(v)+len(p),tri=len(f)+len(faces),groups=listing)
 Path(name+'.json').write_text(json.dumps(m,ensure_ascii=False))
 with open(name+'.mesh','wb') as out:
  out.write(struct.pack('4I',m['n'],m['tri'],len(m['bones']),len(listing)))
  for j,(nm,mask,a,b) in enumerate(listing):
   end=listing[j+1][3] if j+1<len(listing) else m['tri']
   out.write(struct.pack('4I',mask,3*b,3*(end-b),m['flags'].get(nm,0)))
  v.tofile(out);p.astype('f').tofile(out);f.tofile(out);(faces+len(v)).astype('i').tofile(out)
 m,v,f=maps(name,True)
 j=next(i for i,a in enumerate(m['groups']) if a[0]=='S · 萨尔 / 面部')
 sub=v[m['groups'][j][2]:m['groups'][j+1][2]]
 assert len(sub)==92658
 origin=V([0.,0.,A['S'].H]);u=A['S'].mm
 # Recess the original interdental undercut. The closed arched liner is now in front of it.
 section=sub[65606:67830]
 pos=(section[:,:3]-origin)/u
 pos[:,1]+=24.;pos[:,0]*=.791
 section[:,:3]=origin+pos*u
 # The two smaller canines break the lip silhouette as the jaw opens.
 for i in [70609,83023]:
  block=sub[i:i+2541]
  p=(block[:,:3]-origin)/u
  w=step(-84.,-69.,p[:,2]);p[:,2]+=w*1.523;p[:,1]-=1.434+2.011*w
  p[:,0]=p[:,0]+np.sign(p[:,0])*.268
  block[:,:3]=origin+p*u
 v.flush()
if __name__=='__main__':tune()
