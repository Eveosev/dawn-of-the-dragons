from pathlib import Path
p=Path('people.py');s=p.read_text()
for a,b in [
('b39ab5 83ecbe','ac95bc 70d8aa'),('778957 a6b8cc','668968 7babbe'),('b57d56 4dccff','aa7a5b 52bdf4'),('d08d6e ffbb62','c78976 f7b363'),
('8d455e','84485e'),('a02a3d','962d42'),
('top=step(-28,1.8,z)','top=step(-29,2.48,z)'),
('mask=ear*(.252+.748*top)','mask=ear*(.331+.669*top)*(.793+.207*step(-7,14,y))'),
('ear=step(65 if self.fem else 70,83 if self.fem else 88,a)*step(-38,-18,z)*step(20,1,z)*step(-39,-9,y)*step(44,12,y)','ear=step(71 if self.fem else 75,86 if self.fem else 89,a)*step(-43,-16,z)*step(9 if self.fem else 15,-5.2 if self.fem else .8,z)*step(-27,-9,y)*step(44,17,y)'),
('upperB=8.9 if fem else 7.26','upperB=7.54 if fem else 6.87'),
('ht=(upperB-2.12*bell(ab,0,3.1)+1.4*bell(ab,6,.0+2.94))*step(26 if fem else 28,11.,ab)','ht=(upperB-1.74*bell(ab,0,4.31)+1.23*bell(ab,6,4.14))*np.clip(1.-(ab/(25.5 if fem else 27))**1.64,0.,1.)'),
('hb=(10.57 if fem else 9.56)*step(26 if fem else 29,10,ab)','hb=(10.25 if fem else 8.84)*np.clip(1.-(ab/(24 if fem else 27))**1.82,0.,1.)'),
('lip=front*step(ht+1,ht-1,h)*step(-hb-1.2,-hb+1.05,h)*step(27 if fem else 29,18,ab)','lip=front*step(ht+2.35,ht-1.72,h)*step(-hb-2.43,-hb+1.93,h)*step(28.1 if fem else 30,18.8,ab)'),
('rgb(a.lip),lip*.951','rgb(a.lip),lip*(.906 if fem else .648)'),
('dot(dx,dz,1.14,1.36)*step(-35,-67,y)*.92','dot(dx,dz,.742,.881)*step(-35,-67,y)*.51'),
('wr*(1.05 if k==\'N\' else .82)','wr*(.87 if k==\'N\' else .45)'),
('wr*.264','wr*(.215 if k=="N" else .127)'),
('d=-104 if fem else -101.6','d=-104.3 if fem else -101.38'),
('4.6 if i else 3.89)+1.81*np.cos(2*t)','6.34 if i else 2.81)+.04*np.cos(2*t)'),
('2.93 if not i else 2.63,2.56,5.57 if not i else 4.73','3.01 if not i else 2.88,2.53,6.05 if not i else 4.21'),
('V(13.38,12.71,12.55)','V(13.53,12.53,12.67)'),
('bx=V([10.3,15.8,22.,32,41,48,55,61,66]) if fem else V([8.,12.7,19,30,39,47,55,62,68.])','bx=V([11.5,15.9,22.,32,41,48,55,61,66]) if fem else V([10.6,15.8,21.4,30,39,47,55,62,66.])'),
('P=brow(bx,bz,-1.24);B=brow(bx,bz+2.,-1.29)-P','P=brow(bx,bz,-.615);B=brow(bx,bz+2.,-.634)-P'),
("'Y':2.69,'A':2.95,'N':4.83,'K':4.33,'S':5.762","'Y':2.55,'A':2.84,'N':4.61,'K':3.88,'S':5.56"),
('for n in range(6):\n   u0=(n/5-.5)*2','for n in range(9):\n   u0=(n/8-.5)*2'),
('G[:,0]+=s*.001*u0','G[:,0]+=s*.00192*u0'),
('rr=(.62+.38*(1.-abs(u0)))*rad*width*u*.59','rr=(.63+.37*(1.-abs(u0)))*rad*width*u*.31'),
('g.tube(G,rr,c,22,n=7)','''g.tube(G,rr,c,22,n=6)
  rng=np.random.default_rng(512+s)
  for n in range(71):
   d0=rng.uniform(-1.,.89);t0=rng.uniform(0.,.82);t1=min(1.,t0+rng.uniform(.115,.229))
   uu=np.linspace(t0,t1,5);x0=uu*25.
   Q=np.stack([np.interp(x0,np.arange(len(P)),v) for v in P.T],-1)
   D=np.stack([np.interp(x0,np.arange(len(P)),v) for v in B.T],-1)
   w=np.interp(x0,np.arange(len(P)),rad)
   Q+=D*(np.linspace(d0,d0*.48+.6,5)*w*width*.61)[:,None]
   Q[:,1]-=(.94-.44*abs(d0))*u*w*width*.61
   Q[:,0]+=s*(uu-.05)*.00165
   col=mix(rgb(bc),rgb(a.hl),rng.uniform(.005,.44) if k!='N' else rng.uniform(.38,.84))
   g.tube(Q,u*V([.148,.216,.19,.117,.021]),col,22,n=4)'''),
("H@about(center,rz(look[0]-s*.0275)@rx(-look[1]))","H@about(center,rz(look[0]-s*.024)@rx(-look[1]),off=u*V(0,3.9*smooth(.57,1.,blink),-.345*blink))"),
('(.537 if a.fem else .452)','(.556 if a.fem else .534)'),
('(.316 if a.fem else .348)','(.328 if a.fem else .379)'),
('-.66*bl','-.82*bl'),
('-.63*bl,.368*bl','-.93*bl,.537*bl'),
('1.1*t','1.1*t'),
]:
 if a not in s:print('missing',a)
 s=s.replace(a,b)
p.write_text(s)
p=Path('cine.metal');s=p.read_text().replace('float dist=length(h),r=dist/.475','float dist=length(h),r=dist/.493')
s=s.replace('float3 iris=base*(.226+.67*pow(fib,2.1f)+.45*filaments+.167*(1.-r));','''float3 iris=base*(.072+.57*pow(fib,2.3f)+.162*filaments+.09*(1.-r));
  iris*=.58+.68*filaments+.17*sin(ang*127.+fib*3.);
  iris*=.8+.21*cos((r+fib*.253)*32.);''')
s=s.replace('smoothstep(.369,.431,r+.094*fib)','smoothstep(.414,.49,r+.084*fib)').replace('smoothstep(.793,.999,r+.041*fib)','smoothstep(.741,.979,r+.035*fib)')
s=s.replace('out*=1.-.46*smoothstep(.071,.355,h.y);','''out*=1.-.65*smoothstep(-.114,.296,h.y);
  out*=.824+.176*vis;
  float2 pos=h-float2(-.15,.156);
  out+=float3(1.74,1.81,2.1)*exp(-dot(pos,pos)*372.);
  pos=h-float2(.237,.086);
  out+=float3(.74,.542,.421)*exp(-dot(pos,pos)*866.);
  out+=float3(.029,.038,.044)*exp(-sq((h.y-.121+.24*h.x*h.x)*12.));''')
s=s.replace('if(m==26)out*=.437;', '''if(m==26)out*=.43;
  if(m==27)out+=base*.069;''')
p.write_text(s)
