from pathlib import Path
p=Path('core.py')
s=p.read_text().replace('  tol*=.22 if exact else 1.','  tol*=.037 if exact else .72')
s=s.replace("  idx=reducekeys(data,ok,tol)","  idx=reducekeys(data,ok,tol,forced=_macro if exact else None)").replace("min(.000005,tol*.4)","min(.0000005,tol*.18)")
s=s.replace("def assemble(s,meta,v,faces,U,M,still=False):","def assemble(s,meta,v,faces,U,M,still=False):\n global _macro\n _macro=np.flatnonzero(U[:,4,3]<3.75)")
p.write_text(s)
p=Path('studio.py');s=p.read_text().replace(" g.save('design')",""" g.group('造型台 · 测绘环',16,'台.')
 g.tube([(0,0,-.61),(0,0,-.32),(0,0,-.11),(0,0,-.052),(0,0,-.052)],[6.4,6.8,6.754,6.72,.0001],'152331',9,n=184)
 for j,r in enumerate((3.107,3.18,4.21,6.348,6.65)):
  g.ring((0,0,-.042),r,.023 if j!=4 else .038,'bf9144' if j!=1 else '5393a6',3,n=172,m=8)
 for j in range(72):
  a=j*pi/36
  g.box([6.471*cos(a),6.471*sin(a),-.034],[.136 if j%6==0 else .072,.013 if j%3 else .018,.008],'ce9150',3,rz(a))
  if j%6==0:
   rune(g,[5.68*cos(a),5.68*sin(a),-.035],rz(a-pi/2),.311,3,'cf934c',j//6)
   g.ring([5.68*cos(a),5.68*sin(a),-.033],.4,.02,'ce9150',3,n=42)
 g.save('design')""")
p.write_text(s)
p=Path('turn.py')
s=p.read_text().replace('V(-.094,.0,3.651+wpen*.567)','V(-.226,.0,3.204+wpen*.833)').replace('V(6.78,-18.411-wpen*4.,2.573+wpen*1.146)','V(8.665,-22.461-wpen*4.226,4.655+wpen*1.197)').replace('26.98+wpen*3.86','29.35+wpen*1.89').replace('mask=2**j','mask=2**j+16')
p.write_text(s)
