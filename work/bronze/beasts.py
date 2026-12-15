from craft import *
# local +X is forward, +Z is dorsal
pal={
 'R':('9f3228','8d2a23','c86a3d','c28b57','3e171e','371725','a9704e','d89749','51c7a6','9e4735'),
 'N':('ad823e','a57633','c59550','e1c387','3a2418','43463a','c4b999','b89152','56a4bb','cbb991'),
 'T':('a27236','935b2a','bb8c4b','d8b37c','3d241a','4c4636','c7b895','c39451','87bb76','c19465'),
 'Z':('806539','755630','a88750','b1a072','34241a','393c2b','aa9d7b','b7955b','9eb876','ad976a'),
 'D':('323342','302c36','575666','918695','211b26','30273f','616170','938da9','83bad9','3f344f')}
eyes=lambda s: (V(.39,s*.742,.249),rz(s*1.062)@ry(-.032)@rx(s*.31))
jaw_origin=V(-.361,0,-.19)
def loft(g,controls,c,k=1,n=48,q=32,ex=.76,pattern=0):
 # x y-radius upper-z lower-z
 H=PchipInterpolator(V(controls)[:,0],V(controls)[:,1:],axis=0)
 t=np.linspace(controls[0][0],controls[-1][0],q)
 w,hi,lo=H(t).T;u=np.arange(n)[None,:]*2*pi/n
 l=lambda x: np.sign(x)*np.abs(x)**ex
 y=w[:,None]*l(np.cos(u));z=(hi+lo)[:,None]/2+((hi-lo)/2)[:,None]*l(np.sin(u))
 p=np.stack([y*0+t[:,None],y,z],2)
 shade=.84+.18*np.sin(u)+.028*np.cos(6*u+t[:,None]*4)
 g.grid(p,tone(c,1)*shade[...,None],k)
 return H
from adult import sculpt
def head(g,id):
 sculpt(g,id,pal,eyes)
