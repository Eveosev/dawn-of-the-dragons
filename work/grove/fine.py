from pathlib import Path
p=Path('people.py');s=p.read_text().replace("(.238 if k!='S' else .259)","(.224 if k!='S' else .191)")
s=s.replace("w=a.deform(v)","""w=a.deform(v)
 taper=step(-112,-135,z)*step(-92,-53,y)
 w[taper>0,0]*=(1.-.186*taper[taper>0]);w[taper>0,1]*=(1.-.177*taper[taper>0])""")
p.write_text(s)
p=Path('emblems.py');s=p.read_text().replace("O=V([.051,-.191,-.169])*u+Z*T","O=V([.051,-.217,-.169])*u+Z*T").replace("'7c472e',25","'5d3628',25")
s=s.replace('Q=V([[.138,.097,.033],[.148,.039,.071]','Q=V([[.138,.097,.014],[.148,.039,.047]')
s=s.replace("V([.006,.028,.059,.081,.102,.116])","V([.006,.028,.059,.081,.102,.118])")
s=s.replace('V([.072,.084,.081,.064,.034,-.023])','V([.065,.076,.073,.058,.022,-.044])')
s=s.replace('if j==2:pos=ctr+.768*(pos-ctr)+.045*Z','if j==2:pos=ctr+.824*(pos-ctr)+.036*Z')
s=s.replace("if k=='S':\n  # rolled hood","""if k=='S':
  # rolled hood""")
p.write_text(s)
p=Path('drape.py');s=p.read_text()
s=s.replace("'.054'","'.054'").replace(".238 if k!='S' else .259",".224 if k!='S' else .191")
s=s.replace("diag=.073 if not a.orc else .091","diag=.073 if not a.orc else .103").replace("'Y':.026,'A':.055,'S':.033","'Y':.039,'A':.055,'S':.009")
s=s.replace("V(y)*V([u, u*(1.63 if a.orc else 1.),u*(1.42 if a.orc else 1.),u])","V(y)*V([u, u*(1.49 if a.orc else 1.),u*(1.289 if a.orc else 1.),u])")
s=s.replace("neck=lathe(g,[0,0,h],rr,tone(a.skin,.907),20,n=44,q=16)","""def sinews(P,seq,t):
  scalp=((P[:,:,2]-h)/u)
  dx=bell(scalp,-.146,.055)*bell(abs(seq)-.019*(scalp+.195)*1000,0,.194)
  dy=.0022*bell(np.minimum(seq,2*pi-seq),0.,.306)*bell(scalp,-.153,.022)
  P[:,:,0]+=.00264*np.sin(seq)*dx
  P[:,:,1]-=dy+dx*.0037
  return P
 neck=lathe(g,[0,0,h],rr,tone(a.skin,.926),20,n=62,q=24,mod=sinews)
 g.v[-1][:,8:11]*=(.864+.152*step(h-.176*u,h-.108*u,g.v[-1][:,2]))[:,None]""")
s=s.replace("V([.682,1.373,1.314])*r","V([.593,1.315,1.214])*r")
s=s.replace('p0=B+V([-s*.05,.006,-.017])*R;p1=mix(B,E,.89)','p0=B+V([-s*.019,.006,.008])*R;p1=mix(B,E,.89)')
s=s.replace('rad=V([1.,1.45,1.39,1.12','rad=V([.751,1.168,1.16,1.12')
s=s.replace('else:rad=V([1.,1.37,1.21,1.04','else:rad=V([.621,1.11,1.102,1.04')
s=s.replace("g.orb(B+V([-.02*s,.0,-.023]),V(.157,.158,.14),a.coat,23,n=28,m=17)","""g.orb(B+V([-.02*s,.0,-.023]),V(.151,.152,.136),a.coat,23,n=38,m=22)
  for l in range(3):g.ring(B+V([-.006*s,0.,-.031-l*.018]),[.148,.153],.0046,'73604a',24,R=ry(s*.18),n=48,m=7)""")
s=s.replace('g.ring(arc,[rad[0]*(1.-j*.016),rad[1]*(1.-j*.016)]','g.ring(arc,[rad[0]*(1.-j*.016),rad[1]*(1.-j*.016)]')
s=s.replace("  if k=='N':\n   Q=centre","""  if k=='N':
   for j in range(2):
    q=centre+V([.007*s*(j+1),0.,-.018-j*.022])
    g.ring(q,[.103,.11],.0034,'c18f4f',3,ang,42,7)
   Q=centre""")
s=s.replace("-.13,-.249,-.108],[0,-.311,-.226],[.156,-.255,-.115]","-.13,-.29,-.108],[0,-.342,-.226],[.156,-.299,-.115]").replace('[0,-.327,top-.247]','[0,-.343,top-.25]')
p.write_text(s)
