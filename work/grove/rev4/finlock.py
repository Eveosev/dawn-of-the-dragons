from pathlib import Path
s=Path('preF.py').read_text().replace('min(28,grid.shape[0])','min(42,grid.shape[0])').replace("n=23 if k=='A' else 21 if k=='Y'","n=43 if k=='A' else 38 if k=='Y'").replace('rng.uniform(.596,1.42),shade(),fan=s*1.871,q=32 if a.fem','rng.uniform(.26,1.063),shade(),fan=s*1.871,q=61 if a.fem')
s=s.replace('p[:,0]*=s\n     rr=','''p[:,0]*=s
     p[6:,1]-=V([7,15,22,23,29,32,39])+17*(.5-f)
     p[1:-1]=p[:-2]*.141+p[1:-1]*.718+p[2:]*.141
     rr=''').replace('*rng.uniform(.69,1.104)','*rng.uniform(.768,1.17)').replace('rng.uniform(-2.91,2.91,np.shape(p))','rng.uniform(-1.81,1.81,np.shape(p))')
s=s.replace('rr=V([1.,7,8,6.1,6,6.47,7,9,8,8,7,6,.11])','rr=V([1.,6,6,5,5,5.,6,6,6,5,4.72,3,.11])').replace("s*106,-119,-187],[s*115,-148,-244],[s*112,-170,-317],[s*141,-167,-380", "s*106,-142,-187],[s*115,-177,-244],[s*112,-206,-317],[s*141,-214,-380")
s=s.replace('for j in range(13):\n    f=j/13;xx','for j in range(22):\n    f=j/22;xx').replace('s*21,7,-12.2]])*.72','s*21,7,-18.2]])*.789').replace('[.14,.83,1.,.838,.05]','[.21,1.24,1.3,.847,.05]')
s=s.replace('locks(g,g.v[i0:].copy(),9','locks(g,g.v[i0:].copy(),8').replace('for j in range(17):\n     y0=', 'for j in range(17):\n     y0=').replace('z0,rng.uniform(-104,22)','z0,rng.uniform(-119,1)').replace('Z+=np.sin(np.arange(7)*1.351+j*.3)*6.1','Z+=np.sin(np.arange(7)*1.351+j*.3)*5.8').replace('k==\'N\' else rng.uniform(-186,-99)','k==\'N\' else rng.uniform(-186,-99)')
s=s.replace(' whiskers(g,a,rng)',''' whiskers(g,a,rng)
 for h in g.v[start:]:
  if h[0,7] not in (22,32):continue
  x,y,z=((h[:,:3]-a.eyes)/a.mm).T
  m=step(73,82,abs(x))*step(-7,11,y)*step(72,41,y)*step(41,4,z)*step(-62,-32,z)
  h[:,1]+=(m*a.mm*26.)
  if k=='N':
   # hold the loose side locks beneath the temple braid
   h[:,2]-=step(71,107,abs(x))*step(14,66,y)*step(78,11,z)*a.mm*37
''')
Path('fibre.py').write_text(s)
s=Path('preM.py').read_text().replace('put(\'lock\',H@about(a.point([.0,-51,-98]),ry(spring*.311-.58*roll)@rx(-.75*nod-.027)@rz(-turn*.53)))','''put('lock',M@chest@about(a.neck,rz(turn*.233)@ry(roll*.236+spring*.331)@rx(-.007+.124*nod),[.014*turn,-.008*abs(turn)-.004-.006*abs(nod),.0041*spring]))''')
Path('motion.py').write_text(s)
s=Path('preD.py').read_text().replace("-.161,.793,-.312","-.079,.92,-.258").replace('x*=-.474;nod','x*=-.132;nod').replace("-.242,.081,.102","-.242,.081,.044").replace('-.117,.071,.282,.049','-.117,.071,.176,.003').replace("1.028 if k=='Y'","1.032 if k=='Y'").replace("else -.085*d","else -.065*d").replace("-.446,-.201,.214,.094","-.41,-.201,.214,.041").replace('else 1.003','else 1.061').replace("if k=='N' else -121 if k=='K'","if k=='N' else -98 if k=='K'")
Path('divas.py').write_text(s)
s=Path('portrait1.metal').read_text().replace('c*=.62+.674*back;','c*=.284+.502*back;').replace('if(m==22){\n   float3 strand','if(m==22){\n   out*=.665+.349*noise(float2(a.a.y*171.2,a.a.x*2.71));\n   float3 strand').replace('1.38*back','1.16*back').replace('float3(.082,.141,.146)','float3(.065,.111,.129)').replace('float3(.273,.177,.133)','float3(.172,.128,.118)')
Path('cine.metal').write_text(s)
