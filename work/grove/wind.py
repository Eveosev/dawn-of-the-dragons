from people import *
from costume import comb
def curls(g,a):
 if a.k not in 'YAK':return
 from costume import flexHair
 start=len(g.v);u=a.mm
 rng=np.random.default_rng(ord(a.k))
 for s,side in sidePairs():
  g.bone('head')
  for j in range(41 if a.fem else 14):
   f=(j+.413)/41
   # Curls form a sinuous counterpoint to the plait at the temple
   path=V([[4,-83,48],[17,-96,62],[37,-97,59],[56,-87,34],[67,-77,17],[66,-82,-2],[57,-91,-16],[53,-97,-33],[60,-95,-54],[61,-87,-68],[52,-92,-78],[47,-95,-89],[51,-93,-108],[61,-91,-120]])
   if a.k=='K':
    path[:5]=V([[7,-57,63],[19,-84,76],[42,-84,71],[57,-74,51],[72,-61,28]])
    path[4:,0]+=8.9
    path[4:,1]+=6.4
   shoulder=V([0,0,1.,4,8,11,14,13,12,11,9,12,16,12])
   path[:,0]+=f*shoulder*1.33+np.sin(np.arange(len(path))*1.376+j*.36)*(.6+f*6.)
   path[:,1]+=np.sin(np.arange(len(path))*.97+j*.927)*(1.48+f*8.)+f*6.3
   path[:,2]+=np.cos(np.arange(len(path))*1.426+f*17.7)*3.
   if s<0:path[:,0]-=V([2,2,5,7,3,3,1,5,6,5,2,2,6,6])
   path[:3,0]+=s*.73
   path[:,0]*=s
   n=int(rng.integers(6,15))
   p=path[:n].copy();p[:,2]*=rng.uniform(.917,1.09)
   w=V([.12,1.41,2.35,1.91,1.821,1.354,1.052,1.14,.93,.71,.675,.42,.382,.06])[:n]*rng.uniform(.396,1.46)
   w[-1]=.012
   tint=mix(rgb(a.hair),rgb(a.hl),rng.uniform(.061,.361))
   comb(g,a.point(p),w*u,tint,a.hl,q=3*n,n=5,guide=-Y,key=j*.213,fan=.771*s)
  for j in range(27 if a.fem else 7):
   f=(j+.52)/27;h=rng.uniform(.74,1.079)
   path=V([[40,-67,62],[63,-63,35],[71,-53,9],[70,-54,-16],[70,-67,-48],[79,-68,-74],[88,-78,-101],[85,-89,-124],[71,-109,-149],[68,-128,-167],[82,-155,-198],[111,-171,-226],[115,-178,-251],[94,-185,-281],[104,-205,-312],[137,-217,-347],[134,-216,-379],[106,-219,-427]])
   path[:,0]+=V([0,3,4,8,8,13,17,16,21,22,28,26,26,24,28,29,30,41])*(f-.5)
   path[:,1]+=V([0,1,2,3,4,6,8,12,16,14,18,13,14,26,29,31,34,41])*(.5-f)
   path[1:,0]+=np.sin(np.arange(len(path)-1)*1.273+f*8.19+1.433*s)*V([.5,1,2,4,6,7,9,11,10,14,17,18,23,23,27,34,35])
   path[1:-1,0]=.146*path[:-2,0]+.708*path[1:-1,0]+.146*path[2:,0]
   path[:,0]*=s;path[:,2]*=h
   if not a.fem:path=path[:10]
   w=V([.3,2.,3.6,5.,5.,4.,4.3,4.6,4.1,3.9,5.1,5.3,5.1,4.6,3.86,3.73,2.46,.05])[:len(path)]*rng.uniform(.388,.891)
   w[-1]=.06
   tint=mix(rgb(a.hair),rgb(a.hl),rng.uniform(.0,.27))
   comb(g,a.point(path),w*u,tint,a.hl,q=4*len(path),n=6,guide=-Y,key=2.731*j,fan=-1.12*s)
 flexHair(g,a,start,'front')
