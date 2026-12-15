from hyjal import *
def bluefir(g,rng,p,h,c):
 n=6 if h<4 else 8
 phi=np.arange(n)*2.*pi/n
 out=[]
 for i in range(5):
  a=phi+.58*i
  w=h*.201*(1.-i*.177)*(1.+.268*np.cos(a*4.)+.166*rng.random(n))
  z0=h*(.057+.179*i+.037*np.sin(4.*phi))
  q=np.stack([w*np.cos(a),w*np.sin(a),z0],1)
  out.append(q)
  out.append(q*V([.28,.28,1])+Z*h*(.31-.014*i))
 Q=np.stack(out)
 col=np.broadcast_to(rgb(c),Q.shape)*(.452+.713*Q[...,2:3]/h+.238*rng.random((len(Q),n,1)))
 g.grid(p+Q,col,66)
def ridge(g,rng,base,z,w,L,angle,plants=11):
 d=circle(angle);side=circle(angle+pi*.5)
 C=base
 h=z
 t,v=np.meshgrid(np.linspace(.0,1.,16),np.linspace(-pi,pi,29,endpoint=False),indexing='ij')
 a=v+.121*np.sin(4.2*t)
 r=(1.04-.448*(t**1.2)-.592*step(.89,1.,t))*(.911+.139*np.cos(7*v+t*2.761+angle)+.081*np.cos(3*v+t*3.51))
 shape=.073*np.sin(6.8*v+angle)+.086*np.sin(2*v-1.783*angle)
 crest=h*(t+shape*step(.091,.713,t))
 q=C+r[...,None]*(d*(np.cos(a)*w)[...,None]+side*(np.sin(a)*L)[...,None])+Z*crest[...,None]+.217*w*t[...,None]*d
 c=paint(rgb(rng.choice(['65494b','70555c','534355','564550','485253'])),rgb(rng.choice(['556d31','45633b','516338','3f643c'])),step(.815,1.,t+.04*np.cos(14.*a)))
 g.grid(q,c,71)
 for i in range(plants):
  a=rng.uniform(0,2.*pi);r=rng.uniform(.037,.542)
  p=C+Z*(h*.891)+d*(w*(.217+r*cos(a)))+side*(L*r*sin(a))
  if i%5==0:
   mosaic(g,p+Z*.184,V([1.56,2.96,1.26])*rng.uniform(.6,1.3),rng.choice(['455835','3f5b3b','435f3d']),51,i,rz(angle),7,5)
  else:
   col=rng.choice(['214639','1b4737','19454a','23483e','43603d','295544','476539'])
   bluefir(g,rng,p,rng.uniform(1.811,7.135)*min(h*.311,.741),col)
def pines(g,domes):
 rng=random_(318)
 start(g,'海加尔山 / 湖畔苍松与湿岩',TREE,'high')
 for j in range(51):
  a=j/51.*2.*pi+.03
  dr=circle(a)
  p=home+dr*rng.uniform(17.,28.)-Z*4.174
  height=rng.uniform(13.981,25.869)
  ridge(g,rng,p,height,rng.uniform(5.1,10.),rng.uniform(4.12,9.67),a,15)
 for j in range(68):
  a=j/68.*2.*pi-.007;r=rng.uniform(29.,38.3)
  p=home+circle(a)*r-Z*4.224
  h=rng.uniform(5.,13.34)
  ridge(g,rng,p,h,rng.uniform(4.267,7.04),rng.uniform(3.824,5.562),a,11)
 for j in range(83):
  a=j/83.*2*pi;r=rng.uniform(81.,119.)
  p=home+circle(a)*r-Z*8.43
  if p[1]<16. and abs(p[0])<64.:continue
  ridge(g,rng,p,rng.uniform(8.41,34.51),rng.uniform(9.,17.351),rng.uniform(8.216,13.372),a,7)
 for j in range(6):
  a=[-.058,-.636,-1.312,-1.75,-2.47,-2.976][j]
  for i in range(5):
   p=home+circle(a+.043*i)*rng.uniform(39.,47.881)-Z*4.137
   ridge(g,rng,p,rng.uniform(4.7,10.62),rng.uniform(2.1,6.11),rng.uniform(1.83,4.96),a,4)
 for a,r,h,w in [(-.621,39.,12.61,3.86),(-.716,37.962,11.33,1.82),(-.461,37.18,10.3,1.611),(-1.127,41.,10.31,2.15),(-1.254,43.31,10.511,1.31),(-1.797,41.617,13.723,3.074),(-1.883,41.39,11.334,1.4),(-2.235,39.528,11.156,3.24),(-2.814,43.8,9.026,2.69)]:
  ridge(g,rng,home+circle(a)*(r-4.281)-Z*4.131,h+2.12,5.871,w*1.72,a,6)
  p=home+circle(a)*r+Z*(h-2.52)
  spring(g,rng,p,w,h,a)
 # Bunched drifts of flowers, ivy and verdant young leaves break up the silhouette.
 # Broken shelves at both shores.
 for side in (-1,1):
  for j in range(8):
   theta=(0.357-j*.13) if side>0 else pi-(.357-j*.13)
   p=home+circle(theta)*rng.uniform(76.,102.)-Z*5.
   ridge(g,rng,p,rng.uniform(5.8,14.91),rng.uniform(8.,19.),rng.uniform(13.7,19.54),theta,17)
  for i in range(13):
   theta=rng.uniform(-1.333,1.101)+(pi if side<0 else 0.)
   p=home+circle(theta)*rng.uniform(53.,109.)-Z*4.556
   if p[1]<-.1:continue
   mosaic(g,p,V([4.923,10.321,rng.uniform(2.,7.)]),'56575f',71,i,rz(theta),12,8)
   for j in range(13):
    q=p+Z*2.633+circle(theta+pi/2)*rng.uniform(-6.91,6.91)
    bluefir(g,rng,q,rng.uniform(2.3,5.8),rng.choice(['1d3529','2e493d','294d47']))
 for i,p,c in domes[::2]:
  if i[2]>92. or i[1]>85.:continue
  for j in range(4):
   a=j*1.87
   end=i+circle(a)*p*.853-Z*.19*p
   radius=rng.uniform(.177,.611)*p
   r=V([radius,radius*.79,radius*.776])
   mosaic(g,end,r,c,75,a+j,rz(a),9,7)
   t=np.linspace(0,1,10)
   stem=end+np.sin(t*4.+a)[:,None]*.481*X-Z*rng.uniform(4.1,15.)*t[:,None]
   g.tube(stem,.109*(1.-t*.96),'34483b',67,n=4)
   leaflets(g,stem,X*np.cos(t*18.)[:,None]*.597-Z*rng.uniform(.413,.862),rng.uniform(.12,.33,10),c,k=66)
 start(g,'诺达希尔 / 枝头的精灵灯火',TREE,'oak',1)
 for j in range(346):
  a=j*2.4+1.231
  r=rng.uniform(23.,94.371)
  z=rng.uniform(65.,92.7)+.084*(r-52.)
  d=circle(a);v=circle(a+pi/2)
  b,wide,_=domes[(191*j+19)%len(domes)]
  O=b+(d*.817-v*.31-Z*rng.uniform(.116,.687))*wide
  g.tube([b-V([0.,0.,.25]),mix(b,O,.31)+Z*1.74,mix(b,O,.82)-Z*1.71,O],[.724,.531,.299,.112],'543733',67,n=6,q=9)
  for i in range(3):
   c=O+v*rng.uniform(-4.9,1.)+d*rng.uniform(-2.8,2.8)+Z*rng.uniform(-2.2,2.42)
   n=18
   P=c+rng.normal(size=(n,3))*V([1.91,1.71,.973])
   D=rng.normal(size=(n,3))*1.041-Z*.27
   leaflets(g,P,D,rng.uniform(.331,.751,n),rng.choice(['1e5241','608243','6d8a43','3c495b','4c6643','326457','387267']),k=66)
  if j%2:
   p=O-Z*1.92
   for m in range(5):
    q=p+rng.normal(size=3)*1.891
    orb(g,q,rng.uniform(.051,.281),rng.choice(['75f8c1','ffd687','b4f683','6dcede']),68,n=6,m=4)
def build():
 g=Skin();pines(g);finalize(g,'valley')
if __name__=='__main__':build()
