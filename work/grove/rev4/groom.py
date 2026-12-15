from pathlib import Path
p=Path('costume.py');s=p.read_text()
s=s.replace('if a.k not in', 'if a.k not in').replace('k==\'A\' and t0<1.16','k==\'A\' and t0<1.14')
# Continuous hairline across crowns.
s=s.replace('pitch={\'Y\':10,\'A\':14,\'N\':7,\'K\':11,\'S\':5}',"pitch={'Y':8,'A':10,'N':6,'K':10,'S':4}")
s=s.replace('if t0>1.04 or (t0>.69 and k in \'YA\'):', 'if t0>.39:')
s=s.replace('T=(t0+V([0,.064,.182,.453,.9,1.275])*(pi-t0)/2.04)*s','T=(t0+V([0,.061,.187,.47,.91,1.461])*(pi-t0)/1.91)*s')
s=s.replace('Q=ini+(.886+.072*t0-ini)*V([0,.052,.153,.388,.68,.93])','''Q=ini+(.887+.07*t0-ini)*V([0,.052,.153,.388,.68,.93])
    Q-=V([0,.049,.139,.201,.1,0])*smooth(1.63,.37,t0)''')
s=s.replace('if k==\'K\' and t0<1.056:',"""if t0<.416:
    T=V([t0,t0+.016,t0+.12,t0+.47,t0+1.93,2.945])*s
    Q=V([ini,ini-.116,ini-.343,.402,.26,.704])
   if k=='K' and t0<1.056:""")
s=s.replace('if t0>2.56:path=path[:5]','''if t0>2.56:path=path[:5]
   # External ear and temple must stay clear of the swept-back hair.
   if 1.31<t0<1.91:
    path[:,0]=np.clip(path[:,0],-76.11 if k!='S' else -90.,76.11 if k!='S' else 90.)
    path[0,2]+=5.;path[1,2]+=4.''')
s=s.replace('if k==\'A\':\n   pp[:,0]+=s*9','if k==\'A\':\n   pp[:,0]+=s*3.7')
s=s.replace("pp[:,0]*=s","pp[:,0]*=s\n  pp[:3,0]-=V([6.3,3.5,1.9])*s")
s=s.replace('pp[4:,2]*=.728','pp[4:,2]*=.732')
s=s.replace('5.4 if k==\'Y\' else 11.4','4.8 if k==\'Y\' else 7.4')
s=s.replace("path[:,1]+=np.sin(j*1.83)*6+np.sin(np.arange(len(pp))*1.5+j*1.34)*5.05","""path[:,1]+=np.sin(j*1.83)*6+np.sin(np.arange(len(pp))*1.5+j*1.34)*5.05
   path[0]=V([48*s,-52,54])
   path[1]+=V([-2*s,2.,2])""")
s=s.replace('L=P[7];X0','L=P[7];X0')
s=s.replace('if k==\'S\':path[:,:2]*=1.153','''if k=='S':path[:,:2]*=1.153
  if k=='N':path[:,1]+=5.6''')
s=s.replace('for j in range(6):\n   delta','for j in range(10):\n   delta').replace('j*.58,j*2.36','j*.256,j*1.35')
s=s.replace('comb(g,a.point(P),u*V([2.,8.4,7.9,5.6,.22]),a.hair,a.hl,q=11,n=8,guide=X,fan=s*.19,key=j*2.61)','''P[-1,2]+=rng.uniform(-8.,14.)
   P[0]=V([s*43,-50,53]);P[1]+=[-s*1.,3.,3.]
   comb(g,a.point(P),u*V([1.1,5.3,5.7,3.2,.14]),a.hair,a.hl,q=13,n=7,guide=X,fan=s*.19,key=j*2.61,fly=1)''')
# Beard with secondary strand layer
s=s.replace('x=sign*(1.+62*t)','x=sign*(1.+61*t)').replace('z=-94+40*t**2.33','z=-92+48*t**2.33')
s=s.replace("z=-84.8+25*t0**2","z=-85.2+28*t0**2")
s=s.replace('for j in range(15):\n   a0=j/14;x=3.5+17.56*a0','for j in range(25):\n   a0=j/24;x=1.5+16.81*a0')
s=s.replace('r=start(x*sign,z,.26);c=start','r=start(x*sign,z,.12);c=start')
s=s.replace('P=V([r,.52*r+.48*c+V([0,-5.,-1.84]),c,pt+V([5*sign,-2,5.9])])','P=V([r,.52*r+.48*c+V([-1.5*sign,-8.,-1.24]),c+V([0,-4.44,0]),pt+V([8*sign,3,11.9])])')
s=s.replace('rr=V([.16,1.96,2.27,.14])','rr=V([.16,2.88,2.22,.11])')
s=s.replace('P=V([r,.49*r+.51*c+V([0,-4.,.34])','P=V([r,.49*r+.51*c+V([-2.1*sign,-5.47,.34])')
s=s.replace('for j in range(27):\n   t0=(j+.8)/27','for j in range(48):\n   t0=(j+.8)/48')
s=s.replace('  # moustache leaves','''  for j in range(144):
   f=rng.uniform(0,1)
   x=sign*(1+f*63.25);z=-84.5+42*f**2+rng.uniform(-4,3.1)
   st=start(x,z,.03);d=rng.uniform(27,63)
   # short wisps upstream of the long beard locks; irregular endings
   t0=V([sign*rng.uniform(-2.1,1.2),rng.uniform(-4.8,-1.6),-8])
   t1=V([-sign*3.26*f,-9.6+f*4,-20.])
   t2=V([-sign*31*f,-13.1+f*11,-d])
   if not s0:t2[2]-=10.
   q=V([st,st+t0,st+t1,st+t2])
   rr=V([.106,.825,.847,.06])*rng.uniform(.42,1.46)
   comb(g,a.point(q),rr*u,hue(),a.hl,q=8,n=5,guide=-Y,key=rng.uniform(0,5))
  # moustache leaves''')
s=s.replace('rng.uniform(.04,.236 if s0 else .73)','rng.uniform(.012,.109 if s0 else .37)')
s=s.replace('haircap(g,a,samp,rng);nape(g,a,rng);beard(g,a,rng)','haircap(g,a,samp,rng);sprays(g,a,samp,rng);nape(g,a,rng);beard(g,a,rng);crown(g,a)')
p.write_text(s)
