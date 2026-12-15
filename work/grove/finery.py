from pathlib import Path
d=Path('drape.py')
s=d.read_text().replace('from vestments import suit\n suit','from vestments import suit,throat\n throat(g,a)\n suit')
s=s.replace(' # waist cinch',''' # waist cinch''').replace(' for d in g.v[L:]:',' for d in g.v[L:]:')
s=s.replace("k=a.k;modelHead(g,a);tresses(g,a);crests(g,a)","k=a.k;modelHead(g,a);tresses(g,a);crests(g,a);body0=len(g.v)")
s=s.replace(' legs(g,a);mantle(g,a);seatedLayer(g,a)',''' legs(g,a);mantle(g,a);seatedLayer(g,a)
 # a different waist-to-chest ratio and palette for each wearer
 for d in g.v[body0:]:
  x,y,z=d[:,:3].T
  frac=step(a.hip+.484,a.hip+.191,z)*step(a.hip-.24,a.hip+.071,z)*step(a.sw*1.041,a.sw*.79,abs(x))
  d[:,0]*=1+{'Y':.064,'A':.121,'S':.109,'N':.079,'K':.115}[k]*frac
  d[:,1]*=1+.037*frac
  if d[0,7]==3:
   d[:,8:11]*={'K':(.611,.624,.658),'A':(.91,.841,.813),'Y':(.882,.796,.811),'N':(.866,.779,.714),'S':(.784,.749,.721)}[k]
  if d[0,7]==25:
   if k!='Y':
    d[:,7]=42 if a.orc else 41 if k=='K' else 40
    d[:,8:11]=V([.844,.725,.623]) if a.orc else V([.782,.429,.386]) if k=='A' else V([.834,.857,.93]) if k=='K' else V([.765,.566,.44])
    d[:,12]*=3.61;d[:,13]*=2.66;d[:,14]=.853
   else:
    d[:,7]=23;d[:,8:11]*=.651''')
d.write_text(s)
p=Path('vestments.py');s=p.read_text().split('def finishing(')[0].replace('-.021*li','-.016*li').replace('-.019*li','-.019*li').replace('-.033-.221*t','-.033-.166*t').replace('end=P+V([s*(.049+.017*h),-.014,-.153])','end=P+V([s*(.065+.026*h),.0,-.157])').replace('-.151-.042*sin(h*1.73)','-.137-.032*sin(h*1.73)').replace('0,-.192,-.137','0,-.219,-.137').replace('0,-.207,-.218','0,-.22,-.218').replace('C=Q[i].mean(0)','C=Q[i].mean(0)')
s=s.replace('V([-.014,-.007,.004,.015,.022,.026])','V([-.015,-.009,.007,.015,.021,.025])').replace('Step=4 if shoulder else 9','Step=4 if shoulder else 13').replace('uv=21.5+(j-3.5)*1.36','uv=21.5+(j-5.5)*1.17').replace('Z0=mix(p[idx%len(p)],p[(idx+1)%len(p)],lt)+.009*normal','Z0=mix(p[idx%len(p)],p[(idx+1)%len(p)],lt)+.011*normal').replace('N=unit(normal+V([.0,.0,.38*sin((j-3)*.48)]))','N=unit(normal+V([.0,.0,.312*sin((j-5)*.48)]))')
s=s.replace('  for j in range(2):\n   P=samples(p,61)','  for j in range(1):\n   P=samples(p,61)').replace(' for r in range(1,57,5):',' for r in range(1,57,7):')
s=s.replace('if k==\'K\':\n  p[:,0]+=s*','if k==\'K\':\n  p[:,0]+=s*')
s=s.replace('r=.146 if k==\'S\'','r=.132 if k==\'S\'').replace('g.orb(Q-Y*.019,[w*.49,w*.489,w*.081],\'3451a7\',28,rank,n=8,m=4)','g.orb(Q-Y*.019,[w*.48,w*.481,w*.171],\'1f3672\',28,rank,n=6,m=5)');p.write_text(s)
