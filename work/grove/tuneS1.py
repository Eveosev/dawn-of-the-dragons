from pathlib import Path
def read(src):return (Path('rev3')/src).read_text()
p='people.py'
t=read(p)
i=t.index('   X=x*(1.253');j=t.index('  # distinct',i)
t=t[:i]+"""   from shaman import mass
   X,Y,Z=mass(x,y,z)
"""+t[j:]
i=t.index("   g.bone('jaw')",t.index("for s,sd in sidePairs():\n  if a.orc:"))
j=t.index("  g.bone('eye.'",i)
t=t[:i]+"""   from shaman import canines
   canines(g,a,s,sd,at)
"""+t[j:]
t=t.replace('747a4f 94c5d8 181617 51483e','626c43 91d3ff 111019 3d3434')
t=t.replace("if k=='S':pos+=Y*(.002 if i else .0034)","if k=='S':pos+=Y*(.0083 if i else .0049)")
t=t.replace("'S':[11,11.4,12,16,18,18.9,16.8,14.6,12.5]","'S':[10.3,11.4,13.3,15.7,18,20.4,21.6,20.9,20.7]")
t=t.replace("143 if k in \"NS\"","274 if k=='S' else 143 if k in \"NS\"").replace("'S':5.56","'S':5.18")
t=t.replace("5.1*smooth(.57,1.,blink)","(10.2 if a.orc else 5.1)*smooth(.57,1.,blink)")
t=t.replace("u*V(0,-1.26*bl,-.82*bl)","u*V(0,-1.26*bl,-.82*bl) if not a.orc else u*V(0,-.76*bl,-.22*bl)")
t=t.replace("u*V(0,-.93*bl,.537*bl)","u*V(0,-.93*bl,.537*bl) if not a.orc else u*V(0,-.28*bl,.34*bl)")
t=t.replace('rx(max(0.,jaw)*.126)','rx(max(0.,jaw)*(.109 if a.orc else .126))')
Path(p).write_text(t)
p='pigment.py';t=read(p).replace("'S':(.801,1.108,1.18)","'S':(.675,1.094,1.112)")
t=t.replace(" # preserve diffuse",""" if k=='S':
  # Avoid carrying the eye white onto the outside of a closed eyelid.
  m=step(11.,4.,abs(yy))*step(21.,12.,abs(diff))
  blend*=1.-.954*m
  c=paint(c,rgb('4b5739'),step(7.,3.3,abs(yy))*step(17.,12.,abs(diff))*.788)
  c=paint(c,rgb('101b15'),bell(yy,.14,.822)*step(17.,13.,abs(diff))*.732)
  # soften the dark stripes where ink meets the cheek and forehead
  ink=step(.26,.069,sample[:,0]-sample[:,2])
  blend*=1.-ink*(.23+.526*step(13.,36.,z))
  blend*=1.-.51*step(18.,36.,z)
  blend*=1.-.37*step(24.,48.,ab)
  c=paint(c,rgb('20251e'),step(-42.,-86.,z)*step(28.,57.,ab)*front_y*.43)
 # preserve diffuse""".replace('front_y','edgey'))
Path(p).write_text(t)
p='fibre.py'
t=read(p).replace(" if k not in 'NS':return"," if k not in 'NS':return\n if k=='S':\n  from shaman import beard\n  return beard(g,a,rng)")
Path(p).write_text(t)

