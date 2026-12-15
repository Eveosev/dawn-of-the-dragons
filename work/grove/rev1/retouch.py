from pathlib import Path
p=Path('costume.py');s=p.read_text().replace('if t0<.416:', 'if t0<.416:').replace('Q=V([ini,ini-.116,ini-.343,.402,.26,.704])','''Q=V([ini,ini-.116,ini-.343,.402,.26,.704])
    z0*=.49''')
s=s.replace("if k in 'SN':continue","if k in 'SN':continue")
s=s.replace('for j in range(25):\n   a0=j/24;x=1.5+16.81*a0','for j in range(0 if s0 else 24):\n   a0=j/23;x=.34+16.61*a0')
s=s.replace('z=-54.7-4.7*a0','z=-55.3-4.7*a0')
s=s.replace('r=start(x*sign,z,.12);c=start','r=start(x*sign,z,-.406);c=start')
s=s.replace('r=start(x,z,0.)','r=start(x,z,1.37)')
s=s.replace('pts=V([[58*s,-73,51],[74*s,-58,22]','pts=V([[56*s,-45,53],[71*s,-55,27]')
s=s.replace('samp=cap_shape(a)\n haircap(g,a,samp,rng);sprays(g,a,samp,rng);nape(g,a,rng);beard(g,a,rng);crown(g,a)','''samp=cap_shape(a)
 haircap(g,a,samp,rng);sprays(g,a,samp,rng);nape(g,a,rng);beard(g,a,rng)
 # Preserve space behind the helix instead of allowing locks to cross through it.
 for data in g.v[-len(g.v):]:
  if data[0,7]!=22 or int(data[0,16])!=g.bindex('head'):continue
  w=(data[:,:3]-a.eyes)/a.mm;x,y,z=w.T
  width=89 if a.orc else 73
  sh=step(-10.,5.,y)*step(39.,12.,y)*step(21.,-2.,z)*step(-70.,-38.,z)
  dx=np.maximum(0,abs(x)-width)
  dz=sh*step(width-1,width+4,abs(x))
  data[:,0]-=a.mm*np.sign(x)*dx*sh
  data[:,2]+=a.mm*dz*.313*np.clip(6-z,0,11.)
 crown(g,a)''')
s=s.replace('for data in g.v[-len(g.v):]:','for data in reversed(g.v):\n  if data[0,7]==20:break')
s=s.replace('guide=unit(P[1]),fan=.47,key=i*.482,fly=int(i%4==0))','guide=unit(P[1]),fan=.47,key=i*.482,fly=int(i%4==0))')
s+="""
 # asymmetrical sweep over the centre line
 for j in range(20 if k in 'YA' else 9):
  t=j/19.;start=-.43+t*.71
  p0=line(a,start);L=(13 if k=='A' else 8 if k=='Y' else 4.71)
  T=V([start-.064,start-.02,start+.14,start+.38,start+.82,start+1.226,start+1.866,start+2.382])
  Q=V([p0-.034*t,p0-.053-.05*t,.776-t*.10,.683-t*.275,.601-t*.24,.521-t*.171,.667,.812])
  Z0=V([-2,4.,L+1,L+5,L+7,L+4,6,1.])+rng.uniform(-3.6,2.7)
  P=samp(T,Q,Z0)
  col=mix(rgb(a.hair),rgb(a.hl),rng.uniform(.02,.192))
  comb(g,a.point(P),u*rng.uniform(.57,1.15)*V([.1,2.48,3.71,4.64,5.21,4.67,3.31,.06]),col,a.hl,22,7,guide=unit(P[1]),fan=.773,fly=j%2,key=4.1*j)
"""
p.write_text(s)
