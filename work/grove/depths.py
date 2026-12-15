"""Underground growth and the amphitheatre of the old guardians. Coordinates in metres."""
from unit import *
from forest import mosaic
def path(y):
 y=np.asarray(y)
 return np.stack((.713*np.sin(y*.419+.38)+.331*np.cos(y*.927+.23),y,1.78-.278*y+.241*np.cos(.538*y)),axis=-1)
def root(y):
 y=np.asarray(y)
 return path(y)+np.stack((.511*np.sin(.933*y+.337),y*.0,.126*np.cos(1.281*y+.36)),axis=-1)
def sap(g):
 start(g,'根系 / 地底回廊',ROOTS,'vein')
 rng=np.random.default_rng(446)
 w=np.linspace(-5.,25.,123);p=path(w)
 for i in range(18):
  a=2.*pi*i/18+.317+.141*np.sin(w*.638+i*.916)+.103*w
  d=rng.uniform(2.565,4.362)+.236*np.cos(.86*w+i*.52)+.163*np.sin(w*.418+i*3.126)
  off=np.stack((np.cos(a)*d,w*0.,np.sin(a)*d*1.096),-1)
  q=p+off+Z*.69
  r=rng.uniform(.413,1.016)+.181*np.sin(.761*w+i*3.)+.133*np.cos(1.318*w-i*.971)
  twist(g,q,r,rng.choice(['39292b','261e22','55352e','3c2f2a','3f322a']),50,n=19,q=143,tex=.653,rib=.096,rng=i*2.15)
  for j in range(3):
   a0=rng.uniform(.0,2.*pi)+.397*w+.264*np.sin(w*1.083+j*1.782)
   side=np.stack((np.cos(a0),w*0.,np.sin(a0)),-1)
   twist(g,q+side*r[:,None]*.978,r*.213,'5c4034',50,8,112,tex=.661,rng=j+1.6*i)
   if j==0:twist(g,q+side*r[:,None]*1.136,r*.023,rng.choice(['9d721e','294b36','6c8d36','728333']),65,5,139)
  for j in range(13):
   h=rng.integers(3,len(q)-4);rad=rng.uniform(.41,2.)
   mosaic(g,q[h]+1.16*unit(off[h]),V([.978,1.342,.913])*rad,rng.choice(['383543','323943','223345']),52,h,rz(h*1.813),13,9)
 # Main fork. Fine vein filaments leave and rejoin a charred root.
 w=np.linspace(-4.,26.,211);p=root(w)
 r=.273-.003*w+.043*np.cos(2.8*w+.69)+.036*np.sin(1.32*w-1.)
 twist(g,p,r,'4b2c23',50,38,271,tex=1.142,rib=.089,rng=.625)
 for i in range(18):
  a0=i*2.399+.471*w+.57*np.cos(.599*w+.2*i)+.213*np.sin(w*1.071+1.66*i)
  side=np.stack((np.cos(a0),w*0.,np.sin(a0)),-1)
  left=np.stack((-np.sin(a0),w*0.,np.cos(a0)),-1)
  q=p+side*r[:,None]*1.028;v=r*rng.uniform(.11,.239)
  twist(g,q,v,rng.choice(['5e3322','614431','442824']),50,8,222,rib=.023,tex=2.21,rng=i*2.13)
  dr=.56+.314*np.sin(w*3.66+i*.72)+.11*np.sin(w*7.13+i*1.69)
  for j in range(1+(i%2)):
   off=np.sin(3.13*w+i*1.68+j*1.96)
   curve=p+side*((1.037+j*.053)*r+v)[:,None]+left*(.713*v*off)[:,None]
   twist(g,curve,v*(.133 if j else .421)*dr,rng.choice(['ffe357','ffb933','e68a23','ffe29a','ffd76d']),65,6,274,rib=.068,rng=j*7.031)
 for i in range(51):
  y0=rng.uniform(-.1,21.);u=np.linspace(0.,1.,25);d=rng.uniform(1.86,4.211)*(-1 if i%2 else 1)
  out=rng.uniform(-2.843,.426)
  y1=rng.uniform(2.2,6.41)
  q=root(y0+u*y1)+X*(u*d)[:,None]+Z*((out-.41*np.cos(i+7.41*u))*u)[:,None]
  v=rng.uniform(.062,.194)*(1.26-u)
  twist(g,q,v,'492c20',50,9,31,rng=i*2.871)
  twist(g,q+v[:,None]*Z*.886,v*.183,'eeb946',65,5,38,rng=.7*i)
 # Stone around the roots narrows toward a distant light
 for i in range(540):
  y=rng.uniform(-3.,26.);a=rng.uniform(0.,2.*pi)
  loc=path(y)+Z*.832+(X*cos(a)+Z*sin(a))*rng.uniform(4.44,6.734)
  mosaic(g,loc,rng.uniform(.41,2.27)*V([.971,1.634,.947]),rng.choice(['4b443c','2c3541','41322b','332822']),52,i*.713,ry(a)@rx(-.3),11,7)
def carved(g,rot,c,pivot):
 # The bronze dragon of the opening, re-used as a carved relief over the five seats.
 m,v,f=maps('peaks')
 _,_,a,k=m['groups'][2];b,h=m['groups'][3][-2:]
 sub=v[a:b];faces=f[k:h]-a
 head=np.array([n.startswith(('忆N.skull','忆N.jaw','忆N.eye','忆N.up','忆N.dn','忆N.brow','忆N.neck')) for n in m['bones']])[sub[:,3].astype(int)]
 fs=faces[head[faces].all(axis=1)]
 ids,back=np.unique(fs.reshape(-1),return_inverse=True)
 sub=sub[ids]
 pts=(sub[:,:3]+V([2.765,.374,-2.936]))*1.633
 norm=unit(sub[:,4:7]@rot.T)
 rel=.467+.797*sub[:,8:11].mean(1)
 paint0=paint(rgb('414452'),rgb(c),.096+.071*rel)
 color=paint0*rel[:,None]
 mat=np.where(np.isin(sub[:,7],[6.]),65.,52.)
 aux=np.stack([pts[:,0]*.813+pts[:,1]*.571,pts[:,2]*1.137,np.ones(len(pts))*.945],axis=-1)
 g.mesh(pts@rot.T+pivot,back.reshape(-1,3),color,52,norm=norm,aux=aux)
def vault(g):
 start(g,'旧日 / 龙王之厅',BOWER,'ruin')
 rng=np.random.default_rng(766)
 rock=['343440','3f4148','262332','343240','242c37','2a2f36']
 origin=V([0,0,0])
 # A deep perimeter of folded volcanic stone.
 for i in range(83):
  a=2*pi*i/83;d=circle(a);q=d*rng.uniform(23.,32.)
  s=rng.uniform(2.6,6.71)
  twist(g,[q*1.19-Z*14,q*1.014+Z*.5,q*.993+Z*10,q*.791+Z*21.,q*.56+Z*27.],[s*1.46,s*1.18,s*.886,s*.892,s*1.267],rng.choice(rock),52,n=15,q=16,up=Y,tex=.238,rib=.134,rng=i*1.07)
  for j in range(9):
   p=q*rng.uniform(.817,1.07)+Z*rng.uniform(-8.,23.)
   mosaic(g,p,rng.uniform(.416,2.756)*V([1.,1.32,2.21]),rng.choice(rock),52,i+j,rz(a)@ry(-.217),10,7)
  if i%3==1:
   loc=circle(a)*rng.uniform(13.043,22.786)+Z*rng.uniform(19.,26.)
   twist(g,[loc,loc-Z*2.53,loc-Z*rng.uniform(3.,9.874)],[2.731,1.293,.042],rng.choice(rock),52,10,11,Y,rng=.27*i)
 for i in range(312):
  a=2.4*i;d=circle(a);rad=rng.uniform(11.13,27.625)
  p=rad*d+Z*rng.uniform(-6.,-1.873)
  mosaic(g,p,rng.uniform(.483,3.7)*V([1.236,1.796,1.211]),rng.choice(rock),52,i,rz(a),14,9)
 # The meeting place is broken away from the surrounding rock.
 disk(g,origin,[.14,3.,7.15,10.174,10.613,10.57,10.31,.014],[-18.,-14.,-6.03,-1.324,-.814,-.123,-.043,-.043],'46434c',52,146)
 for i in range(5):
  h=.38+i*.118
  disk(g,origin,[5.778-i*.38,5.78-i*.38,5.7-i*.38,.014],[-.15,h-.081,h,h],'443c40',52,164)
  g.ring(origin+Z*(h-.084),5.785-i*.38,.028,'b69266',53,n=212)
 for j in range(9):
  r=[2.433,2.563,3.146,3.267,6.69,7.742,8.211,8.317,10.433][j];h=.857 if r<4. else -.023
  g.ring(origin+Z*h,r,.018 if j%2 else .032,'be844d' if j%2 else '83441d',65 if j in [0,3,5,7] else 53,n=228)
 palette=['fba540','e26e5b','8471b7','47bfea','5be7a3']
 for i in range(5):
  a=2*pi*i/5+.212;d=circle(a);v=circle(a+pi*.5);c=palette[i]
  q=d*12.864
  # Two tall clustered columns and an illuminated lanceolate arch.
  for s in [-1,1]:
   p=q+v*s*3.146
   disk(g,p,[1.313,1.63,1.49,.923,.741,.71,.893,1.46,1.417],[-4.,-.22,.17,.52,1.05,10.51,11.32,11.92,12.25],'49414b',52,n=38)
   for h,r in [(.31,1.296),(1.189,.751),(1.46,.735),(8.367,.721),(11.016,.864),(11.87,1.47)]:
    g.ring(p+Z*h,r,.066,'ae6b3d',53,n=52)
   for j in range(7):
    dv=circle(a+j*.355+pi-1.066)
    g.tube([p+dv*.724+Z*h for h in [.91,1.543,9.431,10.611,11.209]],[.026,.072,.094,.116,.132],'774830',53,n=6)
   for j in range(3):
    q0=[p+Z*(7.34+j)+d*(j*.37),p+.11*v*(-s)+Z*(8.632+j)+d*(j*.34),q+2.419*v*s+Z*(10.571+.81*j)+d*(j*.361),q+1.34*v*s+Z*(11.932+.726*j)+d*(j*.321),q+Z*(13.281+j*.737)+d*(j*.28)]
    twist(g,q0,[.347,.353,.31,.19,.093],'725744',53,12,33,up=d,rng=i*.23)
    if j==0:g.tube([f-.286*d for f in q0],.037,c,65,6,q=41)
   for j in range(21):
    dv=circle(a+rng.uniform(-1.641,1.641));p0=p+dv*rng.uniform(.112,1.926)+Z*.171
    high=rng.uniform(.45,3.18)
    twist(g,[p0-.264*Z,p0+Z*(high*.63),p0+Z*high+.437*dv],[.341,.176,.016],rng.choice(rock),52,6,7,Y,rng=j*.619)
   for j in range(23):
    dv=circle(a+rng.uniform(-1.18,1.18)+pi);p0=p+dv*rng.uniform(.91,2.07)+Z*rng.uniform(.063,6.348)
    orb(g,p0,rng.uniform(.018,.05),c,65,7,6)
  p=q+Z*5.641
  carved(g,rz(a+pi)@ry(.168),c,p)
  g.ring(q-d*.67+Z*6.847,2.784,.114,'a87947',53,R=rz(a)@ry(pi*.5),n=127)
  g.ring(q-d*.788+Z*6.847,2.851,.041,c,65,R=rz(a)@ry(pi*.5),n=127)
  for j in range(12):
   a0=j*2.*pi/12.
   loc=q-d*.841+Z*6.847+(v*cos(a0)+Z*sin(a0))*2.763
   orb(g,loc,.084,c,65,n=10)
  for s in [-1,1]:
   arch=[(1.7,.0,.86),(2.943,.36,.85),(3.61,.686,.848),(5.774,1.53,-.08),(7.624,1.561,-.015),(8.947,.743,-.023),(9.83,.0,-.026)]
   for h0 in [arch[:3],arch[3:]]:
    g.tube([x*d+s*y*v+z*Z for x,y,z in h0],.046,c,65,7,q=33)
  g.ring(d*7.536-Z*.013,1.07,.047,'ceae72',53,n=66)
  g.ring(d*7.536-Z*.007,.748,.024,c,65,n=62)
 # The untouched central plinth. Nothing is identified until the following episode.
 disk(g,origin,[.89,.94,.74,.621,.435,.54,.69,.67,.021],[.73,1.06,1.146,1.301,1.587,1.75,1.81,1.946,1.954],'8e643b',53)
 for h,r in [(1.06,.944),(1.842,.694),(1.947,.647)]:g.ring(Z*h,r,.028,'e5a644',65,n=86)
 start(g,'旧日 / 金色回响',BOWER,'crown',1)
 g.joint('sun',origin,'root',.471)
 for j in range(3):
  g.ring(origin,.563+j*.054,.015 if j!=1 else .007,'ffc361',65,R=rx(pi*.5),n=117)
 for i in range(30):
  r=rx(pi*.5)@rz(i*2.*pi/30)
  o=Z*.103 if i%5==0 else Z*.024
  g.tube([r@X*.57,r@X*(.524 if i%5 else .397)],.013 if i%5==0 else .0076,'fab447',65,n=6)
 for j in range(5):
  R=rx(pi*.5)@rz(j*2*pi/5)
  for s in [-1,1]:
   p=[R@V([x,y*s,0]) for x,y in [(0.,0.),(.129,.038),(.161,.126),(.226,.097),(.311,.071),(.387,.117),(.537,0)]]
   g.tube(p,.009,'ffe69a',65,n=6,q=22)
 orb(g,origin,.061,'ffffdf',65,n=24,m=16)
def make():
 g=Skin();sap(g);vault(g)
 finalize(g,'depths')
 collect('below',['pilgrim','ritual','depths'])
if __name__=='__main__':make()
